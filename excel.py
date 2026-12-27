from datetime import date

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

HEAD = PatternFill("solid", fgColor="14463C")
RED = PatternFill("solid", bgColor="F9D6D2")
AMBER, GREEN = PatternFill("solid", fgColor="FDF2D8"), PatternFill("solid", fgColor="DDF1EA")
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


def day(v):
    return date.fromisoformat(v) if v else None


def note(o):
    return {"newer": f"Updated from {o['other']}", "added": f"Added from {o['other']}", "same": f"Confirmed by {o['other']}",
            "conflict": f"Sources disagree: {o['other']} has {o['other_name']}",
            "outdated": "Likely outdated: new government since"}.get(o["check"], "")


def safe(v):
    return "'" + v if isinstance(v, str) and v[:1] in "=+-@" and v else v


def write(path, officials, countries, changes, checked, stale_days):
    wb = Workbook()
    ws = wb.active
    ws.title = "Officials"
    _sheet(ws, ["Country", "الدولة", "Government", "Post", "Name", "الاسم بالعربية", "Arabic name source",
                "Status", "Name comes from", "In office since", "Check", "Name on the CIA page", "CIA page updated", "Google", "Source"],
           [24, 22, 20, 52, 30, 30, 19, 12, 16, 15, 34, 30, 17, 10, 12])
    for o in officials:
        c = countries[o["slug"]]
        name = o["name"] + (f", {o['honorific']}" if o["honorific"] else "")
        ws.append([safe(x) for x in (o["country"], c["ar"], o["section"], o["position"], name, o["name_ar"],
                                     o["ar_source"], o["status"], o["source"] if o["source"] != "CIA" or o["name"] else "")]
                  + [day(o["since"]) if o["check"] in ("newer", "added", "same") else None, note(o), safe(o["cia_name"]), day(c["updated"]),
                     "Search" if o["google"] else "", "Open"])
        r = ws.max_row
        for i in range(1, 16):
            ws.cell(r, i).font = BASE
        for i in (2, 6):
            ws.cell(r, i).alignment = Alignment(horizontal="right", readingOrder=2)
        for i in (10, 13):
            ws.cell(r, i).number_format = "yyyy-mm-dd"
        if o["check"] in ("outdated", "conflict"):
            ws.cell(r, 11).fill = AMBER
        elif o["check"] in ("newer", "added"):
            ws.cell(r, 11).fill = GREEN
        if o["google"]:
            ws.cell(r, 14).hyperlink, ws.cell(r, 14).font = o["google"], LINK
        ws.cell(r, 15).hyperlink = o["other_url"] if o["check"] in ("newer", "added") else c["url"]
        ws.cell(r, 15).font = LINK
    last = ws.max_row
    ws.auto_filter.ref = f"A1:O{last}"
    ws.conditional_formatting.add(f"M2:M{last}", FormulaRule(formula=[f'AND($M2<>"",$K2="",TODAY()-$M2>{stale_days})'], fill=RED))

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
    for k, v in [("Main source", "CIA World Leaders (cia.gov), one page per government"),
                 ("Newer names", "Wikipedia's lists of current leaders and ministers (CC BY-SA 4.0), the World Bank's list of governors, and Wikidata"),
                 ("Which name wins", "The CIA's, unless another source names someone who took office after the CIA page was updated, "
                                     "or an official list published later names someone else"),
                 ("Check: empty", "Only the CIA lists this post. If the CIA date is red, verify before using"),
                 ("Last checked (UTC)", checked),
                 ("Red date", f"The CIA has not updated that country for more than {stale_days} days: verify before using"),
                 ("Arabic name source", "manual = your correction; wikidata = matched to the person on Wikidata; "
                                        "auto = machine spelling, verify before official use"),
                 ("United States, Palestine", "Not on the CIA site: leaders and main ministers only, from the other sources")]:
        wa.append([k, v])
        wa.cell(wa.max_row, 1).font = Font(name="Arial", size=10, bold=True)
        wa.cell(wa.max_row, 2).font = BASE
        wa.cell(wa.max_row, 2).alignment = Alignment(wrap_text=True, vertical="top")
    wb.save(path)
