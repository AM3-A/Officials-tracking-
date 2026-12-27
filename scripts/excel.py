from datetime import date

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

HEAD = PatternFill("solid", fgColor="14463C")
RED = PatternFill("solid", bgColor="F9D6D2")
LINK = Font(name="Arial", size=10, color="0B5D4E", underline="single")
BASE = Font(name="Arial", size=10)


def _sheet(ws, headers, widths):
    ws.append(headers)
    for i, w in enumerate(widths, 1):
        c = ws.cell(1, i)
        c.font, c.fill = Font(name="Arial", size=10, bold=True, color="FFFFFF"), HEAD
        c.alignment = Alignment(vertical="center")
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.row_dimensions[1].height = 22
    ws.freeze_panes = "A2"


def safe(v):
    return "'" + v if isinstance(v, str) and v[:1] in "=+-@" and v else v


def write(path, officials, countries, changes, checked, stale_days):
    wb = Workbook()
    ws = wb.active
    ws.title = "Officials"
    _sheet(ws, ["Country", "الدولة", "Government", "Post", "Name", "الاسم بالعربية", "Arabic name source",
                "Status", "Source last updated", "Google", "Source"],
           [24, 22, 20, 52, 30, 30, 19, 12, 20, 10, 10])
    for o in officials:
        c = countries[o["slug"]]
        name = o["name"] + (f", {o['honorific']}" if o["honorific"] else "")
        ws.append([safe(x) for x in (o["country"], c["ar"], o["section"], o["position"], name, o["name_ar"],
                                     o["ar_source"], o["status"])] + [date.fromisoformat(c["updated"]),
                                     "Search" if o["google"] else "", "CIA"])
        r = ws.max_row
        for i in range(1, 12):
            ws.cell(r, i).font = BASE
        for i in (2, 6):
            ws.cell(r, i).alignment = Alignment(horizontal="right", readingOrder=2)
        ws.cell(r, 9).number_format = "yyyy-mm-dd"
        if o["google"]:
            ws.cell(r, 10).hyperlink, ws.cell(r, 10).font = o["google"], LINK
        ws.cell(r, 11).hyperlink, ws.cell(r, 11).font = c["url"], LINK
    last = ws.max_row
    ws.auto_filter.ref = f"A1:K{last}"
    ws.conditional_formatting.add(f"I2:I{last}", FormulaRule(formula=[f"TODAY()-$I2>{stale_days}"], fill=RED))

    wc = wb.create_sheet("Changes")
    _sheet(wc, ["Date noticed", "Country", "Post", "Change", "Before", "After"], [14, 24, 52, 14, 34, 34])
    for ch in changes:
        wc.append([safe(ch[k]) for k in ("date", "country", "position", "change", "before", "after")])
        for i in range(1, 7):
            wc.cell(wc.max_row, i).font = BASE
    if changes:
        wc.auto_filter.ref = f"A1:F{wc.max_row}"

    wa = wb.create_sheet("About")
    wa.column_dimensions["A"].width = 26
    wa.column_dimensions["B"].width = 95
    for k, v in [("Source", "CIA World Leaders (cia.gov), one page per government"),
                 ("Last checked (UTC)", checked),
                 ("Red date", f"The CIA has not updated that country for more than {stale_days} days: verify before using"),
                 ("Arabic name source", "manual = your correction; wikidata = matched to the person on Wikidata; "
                                        "auto = machine spelling, verify before official use"),
                 ("Not covered", "Governments the CIA does not list, including the United States and Palestine")]:
        wa.append([k, v])
        wa.cell(wa.max_row, 1).font = Font(name="Arial", size=10, bold=True)
        wa.cell(wa.max_row, 2).font = BASE
        wa.cell(wa.max_row, 2).alignment = Alignment(wrap_text=True, vertical="top")
    wb.save(path)
