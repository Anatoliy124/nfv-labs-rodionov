# Лабораторная работа 5 — MikroTik CHR как vCPE

## Персональные параметры

| Параметр | Значение |
|---|---|
| Студент | Rodionov |
| STUDENT | rodionov |
| ИСУ | 409453 |
| N | 53 |
| ЦОД | 10.53.100.0/24 |
| Филиал | 10.53.200.0/24 |
| Канал dc1–hq | 10.53.1.0/30 |
| WireGuard | 10.53.254.0/30 |
| UDP WireGuard | 13053 |
| AS dc1 / hq | 65053 / 65153 |
| Идентификаторы | hq-rodionov / br-rodionov |

## Схема

~~~text
srv1 -- dc1 (SONiC/FRR) -- hq (MikroTik CHR) -- isp -- br (MikroTik CHR) -- pcb
 .10      .100.1 / .1       .1.2 / WAN       .1.1 .2.1    WAN / .200.1       .10
             10.53.100/24    10.53.1/30        100.64/30    10.53.200/24
                                      \-- WireGuard 10.53.254.1/30 --/
~~~

vCPE на hq выполняет маршрутизацию, eBGP с dc1, NAT, межсетевой экран и VPN до филиала. isp — Linux-узел, соединяющий WAN двух CHR и предоставляющий HTTP на 198.51.100.1.

## Адресный план

| Сегмент | Интерфейс | Адрес |
|---|---|---|
| ЦОД LAN | srv1 eth1 | 10.53.100.10/24 |
| ЦОД LAN | dc1 Ethernet0 | 10.53.100.1/24 |
| eBGP | dc1 Ethernet4 | 10.53.1.1/30 |
| eBGP | hq ether2 | 10.53.1.2/30 |
| HQ WAN | hq ether3 | 100.64.1.2/30 |
| HQ WAN | isp eth1 | 100.64.1.1/30 |
| Branch WAN | br ether2 | 100.64.2.2/30 |
| Branch WAN | isp eth2 | 100.64.2.1/30 |
| Branch LAN | br ether3 | 10.53.200.1/24 |
| Branch LAN | pcb eth1 | 10.53.200.10/24 |
| WireGuard | hq wg-br | 10.53.254.1/30 |
| WireGuard | br wg-hq | 10.53.254.2/30 |
| HTTP test | isp lo | 198.51.100.1/32 |

## Запуск

Образы SONiC и Linux берутся из папки images курса. Для RouterOS нужен официальный CHR 7.23.8, собранный в Docker как vrnetlab/mikrotik_routeros:7.23.8. Containerlab 0.72 использует вид узла mikrotik_ros из инструкции курса.

На этом хосте QEMU не смог использовать доступный /dev/kvm: KVM_CREATE_VM завершился с EBUSY. Для текущего прогона runtime-образ собран с QEMU TCG (медленнее KVM) и bootstrap дополнен распознаванием приглашения CHR Login в RouterOS 7.23.8. На сервере с рабочим KVM используйте стандартную сборку vrnetlab из инструкции курса.

Из корня репозитория:

~~~bash
cd ~/Desktop/ВСФ/nfv-labs-rodionov
export STUDENT=rodionov N=53
containerlab deploy -t lab5/lab5.clab.yml
containerlab inspect -t lab5/lab5.clab.yml
docker logs -f clab-rodionov-l5-hq 2>&1 | grep -m1 -i "startup complete"
~~~

Дождитесь загрузки обеих CHR. ether1 у MikroTik — порт управления; ether2 и далее — порты данных. Начальный пользователь в учебном образе: admin, пароль admin.

~~~bash
ssh admin@clab-rodionov-l5-hq
ssh admin@clab-rodionov-l5-br
~~~

Проверьте ресурсы, версию/лицензию, интерфейсы и задайте identities:

~~~routeros
/system identity set name=hq-rodionov
/system resource print
/system license print
/interface print
~~~

На br задайте identity br-rodionov.

## Адреса и FRR

На hq:

~~~routeros
/ip address add address=10.53.1.2/30 interface=ether2 comment="to DC"
/ip address add address=100.64.1.2/30 interface=ether3 comment="WAN"
/ip route add dst-address=0.0.0.0/0 gateway=100.64.1.1 comment="ISP"
/ping 100.64.1.1 count=3
~~~

На br:

~~~routeros
/ip address add address=100.64.2.2/30 interface=ether2 comment="WAN"
/ip address add address=10.53.200.1/24 interface=ether3 comment="branch LAN"
/ip route add dst-address=0.0.0.0/0 gateway=100.64.2.1 comment="ISP"
/ping 100.64.2.1 count=3
~~~

Примените адреса и FRR на dc1 из корня репозитория:

~~~bash
docker exec -i clab-rodionov-l5-dc1 bash < lab5/configs/dc1.sh
docker exec clab-rodionov-l5-dc1 ip -br address
~~~

Скрипт настраивает Ethernet0=10.53.100.1/24, Ethernet4=10.53.1.1/30, FRR AS 65053 и анонс LAN 10.53.100.0/24. Он удаляет management default route через eth0, чтобы dc1 установил default, полученный по BGP.

На hq включите eBGP:

~~~routeros
/routing/bgp/instance add name=hq as=65153
/routing/bgp/connection add name=to-dc instance=hq remote.address=10.53.1.1 remote.as=65053 local.role=ebgp output.default-originate=if-installed
/routing/bgp/session print
/ip route print where bgp
~~~

Проверка с dc1:

~~~bash
docker exec clab-rodionov-l5-dc1 vtysh -c "show bgp summary"
docker exec clab-rodionov-l5-dc1 vtysh -c "show ip route"
~~~

Ожидаются Established, маршрут LAN 10.53.100.0/24 на hq и 0.0.0.0/0 от hq на dc1. if-installed публикует default только при установленном маршруте по умолчанию; always мог бы объявлять неработающий выход.

## NAT и firewall на hq

Добавьте NAT:

~~~routeros
/ip firewall nat add chain=srcnat out-interface=ether3 action=masquerade comment="inside to ISP"
~~~

Добавляйте firewall правила в указанном порядке:

~~~routeros
/ip firewall filter
add chain=input action=accept connection-state=established,related comment="input established"
add chain=input action=drop connection-state=invalid comment="input invalid"
add chain=input action=accept protocol=icmp comment="allow ICMP"
add chain=input action=accept in-interface=ether1 comment="containerlab management"
add chain=input action=accept in-interface=ether2 protocol=tcp dst-port=179 comment="BGP from dc1"
add chain=input action=accept in-interface=ether3 protocol=udp dst-port=13053 comment="WireGuard"
add chain=input action=drop comment="default deny input"
add chain=forward action=accept connection-state=established,related comment="forward established"
add chain=forward action=drop connection-state=invalid comment="forward invalid"
add chain=forward action=accept in-interface=ether2 out-interface=ether3 comment="DC to Internet"
add chain=forward action=accept in-interface=wg-br out-interface=ether2 comment="branch to DC"
add chain=forward action=accept in-interface=ether2 out-interface=wg-br comment="DC to branch"
add chain=forward action=drop comment="default deny forward"
~~~

Rules проверяются сверху вниз. Management, BGP и WireGuard разрешаются до финального запрета. Эта политика разрешает только нужные направления, существующие соединения и диагностику.

Проверьте NAT и блокировку трафика извне:

~~~bash
docker exec clab-rodionov-l5-srv1 curl -s -o /dev/null -w "HTTP %{http_code}\n" http://198.51.100.1/
docker logs --tail 5 clab-rodionov-l5-isp
docker exec clab-rodionov-l5-isp ip route add 10.53.0.0/16 via 100.64.1.2
docker exec clab-rodionov-l5-isp ping -c 2 -W 1 10.53.100.10
~~~

HTTP должен вернуть 200, а ISP в HTTP-журнале должен увидеть NAT-адрес источника 100.64.1.2. Попытка достичь srv1 со стороны ISP должна блокироваться. Ответные пакеты проходят по established,related.

| Цепочка | Правило | Назначение |
|---|---|---|
| input | established,related | Ответы к hq в уже начатых соединениях |
| input | drop invalid | Отбрасывать некорректное состояние |
| input | ICMP | Диагностика |
| input | ether1 | Доступ через management |
| input | TCP/179 на ether2 | BGP от dc1 |
| input | UDP/13053 на ether3 | WireGuard |
| input | финальный drop | Запретить остальное к самому маршрутизатору |
| forward | established,related | Ответный трафик существующих соединений |
| forward | drop invalid | Отбрасывать некорректное состояние |
| forward | ether2 → ether3 | ЦОД в Интернет, с source NAT |
| forward | wg-br → ether2 | Филиал в ЦОД |
| forward | ether2 → wg-br | ЦОД в филиал |
| forward | финальный drop | Запретить остальной транзит |

## WireGuard

Создайте интерфейс на hq, затем сообщите br только публичный ключ hq:

~~~routeros
/interface wireguard add name=wg-br listen-port=13053
/ip address add address=10.53.254.1/30 interface=wg-br
:put [/interface wireguard get wg-br public-key]
~~~

На br создайте интерфейс и получите его публичный ключ:

~~~routeros
/interface wireguard add name=wg-hq listen-port=13053
/ip address add address=10.53.254.2/30 interface=wg-hq
:put [/interface wireguard get wg-hq public-key]
~~~

На hq добавьте peer br, подставив публичный ключ br:

~~~routeros
/interface wireguard peers add interface=wg-br public-key="PUBLIC_KEY_BR" endpoint-address=100.64.2.2 endpoint-port=13053 allowed-address=10.53.254.2/32,10.53.200.0/24 persistent-keepalive=25s
/ip route add dst-address=10.53.200.0/24 gateway=wg-br
~~~

На br добавьте peer hq, подставив публичный ключ hq:

~~~routeros
/interface wireguard peers add interface=wg-hq public-key="PUBLIC_KEY_HQ" endpoint-address=100.64.1.2 endpoint-port=13053 allowed-address=10.53.254.1/32,10.53.100.0/24 persistent-keepalive=25s
/ip route add dst-address=10.53.100.0/24 gateway=wg-hq
/ip firewall nat add chain=srcnat out-interface=ether2 action=masquerade comment="branch to ISP"
~~~

Проверьте peer, handshake и туннель:

~~~routeros
/interface wireguard peers print detail
~~~

~~~bash
docker exec clab-rodionov-l5-pcb ping -c 3 10.53.100.10
docker exec clab-rodionov-l5-isp timeout 10 tcpdump -nni eth2 -c 6 udp
~~~

На ISP видны только внешние адреса peer 100.64.1.2 и 100.64.2.2 и UDP/13053; адреса 10.53.x.x внутри WireGuard зашифрованы. Анонсируйте LAN филиала через BGP на hq:

~~~routeros
/ip firewall address-list add list=to-dc address=10.53.200.0/24
/routing/bgp/connection set to-dc output.network=to-dc
~~~

Проверьте путь на dc1:

~~~bash
docker exec clab-rodionov-l5-dc1 vtysh -c "show ip route 10.53.200.0/24"
~~~

## REST API

Включите HTTP REST только для изолированной лабораторной проверки:

~~~routeros
/ip service set www disabled=no
~~~

Скрипт scripts/rest-demo.sh запрашивает пароль скрытым вводом либо из LAB5_ROS_PASS, выполняет GET identity/address/BGP, затем PUT, PATCH и DELETE элемента address-list. Чтобы обойти ограничение host-to-container маршрута на этой машине, curl выполняется внутри узла isp, а результаты возвращаются в терминал хоста. Из корня репозитория запустите bash lab5/scripts/rest-demo.sh. После работы выключите HTTP:

~~~routeros
/ip service set www disabled=yes
~~~

HTTP Basic Auth не защищён TLS; не включайте REST с HTTP вне изолированной лабораторной сети и не сохраняйте пароль в Git.

## Экспорты и финальная проверка

После настройки сохраните реальные конфигурации:

~~~bash
mkdir -p lab5/configs
ssh admin@clab-rodionov-l5-hq "/export terse" > lab5/configs/hq.rsc
ssh admin@clab-rodionov-l5-br "/export terse" > lab5/configs/br.rsc
docker exec clab-rodionov-l5-dc1 vtysh -c "show running-config" > lab5/configs/dc1-frr.conf
~~~

Убедитесь, что экспорты не содержат приватных ключей WireGuard и паролей. Для отчёта сохраните вывод identities, BGP sessions/routes, NAT (источник 100.64.1.2), firewall counters, WireGuard handshake, UDP capture, REST CRUD и успешный ping.

~~~bash
date
whoami
hostname
ssh admin@clab-rodionov-l5-hq "/system identity print; /routing/bgp/session print; /interface wireguard peers print"
docker exec clab-rodionov-l5-dc1 vtysh -c "show ip route bgp"
docker exec clab-rodionov-l5-pcb ping -c 2 10.53.100.10
docker exec clab-rodionov-l5-srv1 curl -s -o /dev/null -w "Internet HTTP: %{http_code}\n" http://198.51.100.1/
~~~

Финальную сводку можно повторить скриптом:

~~~bash
bash lab5/scripts/final-check.sh
~~~

В каталоге evidence сохранены фактические текстовые выводы по топологии, BGP, NAT, firewall, WireGuard и REST API. Для отчёта сделайте скриншоты из терминала Ubuntu, чтобы были видны команды и реальные результаты. Объясните, что CHR работает как QEMU/KVM VM, в отличие от контейнера SONiC; бесплатная лицензия CHR ограничивает исходящую скорость. Удаление management default route позволяет использовать BGP default. Ответные пакеты разрешены conntrack правилом established,related. ISP видит только внешние endpoint WireGuard, а не полезную нагрузку. Пароли и приватные ключи хранятся вне репозитория.

Очистка только этой лабораторной:

~~~bash
containerlab destroy -t lab5/lab5.clab.yml
~~~

