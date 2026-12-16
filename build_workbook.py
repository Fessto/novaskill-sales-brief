# -*- coding: utf-8 -*-
"""Собирает заготовку Google Таблицы: листы «Задание №1» и «Задача 2»."""
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.hyperlink import Hyperlink

OUT = r"C:\Opencode\Тестовое задание\NovaSkill_Results.xlsx"

LANE = "https://fessto.github.io/novaskill-sales-brief/"
SRC = "https://github.com/Fessto/novaskill-sales-brief"
CONCLUSION = (
    "Да, стоит переходить на собственный отдел продаж — поэтапно. Поток за лето вырос почти вдвое "
    "(+91,3% тёплых контактов), 64% обращений приходят вечером, а подрядчик отвечает в среднем через "
    "8 ч 40 мин и только в 6% случаев — за 15 минут. Собственный отдел из 12 человек (10 базовых 5/2 + "
    "2 в резерве, 7 в смене) с вечерними сменами 18:30–22:30 и SLA первого касания ≤ 15 минут закроет "
    "поток августа; пиковые два дня запусков выгоднее закрывать гибким контуром, а не раздувать штат."
)
TIME_SPENT = "≈ 45 минут активной работы (одна сессия)"
AI_TOOLS = (
    "OpenCode (агент DeepSeek V4.1 Flash) — код, тексты, расчёты, ревью вёрстки и тестирование; "
    "GitHub Pages — публикация; Google Apps Script + Telegram Bot API — бот и запись в таблицу; "
    "Google Fonts (Manrope, Unbounded); openpyxl — подготовка xlsx."
)

NAVY = "0B1220"
INK = "0A101C"
LIME = "C9F25B"
LIME_SOFT = "EEF8D2"
BLUE_SOFT = "E8F1FF"
ORANGE_SOFT = "FFF0E6"
GREY_SOFT = "F4F6F9"
WHITE = "FFFFFF"
MUTED = "6B7785"

thin = Side(style="thin", color="D9DEE5")
border = Border(left=thin, right=thin, top=thin, bottom=thin)

wb = Workbook()
ws = wb.active
ws.title = "Задание №1"
ws.sheet_view.showGridLines = False

widths = {"A": 36, "B": 58, "C": 46, "D": 24, "E": 24, "F": 24}
for col, w in widths.items():
    ws.column_dimensions[col].width = w


def title(ws, row, text, ncols=3, sub=None):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=ncols)
    c = ws.cell(row=row, column=1, value=text)
    c.font = Font(name="Calibri", size=16, bold=True, color=WHITE)
    c.fill = PatternFill("solid", fgColor=NAVY)
    c.alignment = Alignment(vertical="center", horizontal="left", indent=1, wrap_text=True)
    ws.row_dimensions[row].height = 34
    if sub:
        row += 1
        ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=ncols)
        c = ws.cell(row=row, column=1, value=sub)
        c.font = Font(name="Calibri", size=10, italic=True, color=MUTED)
        c.alignment = Alignment(vertical="center", indent=1, wrap_text=True)
        ws.row_dimensions[row].height = 20
    return row + 1


def section(ws, row, text, ncols=3):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=ncols)
    c = ws.cell(row=row, column=1, value=text)
    c.font = Font(name="Calibri", size=12, bold=True, color=INK)
    c.fill = PatternFill("solid", fgColor=LIME)
    c.alignment = Alignment(vertical="center", indent=1)
    ws.row_dimensions[row].height = 24
    return row + 1


def kv_table(ws, row, rows, ncols=3):
    """rows: list of (key, value, link?)"""
    for key, value, *rest in rows:
        link = rest[0] if rest else None
        ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=1)
        a = ws.cell(row=row, column=1, value=key)
        a.font = Font(name="Calibri", size=11, bold=True, color=INK)
        a.fill = PatternFill("solid", fgColor=GREY_SOFT)
        a.alignment = Alignment(vertical="top", wrap_text=True, indent=1)
        a.border = border
        ws.merge_cells(start_row=row, start_column=2, end_row=row, end_column=ncols)
        b = ws.cell(row=row, column=2, value=value)
        b.font = Font(name="Calibri", size=11, color="1155CC" if link else "222222", underline="single" if link else None)
        b.alignment = Alignment(vertical="top", wrap_text=True, indent=1)
        b.border = border
        for cc in range(3, ncols + 1):
            ws.cell(row=row, column=cc).border = border
        if link:
            b.hyperlink = link
        # высота строки по длине текста
        approx_len = len(str(value))
        lines = max(1, (approx_len // 120) + str(value).count("\n") + 1)
        ws.row_dimensions[row].height = max(22, 16 * lines + 6)
        row += 1
    return row + 1


def data_table(ws, row, headers, rows, header_color=NAVY, ncols=None):
    ncols = len(headers)
    for j, h in enumerate(headers, start=1):
        c = ws.cell(row=row, column=j, value=h)
        c.font = Font(name="Calibri", size=11, bold=True, color=WHITE)
        c.fill = PatternFill("solid", fgColor=header_color)
        c.alignment = Alignment(vertical="center", horizontal="center", wrap_text=True, indent=1)
        c.border = border
    ws.row_dimensions[row].height = 24
    row += 1
    for i, r in enumerate(rows):
        for j, v in enumerate(r, start=1):
            c = ws.cell(row=row, column=j, value=v)
            c.font = Font(name="Calibri", size=11, color="222222", bold=(j == 1 and isinstance(v, str) and False))
            c.fill = PatternFill("solid", fgColor=WHITE if i % 2 == 0 else "F8FAFC")
            c.alignment = Alignment(vertical="center", wrap_text=True, indent=1,
                                    horizontal="left" if j == 1 else "center")
            c.border = border
        row += 1
    return row + 1


r = 1
r = title(ws, r, "Тестовое задание — AI Intern Product Manager / AI Intern Product Builder (Vibe Coding)",
          sub="Кандидат: Fessto · LENIVINS.AI · декабрь 2026 · все цифры вымышлены и взяты из задания")
r = section(ws, r, "Задача №1 — интерактивный лендинг-отчёт «Свой отдел продаж или аутсорс»")
r = kv_table(ws, r, [
    ("Ссылка на опубликованную страницу", LANE, LANE),
    ("Ссылка на исходный код", SRC, SRC),
    ("Краткий вывод (2–4 предложения)", CONCLUSION),
    ("Фактическое время работы", TIME_SPENT),
    ("Использованные AI-инструменты и конструкторы", AI_TOOLS),
    ("Стек и реализация", "Одностраничный адаптивный лендинг: HTML + CSS + ванильный JS в одном файле index.html; графики, иконки и анимации — нативные HTML/CSS/SVG, без внешних JS-библиотек; шрифты Manrope и Unbounded (Google Fonts) с системным fallback; публикация — GitHub Pages. Бэкенд, авторизация и БД не используются."),
    ("Адаптивность", "Десктоп и мобильный экран 360 px: проверено в Chromium (viewport 360×780, DPR 2, touch) и на десктопе; горизонтальной прокрутки нет."),
])
r = section(ws, r, "Ключевые расчёты")
r = data_table(ws, r, ["Показатель", "Значение", "Формула / комментарий"], [
    ["Расчётная потребность", "7 менеджеров в смене", "48 ч полезной работы в день ÷ 7 полезных часов на менеджера = 6,86 → 7"],
    ["Базовый штат при графике 5/2", "10 человек", "7 × 7/5 = 9,8 → 10 (отдел работает 7 дней в неделю, сотрудник — 5 смен из 7)"],
    ["Базовый штат при графике 6/1 (из допущений)", "8 человек", "6,86 × 7/6 = 8,0 → 8 (6 смен из 7)"],
    ["Штат с резервом на отпуска, болезни и пики", "12 человек", "10 базовых × 1,2 (+20%) = 12: 10 в базе + 2 в резерве"],
    ["Пиковая потребность (оценка)", "17–27 менеджеров в смене", "День запуска: 48 × 420/176 ÷ 7 ≈ 16,4 → 17; пик: 48 × 690/176 ÷ 7 ≈ 26,9 → 27. Пик длится 2 дня — закрывать гибким контуром"],
    ["Нагрузка на менеджера у подрядчика", "5,2 ч из 7 ч (74%)", "48 ч ÷ 9,2 менеджера в смене; формально резерв, но 64% потока вечером и медиана первого касания 8 ч 40 мин"],
    ["Конверсия в полную оплату: горячие vs тёплые", "43% vs 7% (×6,1)", "43 ÷ 7 = 6,14; горячих в августе 18 в день против 176 тёплых контактов"],
], ncols=3)
r = section(ws, r, "Данные по периодам (июнь–август 2026)")
r = data_table(ws, r, ["Период", "Тёплые контакты в день", "Горячие заявки в день", "Тёплых за месяц (оценка)", "Горячих за месяц (оценка)", "Тёплых на 1 горячую"], [
    ["Июнь (30 дней)", 92, 9, 2760, 270, 10.2],
    ["Июль (31 день)", 127, 14, 3937, 434, 9.1],
    ["Август (31 день)", 176, 18, 5456, 558, 9.8],
], ncols=6)
r = section(ws, r, "Воронка: на 100 обращений")
r = data_table(ws, r, ["Этап", "Тёплые контакты, из 100", "Горячие заявки, из 100", "Переход к следующему шагу: тёплые", "Переход к следующему шагу: горячие"], [
    ["Начали диалог", 64, 82, "28% → заказ", "74% → заказ"],
    ["Оформили заказ или внесли деньги", 18, 61, "39% → полная оплата", "70% → полная оплата"],
    ["Полностью оплатили за 14 дней", 7, 43, "—", "—"],
], ncols=5)
r = section(ws, r, "Обязательные интерактивы — реализованы и проверены")
r = data_table(ws, r, ["Интерактив", "Что происходит при взаимодействии", "Статус"], [
    ["Переключатель периода: июнь / июль / август", "Меняются KPI в шапке (тёплые контакты, горячие заявки, контакты за месяц, соотношение), подсказка периода, итог за месяц, дельты и подсветка столбца графика. Столбцы графика также кликабельны.", "Работает"],
    ["Переключатель воронки: тёплые контакты / горячие заявки", "Меняются все три ступени воронки (64→18→7 / 82→61→43), конверсии между шагами, большая конверсия в оплату, пояснение и подсветка строки сравнения.", "Работает"],
    ["Слайдер «Менеджеров в смене» (2–14)", "Пересчитывается нагрузка на человека (48 ч ÷ N) и % от 7-часовой смены; статус «Дефицит» (>100%), «Баланс» (88–100%), «Резерв» (<88%); цвет и положение маркера, пояснение, штат под сценарий (5/2 и резерв +20%).", "Работает"],
    ["Кнопка «Показать рекомендацию»", "Открывает модальное окно: вывод, 3 причины, план перехода из 4 шагов. Закрытие: крестик, «Понятно», клик по фону, Esc; фокус удерживается в окне.", "Работает"],
], ncols=3)
r = section(ws, r, "Дополнительные факты из данных")
r = data_table(ws, r, ["Факт", "Значение", "Где показано"], [
    ["Вечерний пик", "64% контактов приходят с 18:30 до 22:30", "Блок 02"],
    ["Скорость первого касания", "Медиана 8 ч 40 мин; 6% — за 15 минут; 34% — за 3 рабочих часа; 65% сначала обрабатывает автоматика", "Блок 02"],
    ["Дни запусков", "420 контактов в среднем, 690 — максимум; 86 горячих заявок в пике; пик длится 2 дня", "Блок 02"],
    ["Команда подрядчика", "12 в штате; 9,2 в смене; 96 звонков и 118 сообщений на менеджера в день; 128 мин на телефоне; 6,2 ч активности", "Блок 04"],
    ["Период и режим работы", "Июнь–август 2026; отдел работает 7 дней в неделю", "Шапка, блоки 01–04"],
], ncols=3)

ws.freeze_panes = "A2"

# ---------- Лист «Задача 2» ----------
ws2 = wb.create_sheet("Задача 2")
ws2.sheet_view.showGridLines = False
headers = ["Дата и время", "Email", "Ссылка на отправителя", "Username", "Имя", "Chat ID", "ID обновления", "ISO timestamp", "Исходное сообщение", "Источник"]
widths2 = [19, 30, 26, 20, 24, 14, 16, 24, 42, 12]
for j, (h, w) in enumerate(zip(headers, widths2), start=1):
    c = ws2.cell(row=1, column=j, value=h)
    c.font = Font(name="Calibri", size=11, bold=True, color=WHITE)
    c.fill = PatternFill("solid", fgColor=NAVY)
    c.alignment = Alignment(vertical="center", horizontal="center", wrap_text=True)
    c.border = border
    ws2.column_dimensions[get_column_letter(j)].width = w
ws2.row_dimensions[1].height = 28
ws2.freeze_panes = "A2"
ws2.auto_filter.ref = "A1:J1"

# лёгкая настройка форматов для будущих строк
for row in range(2, 501):
    ws2.cell(row=row, column=1).number_format = "dd.mm.yyyy hh:mm:ss"
    ws2.cell(row=row, column=2).number_format = "@"
    ws2.cell(row=row, column=6).number_format = "@"
    ws2.cell(row=row, column=7).number_format = "@"

wb.save(OUT)
print("saved", OUT)
