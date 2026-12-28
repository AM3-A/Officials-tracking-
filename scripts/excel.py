"""Builds the English and the Arabic (right-to-left) Excel files."""
from datetime import date

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

HEAD = PatternFill("solid", fgColor="14463C")
RED = PatternFill("solid", bgColor="F9D6D2")
AMBER, GREEN = PatternFill("solid", fgColor="FDF2D8"), PatternFill("solid", fgColor="DDF1EA")
SRC_AR = {"Wikipedia": "ويكيبيديا", "World Bank": "البنك الدولي", "Wikidata": "ويكي بيانات", "CIA": "CIA"}
TEXT = {
    "en": {"font": "Arial", "size": 10, "sheets": ("Officials", "Changes", "About"),
           "cols": [("Country", 24), ("الدولة", 22), ("Government", 20), ("Post", 52), ("المنصب", 46), ("Name", 30), ("الاسم", 30), ("Arabic name source", 19), ("Status", 12),
                    ("Name comes from", 16), ("In office since", 15), ("Check", 36), ("Name on the CIA page", 30), ("CIA page updated", 17), ("Google", 10), ("Source", 10)],
           "log": [("Date noticed", 14), ("Country", 24), ("Post", 52), ("Change", 14), ("Before", 34), ("After", 34)], "log_keys": ("date", "country", "position", "change", "before", "after"),
           "search": "Search", "open": "Open", "status": {}, "ar_src": {},
           "newer": "Updated from {}", "added": "Added from {}", "same": "Confirmed by {}", "conflict": "Sources disagree: {} has {}", "outdated": "Likely outdated: new government since"},
    "ar": {"font": "Sakkal Majalla", "size": 14, "sheets": ("المسؤولون", "التغييرات", "عن الملف"),
           "cols": [("الدولة", 24), ("الحكومة", 20), ("المنصب", 52), ("الاسم", 36), ("الاسم بالإنجليزية", 34), ("مصدر الاسم العربي", 32), ("الحالة", 12), ("مصدر المعلومة", 16),
                    ("في المنصب منذ", 16), ("التحقق", 44), ("الاسم في موقع CIA", 32), ("تاريخ تحديث CIA", 18), ("بحث", 10), ("المصدر", 10)],
           "log": [("تاريخ الرصد", 15), ("الدولة", 24), ("المنصب", 52), ("نوع التغيير", 15), ("قبل", 36), ("بعد", 36)],
           "log_keys": ("date", "country_ar", "position_ar", "change_ar", "before_ar", "after_ar"),
           "search": "بحث", "open": "فتح", "status": {"current": "حالي", "acting": "بالإنابة", "vacant": "شاغر", "not listed": "غير مدرج"},
           "ar_src": {"manual": "تصحيحك", "reviewed": "مراجَع", "wikidata": "ويكي بيانات", "auto": "تهجئة آلية: يلزم التحقق"},
           "newer": "محدّث من {}", "added": "مضاف من {}", "same": "مؤكد من {}", "conflict": "اختلاف بين المصادر: {} يذكر {}", "outdated": "قديم على الأرجح: تغيرت الحكومة"},
}
ABOUT = {
    "en": lambda checked, days: [
        ("Main source", "CIA World Leaders (cia.gov), one page per government"),
        ("Newer names", "Wikipedia's lists of current leaders and ministers (CC BY-SA 4.0), the World Bank's list of governors, and Wikidata"),
        ("Which name wins", "The CIA's, unless another source names someone who took office after the CIA page was updated, or an official list published later names someone else. "
                            "For heads of state and government, Wikipedia's current list wins"),
        ("Check: empty", "Only the CIA lists this post. If the CIA date is red, verify before using"),
        ("Last checked (UTC)", checked), ("Red date", f"The CIA has not updated that country for more than {days} days: verify before using"),
        ("Arabic name source", "manual = your correction; reviewed = written and reviewed for this directory; wikidata = matched on Wikidata; auto = machine spelling, verify before official use"),
        ("Arabic post titles", "Translated for this directory, always in the masculine form. A title not yet translated is left empty"),
        ("United States, Palestine", "Not on the CIA site: leaders and main ministers only, from the other sources")],
    "ar": lambda checked, days: [
        ("المصدر الرئيس", "دليل قادة العالم في موقع وكالة الاستخبارات المركزية الأمريكية (CIA)، صفحة لكل حكومة"),
        ("الأسماء الأحدث", "قوائم ويكيبيديا للقادة والوزراء الحاليين (CC BY-SA 4.0)، وقائمة محافظي البنك الدولي، وويكي بيانات"),
        ("أي اسم يُعتمد؟", "اسم CIA، إلا إذا ذكر مصدر آخر من تولى المنصب بعد تاريخ تحديث صفحتها، أو ذكرت قائمة رسمية أحدث اسمًا آخر. أما رؤساء الدول والحكومات فتُعتمد لهم قائمة ويكيبيديا الحالية"),
        ("خانة التحقق فارغة", "المنصب مذكور في CIA فقط. إذا كان التاريخ بالأحمر فتحقق قبل الاستخدام"),
        ("آخر فحص (UTC)", checked), ("التاريخ بالأحمر", f"لم تُحدَّث صفحة الدولة منذ أكثر من {days} يومًا: تحقق قبل الاستخدام"),
        ("مسميات المناصب", "مترجمة لهذا الدليل بصيغة المذكر، وما لم يُترجم بعد يظهر بالإنجليزية"),
        ("الولايات المتحدة وفلسطين", "غير مدرجتين في موقع CIA: يظهر القادة والوزراء الرئيسون فقط من المصادر الأخرى")],
}


def day(v):
    return date.fromisoformat(v) if v else None


def safe(v):
    return "'" + v if isinstance(v, str) and v[:1] in "=+-@" and v else v


def write(path, officials, countries, changes, checked, stale_days, lang="en"):
    t, ar = TEXT[lang], lang == "ar"
    base, link = Font(name=t["font"], size=t["size"]), Font(name=t["font"], size=t["size"], color="0B5D4E", underline="single")
    right = Alignment(horizontal="right", readingOrder=2)
    src = lambda s: SRC_AR.get(s, s) if ar else s

    def sheet(ws, cols):
        ws.append([c for c, _ in cols])
        for i, (_, w) in enumerate(cols, 1):
            c = ws.cell(1, i)
            c.font, c.fill, c.alignment = Font(name=t["font"], size=t["size"], bold=True, color="FFFFFF"), HEAD, Alignment(vertical="center")
            ws.column_dimensions[get_column_letter(i)].width = w
        ws.row_dimensions[1].height = 26 if ar else 22
        ws.freeze_panes = "A2"
        ws.sheet_view.rightToLeft = ar

    def note(o):
        if o["check"] == "conflict":
            return t["conflict"].format(src(o["other"]), o["other_name"])
        return t[o["check"]].format(src(o["other"])) if o["check"] else ""

    wb = Workbook()
    ws = wb.active
    ws.title = t["sheets"][0]
    sheet(ws, t["cols"])
    for o in officials:
        c = countries[o["slug"]]
        name = o["name"] + (f", {o['honorific']}" if o["honorific"] else "")
        since = day(o["since"]) if o["check"] in ("newer", "added", "same") else None
        go = t["search"] if o["google"] else ""
        status, ars = t["status"].get(o["status"], o["status"]), t["ar_src"].get(o["ar_source"], o["ar_source"])
        if ar:
            row = [c["ar"], o["section_ar"], o["position_ar"] or o["position"], o["name_ar"], name, ars, status, src(o["source"]), since, note(o), o["cia_name"], day(c["updated"]), go, t["open"]]
            i_since, i_check, i_cia, i_go, i_src = 9, 10, 12, 13, 14
        else:
            row = [o["country"], c["ar"], o["section"], o["position"], o["position_ar"], name, o["name_ar"], ars, status, o["source"], since, note(o), o["cia_name"], day(c["updated"]), go, t["open"]]
            i_since, i_check, i_cia, i_go, i_src = 11, 12, 14, 15, 16
        ws.append([safe(x) for x in row])
        r = ws.max_row
        for i in range(1, len(row) + 1):
            ws.cell(r, i).font = base
        if not ar:
            for i in (2, 5, 7):
                ws.cell(r, i).alignment = right
        for i in (i_since, i_cia):
            ws.cell(r, i).number_format = "yyyy-mm-dd"
        if o["check"] in ("outdated", "conflict"):
            ws.cell(r, i_check).fill = AMBER
        elif o["check"] in ("newer", "added"):
            ws.cell(r, i_check).fill = GREEN
        if o["google"]:
            ws.cell(r, i_go).hyperlink, ws.cell(r, i_go).font = o["google"], link
        ws.cell(r, i_src).hyperlink = o["other_url"] if o["check"] in ("newer", "added") else c["url"]
        ws.cell(r, i_src).font = link
    last = ws.max_row
    ws.auto_filter.ref = f"A1:{get_column_letter(len(t['cols']))}{last}"
    a, b = get_column_letter(i_cia), get_column_letter(i_check)
    ws.conditional_formatting.add(f"{a}2:{a}{last}", FormulaRule(formula=[f'AND(${a}2<>"",${b}2="",TODAY()-${a}2>{stale_days})'], fill=RED))

    wc = wb.create_sheet(t["sheets"][1])
    sheet(wc, t["log"])
    for ch in changes:
        wc.append([safe(ch[k]) for k in t["log_keys"]])
        for i in range(1, 7):
            wc.cell(wc.max_row, i).font = base
    if changes:
        wc.auto_filter.ref = f"A1:F{wc.max_row}"

    wa = wb.create_sheet(t["sheets"][2])
    wa.sheet_view.rightToLeft = ar
    wa.column_dimensions["A"].width, wa.column_dimensions["B"].width = 28, 100
    for k, v in ABOUT[lang](checked, stale_days):
        wa.append([k, v])
        wa.cell(wa.max_row, 1).font = Font(name=t["font"], size=t["size"], bold=True)
        wa.cell(wa.max_row, 2).font = base
        for i in (1, 2):
            wa.cell(wa.max_row, i).alignment = Alignment(wrap_text=True, vertical="top")
    wb.save(path)
