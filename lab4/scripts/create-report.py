#!/usr/bin/env python3
"""Build the Lab 4 report and append selected evidence screenshots."""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate,
    Flowable,
    Frame,
    Image,
    KeepTogether,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence"
OUTPUT = ROOT.parent / "output" / "pdf" / "ЛР4_Родионов_АА_409453.pdf"
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
pdfmetrics.registerFont(TTFont("DejaVu", str(FONT_DIR / "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DejaVu-Bold", str(FONT_DIR / "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFont(TTFont("DejaVu-Mono", str(FONT_DIR / "DejaVuSansMono.ttf")))

NAVY = colors.HexColor("#10223A")
BLUE = colors.HexColor("#087E8B")
PALE = colors.HexColor("#EAF3F7")
INK = colors.HexColor("#233042")
MUTED = colors.HexColor("#64748B")
GREEN = colors.HexColor("#13795B")
GOLD = colors.HexColor("#B7791F")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="TitleRu", fontName="DejaVu-Bold", fontSize=23, leading=29,
    textColor=NAVY, alignment=TA_LEFT, spaceAfter=7 * mm,
))
styles.add(ParagraphStyle(
    name="SubtitleRu", fontName="DejaVu", fontSize=12, leading=17,
    textColor=MUTED, spaceAfter=6 * mm,
))
styles.add(ParagraphStyle(
    name="H1Ru", fontName="DejaVu-Bold", fontSize=16, leading=21,
    textColor=NAVY, spaceBefore=4 * mm, spaceAfter=3 * mm, keepWithNext=True,
))
styles.add(ParagraphStyle(
    name="H2Ru", fontName="DejaVu-Bold", fontSize=11.5, leading=15,
    textColor=BLUE, spaceBefore=2 * mm, spaceAfter=2 * mm, keepWithNext=True,
))
styles.add(ParagraphStyle(
    name="BodyRu", fontName="DejaVu", fontSize=9.2, leading=13.5,
    textColor=INK, spaceAfter=2.2 * mm,
))
styles.add(ParagraphStyle(
    name="SmallRu", fontName="DejaVu", fontSize=7.8, leading=10.5,
    textColor=MUTED, spaceAfter=1.2 * mm,
))
styles.add(ParagraphStyle(
    name="CellRu", fontName="DejaVu", fontSize=8, leading=10.5,
    textColor=INK,
))
styles.add(ParagraphStyle(
    name="CellHeadRu", fontName="DejaVu-Bold", fontSize=8, leading=10.5,
    textColor=colors.white,
))
styles.add(ParagraphStyle(
    name="CaptionRu", fontName="DejaVu", fontSize=8.5, leading=11,
    textColor=MUTED, alignment=TA_CENTER, spaceAfter=3 * mm,
))


def P(text, style="BodyRu"):
    return Paragraph(text, styles[style])


def make_table(rows, widths, header=True):
    table = Table(rows, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    commands = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CBD5E1")),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    if header:
        commands += [
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PALE]),
        ]
    else:
        commands += [("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.white, PALE])]
    table.setStyle(TableStyle(commands))
    return table


class TopologyDiagram(Flowable):
    def __init__(self, width=510, height=192):
        super().__init__()
        self.width = width
        self.height = height

    def draw(self):
        c = self.canv
        c.saveState()
        c.setStrokeColor(colors.HexColor("#94A3B8"))
        c.setLineWidth(1.5)
        c.line(78, 66, 95, 66)
        c.line(180, 66, 235, 66)
        c.line(320, 66, 385, 92)
        c.line(320, 62, 385, 34)
        c.setStrokeColor(BLUE)
        c.setDash(4, 3)
        c.line(226, 144, 137, 108)
        c.line(258, 144, 277, 108)
        c.setDash()

        self._node(c, 0, 45, 78, 42, "h1 · .4.1", colors.HexColor("#ECFDF5"))
        self._node(c, 95, 45, 85, 42, "s1 · DPID 1", colors.HexColor("#E0F2FE"))
        self._node(c, 235, 45, 85, 42, "s2 · DPID 2", colors.HexColor("#E0F2FE"))
        self._node(c, 385, 77, 95, 42, "h2 · .4.2", colors.HexColor("#ECFDF5"))
        self._node(c, 385, 13, 95, 42, "h3 · .4.3", colors.HexColor("#ECFDF5"))
        self._node(c, 180, 144, 125, 32, "ODL · 10.104.53.100", colors.HexColor("#FFF7ED"))
        c.setFont("DejaVu", 7.4)
        c.setFillColor(MUTED)
        c.drawCentredString(86, 72, "OF 1")
        c.drawCentredString(207, 72, "eth2 / OF 2")
        c.drawCentredString(355, 94, "OF 1")
        c.drawCentredString(352, 27, "OF 3")
        c.setFillColor(BLUE)
        c.drawCentredString(121, 119, "management · eth0")
        c.drawCentredString(333, 119, "OpenFlow 1.3 · TCP 6653")
        c.restoreState()

    @staticmethod
    def _node(c, x, y, w, h, label, fill):
        c.setFillColor(fill)
        c.setStrokeColor(colors.HexColor("#94A3B8"))
        c.roundRect(x, y, w, h, 7, fill=1, stroke=1)
        c.setFillColor(NAVY)
        c.setFont("DejaVu-Bold", 8.2)
        c.drawCentredString(x + w / 2, y + h / 2 - 3, label)


def header_footer(canvas, doc):
    canvas.saveState()
    w, h = doc.pagesize
    if doc.page > 1:
        canvas.setStrokeColor(colors.HexColor("#D8E1EA"))
        canvas.line(doc.leftMargin, h - 15 * mm, w - doc.rightMargin, h - 15 * mm)
        canvas.setFont("DejaVu", 7.5)
        canvas.setFillColor(MUTED)
        canvas.drawString(doc.leftMargin, h - 11 * mm, "ЛР4 · SDN / OpenFlow 1.3 / OpenDaylight")
    canvas.setStrokeColor(colors.HexColor("#D8E1EA"))
    canvas.line(doc.leftMargin, 13 * mm, w - doc.rightMargin, 13 * mm)
    canvas.setFont("DejaVu", 7.5)
    canvas.setFillColor(MUTED)
    canvas.drawString(doc.leftMargin, 8 * mm, "А. Родионов · ИСУ 409453 · 19.11.2026")
    canvas.drawRightString(w - doc.rightMargin, 8 * mm, f"{doc.page}")
    canvas.restoreState()


def evidence_page(name, caption, max_width, max_height):
    path = EVIDENCE / name
    image = Image(str(path))
    scale = min(max_width / image.imageWidth, max_height / image.imageHeight)
    image.drawWidth = image.imageWidth * scale
    image.drawHeight = image.imageHeight * scale
    image.hAlign = "CENTER"
    return KeepTogether([P(caption, "CaptionRu"), Spacer(1, 2 * mm), image])


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc = BaseDocTemplate(
        str(OUTPUT), title="Лабораторная работа №4 — SDN / OpenFlow",
        author="А. Родионов, ИСУ 409453", pagesize=A4,
        leftMargin=18 * mm, rightMargin=18 * mm,
        topMargin=21 * mm, bottomMargin=19 * mm,
    )
    portrait = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="portrait")
    evidence_size = landscape(A4)
    evidence_margin_x = 15 * mm
    evidence_margin_y = 15 * mm
    evidence_frame = Frame(
        evidence_margin_x, evidence_margin_y,
        evidence_size[0] - 2 * evidence_margin_x,
        evidence_size[1] - 2 * evidence_margin_y,
        id="evidence",
    )
    doc.addPageTemplates([
        PageTemplate(id="report", frames=[portrait], onPage=header_footer, pagesize=A4),
        PageTemplate(id="evidence", frames=[evidence_frame], onPage=header_footer, pagesize=evidence_size),
    ])

    story = [
        Spacer(1, 9 * mm),
        P("Лабораторная работа №4", "TitleRu"),
        P("SDN: OpenFlow 1.3, Open vSwitch и контроллер OpenDaylight", "SubtitleRu"),
        P("Выполненная работа · 19 ноября 2026", "SmallRu"),
        Spacer(1, 3 * mm),
    ]
    details = [
        [P("Студент", "CellHeadRu"), P("ИСУ", "CellHeadRu"), P("STUDENT / N", "CellHeadRu"), P("Подсеть управления", "CellHeadRu")],
        [P("А. Родионов", "CellRu"), P("409453", "CellRu"), P("rodionov / 53", "CellRu"), P("10.104.53.0/24", "CellRu")],
    ]
    story += [make_table(details, [42 * mm, 24 * mm, 42 * mm, 62 * mm]), Spacer(1, 5 * mm)]
    story += [P(
        "Развёрнут стенд из двух OVS, контроллера OpenDaylight и трёх хостов. "
        "Настроена проактивная пересылка, проверена ACL, измерены счётчики и поведение "
        "сети при отключении контроллера. Итог: оба коммутатора подключены к контроллеру, "
        "потоки установлены, h1 достигает h3 без потерь.",
    )]
    story += [P("Стенд и адресация", "H1Ru"), TopologyDiagram(), Spacer(1, 1 * mm)]
    story += [P(
        "Связь ODL–OVS идёт по отдельной management-сети (out-of-band), а пользовательские "
        "пакеты проходят по data plane через порты OpenFlow. DPID коммутаторов — 1 и 2; "
        "хосты используют 10.53.4.1–10.53.4.3.",
    )]
    story += [P("Краткий результат", "H1Ru")]
    result_rows = [
        [P("Проверка", "CellHeadRu"), P("Наблюдение", "CellHeadRu")],
        [P("До установки flows", "CellRu"), P("h1→h2 и h1→h3: 0/2 ответов при fail-mode=secure", "CellRu")],
        [P("Проактивные flows", "CellRu"), P("h1→h2 и h1→h3: по 3/3; счётчики OVS увеличились", "CellRu")],
        [P("ACL", "CellRu"), P("ICMP h1→h3 блокирован; HTTP 200; счётчик ACL: 2 пакета", "CellRu")],
        [P("Отказ ODL", "CellRu"), P("secure сохранил установленные flows; standalone очистил их и включил автономную L2-связность", "CellRu")],
        [P("Финал", "CellRu"), P("ODL connected, secure, inventory openflow:1/2; h1→h3: 2/2", "CellRu")],
    ]
    story += [make_table(result_rows, [43 * mm, 127 * mm]), PageBreak()]

    story += [P("1. Развёртывание и подключение", "H1Ru")]
    story += [P(
        "Образы ovs-lab:latest и odl:chromium собраны из Dockerfile курса. Топология "
        "поднята в Containerlab; шесть контейнеров находились в состоянии running. "
        "На OVS включены userspace datapath, OpenFlow 1.3 и fail-mode=secure. Контроллер "
        "доступен по 10.104.53.100:6653, RESTCONF — на TCP 8181.",
    )]
    story += [P("Ответы на вопросы этапов 1–2", "H2Ru")]
    story += [P(
        "<b>Схема управления.</b> Это out-of-band management: controller traffic "
        "отделён от пользовательских портов. В производственной сети так проще сохранить "
        "административный доступ при сбое или ошибке в data plane; management-трафик также "
        "не конкурирует с пользовательским.",
    )]
    story += [P(
        "<b>table-miss-enforcer.</b> Устанавливает правило table-miss, отправляющее "
        "неизвестные таблице пакеты контроллеру. Это обеспечивает обработку miss-событий, "
        "но само по себе не задаёт L2-пересылку между хостами.",
    )]
    story += [P(
        "<b>Почему ping не проходил до настройки.</b> В режиме secure OVS не пересылает "
        "кадр без подходящего flow. Table-miss передавал неизвестный кадр контроллеру, "
        "а ODL не является IP-шлюзом и не отвечает на ICMP за хосты.",
    )]
    story += [P("2. Проактивная пересылка", "H1Ru")]
    flow_rows = [
        [P("Flow ID", "CellHeadRu"), P("Match", "CellHeadRu"), P("Действие", "CellHeadRu")],
        [P("rodionov-s1-1to2 / -2to1", "CellRu"), P("порт 1 / 2", "CellRu"), P("output 2 / 1", "CellRu")],
        [P("rodionov-s2-to-h2-ip / -arp", "CellRu"), P("порт 2, адрес назначения h2", "CellRu"), P("output 1", "CellRu")],
        [P("rodionov-s2-to-h3-ip / -arp", "CellRu"), P("порт 2, адрес назначения h3", "CellRu"), P("output 3", "CellRu")],
        [P("rodionov-s2-1to2 / -3to2", "CellRu"), P("порт 1 / 3", "CellRu"), P("output 2", "CellRu")],
    ]
    story += [make_table(flow_rows, [60 * mm, 68 * mm, 42 * mm]), Spacer(1, 3 * mm)]
    story += [P(
        "После установки восьми базовых flows h1 достигал h2 и h3. Для h2→h3 правила "
        "не создавались, поэтому этот путь оставался закрыт в secure. Все потоки имеют "
        "префикс rodionov-, priority 200 и были установлены через RESTCONF.",
    )]
    story += [P("Config и operational; удаление flow напрямую", "H2Ru")]
    story += [P(
        "Config datastore хранит желаемую конфигурацию, заданную клиентом; operational "
        "отражает состояние, обнаруженное на устройстве. После удаления "
        "rodionov-s1-1to2 командой ovs-ofctl запись осталась в config, но исчезла из "
        "operational; ping h1→h2 перестал проходить. Немедленного восстановления не было. "
        "Повторный PUT через ODL вернул flow и восстановил ping.",
    )]
    story += [P("3. ACL и статистика", "H1Ru")]
    story += [P(
        "На s1 установлен rodionov-acl-icmp-h3 с priority 553 (500 + N), выше базовых "
        "flows. Правило совпадает с ICMP от h1 к адресу h3 и отбрасывает пакет. Во время "
        "ACL ping h1→h3 потерял 2/2 пакета, HTTP к h3 вернул 200, а h1→h2 прошёл 2/2. "
        "Счётчик OVS и operational запись ODL показали 2 пакета и 196 байт. Запрос к "
        "отдельному endpoint статистики из методички вернул data-missing; значения "
        "получены из operational flow table. После DELETE (HTTP 204) h1→h3 снова отвечал.",
    )]
    story += [P("4. Отказ контроллера", "H1Ru")]
    fail_rows = [
        [P("Режим", "CellHeadRu"), P("Состояние потоков", "CellHeadRu"), P("Наблюдение", "CellHeadRu")],
        [P("secure, ODL остановлен", "CellRu"), P("Существующие flows остались", "CellRu"), P("h1→h2 3/3; путь без flow h2→h3 — 0/2", "CellRu")],
        [P("standalone, ODL остановлен", "CellRu"), P("Явные flows исчезли", "CellRu"), P("Автономная L2-связность: h2→h3 3/3, h1→h2 2/2", "CellRu")],
        [P("secure, ODL восстановлен", "CellRu"), P("ODL reconciliation восстановил config flows", "CellRu"), P("Контроллеры подключены; h1→h3 3/3", "CellRu")],
    ]
    story += [make_table(fail_rows, [45 * mm, 58 * mm, 67 * mm]), Spacer(1, 3 * mm)]
    story += [P(
        "<b>Вывод.</b> secure безопаснее для соблюдения заданной политики: при отказе "
        "контроллера OVS не переходит к автономной пересылке, хотя уже установленные "
        "flows продолжают работать. standalone повышает доступность простой L2-связности, "
        "но может обойти политику flows. Reconciliation — согласование состояния switch "
        "с конфигурацией ODL; после возврата контроллера заданные flows снова появились.",
    )]
    story += [P("5. Итог", "H1Ru")]
    story += [P(
        "В финальной проверке все шесть контейнеров запущены; оба OVS сообщили "
        "is_connected: true и fail_mode: secure. Инвентарь ODL содержит openflow:1 и "
        "openflow:2. На s2 у правил для 10.53.4.2 и 10.53.4.3 ненулевые счётчики; "
        "h1→h3 завершился 2/2 без потерь. Дополнительное бонусное задание по reactive "
        "L2 switching не выполнялось.",
    )]
    story += [P(
        "Текстовые протоколы команд, JSON потоков, скрипты запуска и все PNG-снимки "
        "сохранены в каталоге lab4 проекта nfv-labs-rodionov. Полный набор доказательств "
        "включает каждый основной этап; ниже приведены ключевые изображения.",
        "SmallRu",
    )]

    story += [NextPageTemplate("evidence"), PageBreak()]
    evidence_items = [
        ("01-topology.png", "Снимок 1. Management endpoint, OpenFlow inventory и порты обоих OVS."),
        ("03-proactive-flow.png", "Снимок 2. Проактивные flows, успешные ping и счётчики."),
        ("04-acl-active.png", "Снимок 3. ACL блокирует ICMP к h3; HTTP и h1→h2 остаются доступны."),
        ("06-controller-down-secure.png", "Снимок 4. Отказ контроллера в режиме secure."),
        ("07-controller-down-standalone.png", "Снимок 5. Автономное поведение OVS в режиме standalone."),
        ("08-controller-restored.png", "Снимок 6. Возврат ODL и восстановление потоков."),
        ("09-direct-delete-flow.png", "Снимок 7. Удаление flow напрямую на switch и различие хранилищ."),
        ("11-final-artifact.png", "Снимок 8. Финальная проверка: связность, inventory и счётчики."),
    ]
    for index, (filename, caption) in enumerate(evidence_items):
        if index:
            story.append(PageBreak())
        story.append(evidence_page(filename, caption, 735, 450))

    doc.build(story)
    print(OUTPUT)


if __name__ == "__main__":
    main()
