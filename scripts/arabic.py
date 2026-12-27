"""Arabic names. Order of trust: your corrections file > Wikidata > automatic spelling."""
import csv
import difflib
import re
import time
import unicodedata
from datetime import date

import requests

API = "https://www.wikidata.org/w/api.php"
SPARQL = "https://query.wikidata.org/sparql"
ARAB = set("DZ BH KM DJ EG IQ JO KW LB LY MR MA OM QA SA SO SD SY TN AE YE".split())
GULF = set("SA QA AE KW BH".split())
SLAVIC = set("BA RS HR ME SI MK".split())
J_AS_Y = SLAVIC | set("PL CZ SK NO SE DK FI IS NL DE AT EE LV LT LI HU".split())
SPANISH = set("AR BO CL CO CR CU DO EC SV GQ GT HN MX NI PA PY PE ES UY VE".split())
RETRY_DAYS, REFRESH_DAYS = 45, 180


def fold(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", " ", s.replace("'", "").replace("’", "")).split()


# ---------- automatic spelling (fallback) ----------
COMMON = {}
for line in """
muhammad mohammed mohammad mohamed muhammed mohamad|محمد
mahmoud mahmud mamoud|محمود
ahmad ahmed|أحمد
hamad|حمد
hamid|حميد
hassan hasan|حسن
hussein husayn husain hussain hossein hosein|حسين
ali|علي
umar omar oumar|عمر
uthman othman osman ousman|عثمان
khalid khaled|خالد
khalifa khalifah|خليفة
abdullah abdallah abdoulaye|عبد الله
abd|عبد
abdul abdel|عبد ال+
ibrahim|إبراهيم
ismail|إسماعيل
yusuf youssef yousef yousuf|يوسف
musa moussa mousa|موسى
isa issa|عيسى
salih saleh|صالح
salim salem|سالم
salman|سلمان
sulayman suleiman sulaiman soleiman|سليمان
said saeed saeid|سعيد
saud|سعود
sultan|سلطان
faysal faisal|فيصل
fahd fahad|فهد
nasir nasser naser|ناصر
nawaf|نواف
turki|تركي
bandar|بندر
majid|ماجد
walid|وليد
waleed|وليد
tariq tarek|طارق
tahir taher|طاهر
mustafa mustapha moustapha|مصطفى
mansur mansour|منصور
marwan|مروان
adil adel|عادل
amin|أمين
amir|أمير
anwar|أنور
aziz|عزيز
badr|بدر
bakr|بكر
abu|أبو
bin ibn ben|بن
bint|بنت
fatima fatimah fatou fatoumata|فاطمة
aisha aicha|عائشة
maryam mariam|مريم
khadija khadijah|خديجة
layla leila laila|ليلى
hala|هالة
rania|رانيا
nur|نور
jamal gamal|جمال
jamil|جميل
karim kareem|كريم
kamal|كمال
latif|لطيف
rahman|رحمن
rahim|رحيم
rashid rachid|رشيد
rasul|رسول
wahhab wahab|وهاب
qadir kader|قادر
hakim|حكيم
habib|حبيب
haytham haitham|هيثم
hisham|هشام
imad|عماد
issam isam|عصام
jabir jaber|جابر
jasim jassim|جاسم
zayd zaid zayed zayid|زايد
ziyad ziad|زياد
yasin yassin|ياسين
yahya|يحيى
yasir yasser|ياسر
samir|سمير
sami|سامي
shaykh sheikh|الشيخ
din|دين
thani|ثاني
nahyan|نهيان
maktum maktoum|مكتوم
sabah|صباح
wafa|وفاء
najla|نجلاء
muna mona|منى
huda|هدى
abbas|عباس
abdulaziz abdelaziz|عبد العزيز
abdulrahman abderrahmane abdirahman|عبد الرحمن
hadi|هادي
fattah fatah|فتاح
allah|الله
madjid majeed|مجيد
kerim krim|كريم
hak haq|حق
sisi|سيسي
salam|سلام
ghani|غني
jalil|جليل
hafiz hafez|حافظ
habibullah|حبيب الله
nurud nour noor|نور
siraj|سراج
mourad murad|مراد
yacine|ياسين
kuwari|كواري
jadan jadaan|جدعان
mahdi|مهدي
reza|رضا
masoud massoud masud|مسعود
john|جون
james|جيمس
david|ديفيد
michael|مايكل
michel|ميشيل
peter|بيتر
paul|بول
pierre|بيير
jean|جان
jose|خوسيه
juan|خوان
carlos|كارلوس
luis|لويس
maria|ماريا
george|جورج
robert|روبرت
william|ويليام
charles|تشارلز
thomas|توماس
daniel|دانيال
joseph|جوزيف
antonio|أنطونيو
francisco|فرانسيسكو
alexander|ألكسندر
andrew|أندرو
anthony|أنتوني
christopher|كريستوفر
elizabeth|إليزابيث
emmanuel|إيمانويل
francois|فرانسوا
jacques|جاك
jorge|خورخي
mark|مارك
martin|مارتن
mary|ماري
patrick|باتريك
philip philippe|فيليب
richard|ريتشارد
simon|سيمون
stephen steven|ستيفن
victor|فيكتور
vladimir|فلاديمير
sergei sergey|سيرغي
adama|آداما
barrow|بارو
mamadou|مامادو
amadou|أمادو
smith|سميث
da|دا
de|دي
del|ديل
la|لا
van|فان
von|فون
""".strip().splitlines():
    keys, ar = line.split("|")
    for k in keys.split():
        COMMON[k] = ar

DIGRAPHS = [("tsch", "تش"), ("sch", "ش"), ("sh", "ش"), ("ch", "تش"), ("th", "ث"), ("kh", "خ"),
            ("gh", "غ"), ("dh", "ذ"), ("ph", "ف"), ("zh", "ج"), ("ck", "ك"), ("qu", "كو"),
            ("ou", "و"), ("oo", "و"), ("ee", "ي"), ("ea", "ي"), ("ei", "ي"), ("ie", "ي"),
            ("ey", "ي"), ("ai", "اي"), ("ay", "اي"), ("oy", "وي"), ("au", "او"), ("aw", "او"), ("aa", "ا")]
SINGLE = dict(zip("abcdefghijklmnopqrstuvwxyz",
                  "ا ب ك د ي ف غ ه ي ج ك ل م ن و ب ق ر س ت و ف و كس ي ز".split()))
INITIAL = {"a": "أ", "e": "إ", "i": "إ", "o": "أو", "u": "أو",
           "ou": "أو", "oo": "أو", "ee": "إي", "ea": "إي", "ei": "إي", "ie": "إي",
           "ai": "آي", "ay": "آي", "au": "أو", "aw": "أو", "aa": "آ", "oy": "أوي"}


def _word(w, iso):
    arab = iso in ARAB
    if w in COMMON:
        return COMMON[w]
    m = re.match(r"(abdel|abdul|abdal|abdol)(\w{3,})$", w)  # Abdelfattah, Abdulkarim
    if m:
        return "عبد ال" + _word(m.group(2), iso)
    m = re.match(r"(\w{3,}?)(ul|ud|ed|ad|ur|ir|ue|e)?(d+ine?)$", w) if w.endswith(("din", "dine", "ddin", "ddine")) else None
    if m:  # Noureddine, Sirajuddin
        return _word(m.group(1), iso) + " الدين"
    if len(w) == 1:
        return SINGLE.get(w, "") if w not in INITIAL else INITIAL[w]
    w = re.sub(r"([bcdfghjklmnpqrstvwxyz])\1", r"\1", w)
    tail = ""
    if iso in SLAVIC and len(w) > 3 and w.endswith("ic"):
        w, tail = w[:-2], "يتش"
    if arab and len(w) > 3 and w.endswith("ah"):
        w, tail = w[:-2], "ة"
    elif len(w) > 3 and w.endswith("e") and w[-2] not in "aeiou":
        w = w[:-1] if not arab else w
    out, i = "", 0
    while i < len(w):
        for d, ar in DIGRAPHS:
            if w.startswith(d, i):
                if i == 0 and d in INITIAL:
                    out += INITIAL[d]
                elif arab and d in ("ay", "ai", "ei"):
                    out += "ي"
                elif arab and d in ("aw", "au"):
                    out += "و"
                elif arab and d == "ch":
                    out += "ش"
                else:
                    out += ar
                i += len(d)
                break
        else:
            c, nxt = w[i], w[i + 1:]
            if i == 0 and c in INITIAL:
                out += INITIAL[c]
            elif c == "j" and iso in J_AS_Y and w[i - 1:i] != "d":
                out += "ي"
            elif c == "j" and iso in SPANISH:
                out += "خ"
            elif c == "d" and iso in SLAVIC and nxt[:1] == "j":
                pass
            elif c == "c" and iso in SLAVIC:
                out += "تس"
            elif c == "c" and nxt[:1] in ("e", "i", "y"):
                out += "س"
            elif arab and c in "aiu" and re.match(r"(?!sh|th|kh|gh|dh)[bcdfghjklmnpqrstvwxyz]{2}", nxt):
                pass  # short vowel before a consonant cluster is not written
            elif c == "e" and i > 2 and nxt in ("r", "n", "l", "rs"):
                pass
            else:
                out += SINGLE.get(c, "")
            i += 1
    return out + tail


def spell(name, iso):
    text = unicodedata.normalize("NFKD", name)
    text = "".join(c for c in text if not unicodedata.combining(c)).lower()
    text = re.sub(r"['’‘`.ʻʼʿʾ]", "", text)
    out = []
    for word in text.split():
        if word == "al":
            out.append("آل" if iso in GULF else "ال+")
            continue
        built, glue = "", False
        for part in word.split("-"):
            part = re.sub(r"[^a-z]", "", part)
            if not part:
                continue
            if part in ("al", "el", "ad", "ar", "as", "ash", "at", "az", "an") and "-" in word:
                built += (" " if built and not glue else "") + "ال"
                glue = True
                continue
            if part == "ul" and "-" in word:
                built, glue = built + " ال", True
                continue
            ar = _word(part, iso)
            built += ar if glue or not built else " " + ar
            glue = False
        if built:
            out.append(built)
    return " ".join(" ".join(out).replace("+ ", "").replace("+", "").split())


# ---------- Wikidata ----------
class Wikidata:
    def __init__(self, user_agent, cache, budget_seconds):
        self.s = requests.Session()
        self.s.headers["User-Agent"] = user_agent
        self.cache, self.deadline = cache, time.monotonic() + budget_seconds
        self.country_q, self.heads, self.failures = {}, {}, 0

    def alive(self):
        return self.failures < 8 and time.monotonic() < self.deadline

    def _get(self, url, params):
        for attempt in range(4):
            try:
                r = self.s.get(url, params=params, timeout=60)
                if r.status_code == 200:
                    data = r.json()
                    if "error" not in data:
                        self.failures = 0
                        return data
                wait = r.headers.get("Retry-After", "")
                time.sleep(min(int(wait) if wait.isdigit() else 3 * 2 ** attempt, 60))
            except (requests.RequestException, ValueError):
                time.sleep(3 * 2 ** attempt)
        self.failures += 1
        return None

    def load_countries(self):
        q = "SELECT ?iso ?c WHERE { ?c wdt:P297 ?iso }"
        for b in ((self._get(SPARQL, {"query": q, "format": "json"}) or {})
                  .get("results", {}).get("bindings", [])):
            self.country_q.setdefault(b["iso"]["value"], set()).add(b["c"]["value"].rsplit("/", 1)[1])
        q = """SELECT ?iso ?p ?en ?ar WHERE { ?c wdt:P297 ?iso . ?c wdt:P35|wdt:P6 ?p .
               ?p rdfs:label ?en FILTER(lang(?en)="en") ?p rdfs:label ?ar FILTER(lang(?ar)="ar") }"""
        for b in ((self._get(SPARQL, {"query": q, "format": "json"}) or {})
                  .get("results", {}).get("bindings", [])):
            self.heads.setdefault(b["iso"]["value"], []).append(
                (b["p"]["value"].rsplit("/", 1)[1], b["en"]["value"], b["ar"]["value"]))
        # Remember both lists, so a day when Wikidata is down changes nothing.
        if self.country_q:
            self.cache["_countries"] = {k: sorted(v) for k, v in self.country_q.items()}
        else:
            self.country_q = {k: set(v) for k, v in self.cache.get("_countries", {}).items()}
        if self.heads:
            self.cache["_heads"] = self.heads
        else:
            self.heads = self.cache.get("_heads", {})

    def head(self, name, iso):
        """Current head of state/government: tolerant of spelling differences."""
        best = max(((similar(name, en), q, ar) for q, en, ar in self.heads.get(iso, [])), default=None)
        return (best[1], best[2]) if best and best[0] >= 0.72 else None

    def by_article(self, titles):
        """Arabic names for known English Wikipedia articles: an exact match, no guessing."""
        have = self.cache.setdefault("_articles", {})
        today = date.today()
        need = [t for t in dict.fromkeys(titles) if t and (t not in have or
                (today - date.fromisoformat(have[t]["checked"])).days >= (REFRESH_DAYS if have[t]["ar"] else RETRY_DAYS))]
        for i in range(0, len(need), 50):
            if not self.alive():
                break
            part = need[i:i + 50]
            data = self._get(API, {"action": "wbgetentities", "sites": "enwiki", "titles": "|".join(part), "format": "json",
                                   "props": "labels|sitelinks", "languages": "ar", "sitefilter": "enwiki"})
            if data is None:
                continue
            found = {e.get("sitelinks", {}).get("enwiki", {}).get("title"): e.get("labels", {}).get("ar", {}).get("value")
                     for e in data.get("entities", {}).values()}
            for t in part:
                have[t] = {"ar": re.sub(r"\s*\(.*?\)", "", found.get(t) or "") or None, "checked": today.isoformat()}
        return {t: re.sub(r"\s*\(.*?\)", "", have[t]["ar"]) for t in titles if t in have and have[t]["ar"]}

    def lookup(self, name, iso, today=None):
        """Returns a cache entry {qid, ar, checked}; None when out of time or offline."""
        key, today = f"{iso}|{name}", today or date.today()
        hit = self.cache.get(key)
        if hit:
            age = (today - date.fromisoformat(hit["checked"])).days
            if age < (REFRESH_DAYS if hit.get("ar") else RETRY_DAYS):
                return hit
        if not self.alive() or not self.country_q.get(iso):
            return hit
        toks = name.split()
        ids = []
        for q in dict.fromkeys([name, f"{toks[0]} {toks[-1]}"]):
            data = self._get(API, {"action": "wbsearchentities", "search": q, "language": "en",
                                   "type": "item", "limit": 7, "format": "json"})
            if data is None:
                return hit
            ids += [r["id"] for r in data.get("search", []) if r["id"] not in ids]
            if ids:
                break
        match = None
        if ids:
            data = self._get(API, {"action": "wbgetentities", "ids": "|".join(ids[:10]), "format": "json",
                                   "props": "labels|aliases|claims", "languages": "en|ar|mul"})
            if data is None:
                return hit
            match = choose(name, self.country_q[iso], data.get("entities", {}).values())
        entry = {"checked": today.isoformat(), "qid": match and match[0], "ar": match and match[1]}
        self.cache[key] = entry
        return entry


def similar(a, b):
    """0..1. Weakest link between the shorter name's words and their best partner."""
    x, y = fold(a), fold(b)
    if not x or not y:
        return 0
    if len(x) > len(y):
        x, y = y, x
    if len(x) == 1 and len(y) > 1:
        return 0
    same = lambda i, j: COMMON.get(i) is not None and COMMON.get(i) == COMMON.get(j)
    scores = [max(1 if same(i, j) else difflib.SequenceMatcher(None, i, j).ratio() for j in y) for i in x]
    return min(scores)


def _claims(e, prop):
    for c in e.get("claims", {}).get(prop, []):
        v = c.get("mainsnak", {}).get("datavalue", {}).get("value")
        if v is not None and c.get("rank") != "deprecated":
            yield v


def choose(name, country_qids, entities):
    """The one living person of that country with that name, or None if unsure."""
    ok = []
    for e in entities:
        if "Q5" not in {v.get("id") for v in _claims(e, "P31")} or any(True for _ in _claims(e, "P570")):
            continue
        born = [v["time"] for v in _claims(e, "P569") if isinstance(v, dict)]
        if born and born[0][1:5].isdigit() and int(born[0][1:5]) < 1920:
            continue
        if not country_qids & {v.get("id") for v in _claims(e, "P27")}:
            continue
        names = [l["value"] for k, l in e.get("labels", {}).items() if k != "ar"]
        names += [a["value"] for k, l in e.get("aliases", {}).items() if k != "ar" for a in l]
        if not names or max(similar(name, n) for n in names) < 0.85:
            continue
        jobs = {v.get("id") for v in _claims(e, "P106")}
        official = bool(jobs & {"Q82955", "Q193391", "Q212238"}) or any(True for _ in _claims(e, "P39"))
        ok.append((official, e["id"], e.get("labels", {}).get("ar", {}).get("value")))
    if len(ok) > 1:
        ok = [o for o in ok if o[0]]
    return (ok[0][1], ok[0][2]) if len(ok) == 1 else None


# ---------- your corrections ----------
def load_overrides(path):
    out = {}
    if path.exists():
        with path.open(encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                if (r.get("name_ar") or "").strip():
                    out[((r.get("country") or "").strip().lower(), " ".join(fold(r.get("name") or "")))] = r["name_ar"].strip()
    return out


def override(over, country, name):
    k = " ".join(fold(name))
    return over.get((country.lower(), k)) or over.get(("", k))
