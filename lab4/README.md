# Лабораторная работа №4 — SDN: OpenFlow, OVS и OpenDaylight

## Персональные параметры

| Параметр | Значение |
|---|---|
| Номер ИСУ | 409453 |
| `STUDENT` | `rodionov` |
| `N` | `53` |
| Management-сеть | `10.104.53.0/24` |
| OpenDaylight | `10.104.53.100` |
| Хосты | h1 `10.53.4.1`, h2 `10.53.4.2`, h3 `10.53.4.3` |
| Префикс потоков | `rodionov-` |
| Приоритет ACL | `553` |

## Топология

```mermaid
graph LR
  ODL["ODL 10.104.53.100"] -. "OpenFlow 1.3 / TCP 6653, management eth0" .-> S1
  ODL -. "OpenFlow 1.3 / TCP 6653, management eth0" .-> S2
  H1["h1 10.53.4.1"] ---|"eth1 / OF port 1"| S1["s1 / DPID 1"]
  S1 ---|"eth2 / OF port 2"| S2["s2 / DPID 2"]
  S2 ---|"eth1 / OF port 1"| H2["h2 10.53.4.2"]
  S2 ---|"eth3 / OF port 3"| H3["h3 10.53.4.3"]
```

Порты данных используют `eth1`–`eth3`; доступ к контроллеру идёт через отдельный management-интерфейс `eth0`.

## Файлы

- [`lab4.clab.yml`](lab4.clab.yml) — описание топологии;
- [`scripts/build-images.sh`](scripts/build-images.sh) — сборка OVS/ODL-образов из Dockerfile курса (`COURSE_IMAGE_DIR` можно переопределить);
- [`scripts/ovs-setup.sh`](scripts/ovs-setup.sh) — OVS userspace и OpenFlow 1.3;
- [`scripts/push-flows.sh`](scripts/push-flows.sh) — установка базовых flows через RESTCONF;
- [`scripts/add-acl.sh`](scripts/add-acl.sh) — установка ACL;
- [`scripts/capture-evidence.sh`](scripts/capture-evidence.sh) — пересъёмка этапов в настоящем Ubuntu Terminal через GNOME Screenshot Portal;
- [`scripts/capture-terminal-screenshot.py`](scripts/capture-terminal-screenshot.py) — показ протокола и сохранение снимка активного терминала;
- [`report.tex`](report.tex) — полный LaTeX-исходник отчёта в формате из приложенного образца; титульный лист намеренно не включён;
- [`flows/`](flows/) — JSON для каждого потока;
- [`evidence/`](evidence/) — текстовые выводы и PNG-снимки всех основных этапов.

## Ход работы и наблюдения

Работа выполнена локально 19.11.2026. Контейнеры `ovs-lab:latest` и `odl:chromium` собраны из Dockerfile курса; для сборки OVS использован `docker build --network=host`, так как обычная сеть BuildKit не достигала Debian-зеркала. Топология развёрнута, все шесть узлов находятся в `running`.

Для повторного запуска:

```bash
cd ~/Desktop/ВСФ/nfv-labs-rodionov/lab4
export STUDENT=rodionov N=53
./scripts/build-images.sh
containerlab deploy -t lab4.clab.yml
docker exec -t clab-rodionov-l4-odl /opt/odl/bin/client \
  'feature:install odl-openflowplugin-flow-services-rest odl-openflowplugin-app-table-miss-enforcer odl-restconf-openapi'
docker exec -i -e DPID=1 -e ODL_IP=10.104.53.100 clab-rodionov-l4-s1 sh < scripts/ovs-setup.sh
docker exec -i -e DPID=2 -e ODL_IP=10.104.53.100 clab-rodionov-l4-s2 sh < scripts/ovs-setup.sh
./scripts/push-flows.sh
```

Скрипт сборки по умолчанию использует `../labs/images` из корня рабочего каталога. Для отдельного клона задайте `COURSE_IMAGE_DIR` каталогом с подпапками `ovs-lab/` и `odl/`.

Снимки в `evidence/*.png` сделаны из настоящего окна Ubuntu Terminal; для повторной съёмки запустите `./scripts/capture-evidence.sh` и при запросе GNOME выберите окно Terminal. После добавления собственного титульного листа отчёт можно собрать из этого каталога командой `pdflatex report.tex` (для обновления оглавления выполните компиляцию дважды).

### 1. ODL и топология

Схема называется **out-of-band management** (внеполосное управление). В production отдельная сеть управления сохраняет доступ к оборудованию при отказе или неверной настройке data plane и не конкурирует с пользовательским трафиком.

Установлены и запущены фичи `odl-openflowplugin-flow-services-rest`, `odl-openflowplugin-app-table-miss-enforcer` и `odl-restconf-openapi`. `table-miss-enforcer` задаёт table-miss правило, отправляющее неизвестные кадры контроллеру. Оно не реализует L2-коммутацию: без reactive L2-приложения или подходящего flow ODL не обязан переслать кадр.

### 2. Подключение OVS и inventory

Фактически ODL увидел `openflow:1` и `openflow:2`. Оба OVS использовали DPID `1`/`2`, OpenFlow 1.3, `fail_mode=secure` и контроллер `10.104.53.100:6653`; `is_connected=true`. До установки рабочих flows ping h1→h2 и h1→h3 терял все пакеты. При `secure` пакет без совпавшего flow не пересылается; ODL не является IP-шлюзом или ICMP endpoint.

### 3. Проактивная пересылка

| Flow ID | Switch | Match | Action | Priority |
|---|---|---|---|---:|
| `rodionov-s1-1to2` | s1 | ingress 1 | output 2 | 200 |
| `rodionov-s1-2to1` | s1 | ingress 2 | output 1 | 200 |
| `rodionov-s2-to-h2-ip` / `-arp` | s2 | ingress 2, dst h2 (IPv4/ARP) | output 1 | 200 |
| `rodionov-s2-to-h3-ip` / `-arp` | s2 | ingress 2, dst h3 (IPv4/ARP) | output 3 | 200 |
| `rodionov-s2-1to2` / `-3to2` | s2 | ingress 1 / 3 | output 2 | 200 |

После загрузки flows h1→h2 и h1→h3 получили по 3 ответа из 3; h2→h3 без настроенного пути потерял 2 пакета из 2. Счётчики flows на OVS стали ненулевыми.

Config datastore хранит заданное состояние; operational inventory отражает состояние, полученное от устройства. Это проверено прямым удалением `rodionov-s1-1to2`: запись осталась в ODL config, исчезла из operational inventory, ping h1→h2 перестал проходить. Автоматического немедленного возврата flow не произошло. Повторный PUT этого flow через ODL вернул правило на switch (HTTP `204`) и восстановил ping.

### 4. ACL и статистика

Flow `rodionov-acl-icmp-h3` использовал priority `553`, выше forwarding flows (`200`), и сбрасывал IPv4 ICMP от h1 к h3. Ping h1→h3 потерял 2 пакета из 2; HTTP на h3 вернул `200`; ping h1→h2 получил 2 ответа из 2. Счётчик OVS и статистика operational flow в ODL показали `packet-count=2`, `byte-count=196`. Отдельный прямой endpoint статистики из методички вернул `data-missing`; те же счётчики доступны в operational таблице `flow-node-inventory:table=0?content=nonconfig`. ACL удалён (REST `204`), после чего h1→h3 получил 3 ответа из 3.

### 5. Отказ контроллера

Наблюдения с теми же заранее установленными flows:

| Состояние | Режим OVS | Наблюдение |
|---|---|---|
| ODL остановлен | `secure` | `is_connected` исчез; установленные flows остались. h1→h2 прошёл (3/3); h2→h3 без правила не прошёл (0/2). |
| ODL остановлен | `standalone` | OVS очистил явные flows и переключился на автономную коммутацию. h2→h3 прошёл (3/3), h1→h2 прошёл (2/2). |
| ODL возвращён | `secure` | Оба контроллера снова connected. ODL восстановил сохранённые flows при reconciliation; h1→h3 прошёл (3/3). |

`secure` безопаснее: при потере контроллера коммутатор не включает автономную пересылку. `standalone` лучше сохраняет доступность простой L2-связности, но может обойти политику controller flows. Reconciliation — согласование состояния устройства с config datastore контроллера. После возвращения ODL сохранившиеся в config flows были установлены на OVS снова.

### 6. Финальный результат

Финальная проверка показывает connected state, `secure`, inventory `openflow:1`/`openflow:2`, flows с ненулевыми счётчиками и успешный h1→h3 ping. PNG и соответствующие исходные текстовые выводы сохранены в [`evidence/`](evidence/); главный снимок — [`11-final-artifact.png`](evidence/11-final-artifact.png). Итоговый LaTeX-исходник отчёта — [`report.tex`](report.tex). Титульный лист в него не включён, его можно добавить самостоятельно перед оглавлением.

Бонус с reactive L2 switching не выполнялся: он не входит в обязательные критерии.
