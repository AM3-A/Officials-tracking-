"""Second sources, used to replace CIA names that have gone out of date.

Every reader returns claims: {slug, role, name, title, since, as_of, src, url, acting, post}
  role   state | pm | gg | foreign | finance | defence | interior | bank | min:<subject>
  title  English Wikipedia article of the person, if there is one
  since  ISO date the person took office (None if unknown)
"""
import io
import re
import time
import unicodedata
import urllib.robotparser
from datetime import date
from urllib.parse import unquote, urlparse

import requests
from bs4 import BeautifulSoup

WIKI = "https://en.wikipedia.org/wiki/"
WIKI_API = "https://en.wikipedia.org/w/api.php"
SPARQL = "https://query.wikidata.org/sparql"
BANK_PDF = ("https://thedocs.worldbank.org/en/doc/45fc8267f59fdf50a364f6538c2817e7-0330032021/"
            "original/BankGovernors.pdf")
HEADS = "List_of_current_heads_of_state_and_government"
DATES = "List_of_current_state_leaders_by_date_of_assumption_of_office"
LISTS = {"foreign": "List_of_current_foreign_ministers", "finance": "List_of_current_finance_ministers",
         "defence": "List_of_current_defence_ministers", "interior": "List_of_current_interior_ministers"}
# Governments the CIA does not list. They are built from the other sources only.
EXTRA = {"united-states": ("United States", "الولايات المتحدة", "US"), "palestine": ("Palestine", "فلسطين", "PS")}
ALIASES = {
    "united-states": "united states of america;usa", "palestine": "state of palestine;palestine state of;palestinian territories",
    "burma": "myanmar;burma myanmar", "cabo-verde": "cape verde", "cote-divoire": "ivory coast;cote d ivoire",
    "congo-democratic-republic-of-the": "dr congo;democratic republic of the congo;congo dr;congo kinshasa",
    "congo-republic-of-the": "republic of the congo;congo;congo brazzaville", "timor-leste": "east timor",
    "holy-see-vatican-city": "vatican city;holy see;vatican city holy see", "turkey": "turkiye;republic of turkiye",
    "czechia": "czech republic", "eswatini": "swaziland", "north-macedonia": "macedonia;republic of north macedonia",
    "korea-north": "north korea;korea democratic peoples republic of", "korea-south": "south korea;korea republic of;korea",
    "micronesia-federated-states-of": "micronesia;federated states of micronesia", "laos": "lao peoples democratic republic;lao pdr",
    "russia": "russian federation", "syria": "syrian arab republic", "iran": "iran islamic republic of",
    "egypt": "egypt arab republic of", "venezuela": "venezuela republica bolivariana de;venezuela rb;venezuela bolivarian republic of",
    "yemen": "yemen republic of", "slovakia": "slovak republic", "kyrgyzstan": "kyrgyz republic", "vietnam": "viet nam",
    "brunei": "brunei darussalam", "bolivia": "bolivia plurinational state of;plurinational state of bolivia",
    "tanzania": "united republic of tanzania", "moldova": "republic of moldova", "somalia": "somalia federal republic of;federal republic of somalia",
    "saint-kitts-and-nevis": "st kitts and nevis", "saint-lucia": "st lucia",
    "saint-vincent-and-the-grenadines": "st vincent and the grenadines", "china": "peoples republic of china",
    "gambia-the": "gambia the;the gambia;gambia", "bahamas-the": "bahamas the;the bahamas;bahamas", "taiwan": "republic of china",
    "netherlands": "kingdom of the netherlands;the netherlands", "south-sudan": "republic of south sudan",
    "kosovo": "republic of kosovo", "united-kingdom": "united kingdom of great britain and northern ireland",
}


def plain(s):
    s = unicodedata.normalize("NFKD", s.replace("đ", "d").replace("Đ", "D").replace("ð", "d").replace("ł", "l").replace("ø", "o"))
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return " ".join(re.sub(r"[^a-z0-9]+", " ", re.sub(r"['’‘ʼʻʾʿ`]", "", s)).split())


class Places:
    def __init__(self, listing):
        self.by = {}
        for c in listing:
            self.by[plain(c["country"])] = c["slug"]
            self.by[plain(" ".join(reversed(c["country"].split(", "))))] = c["slug"]
        for slug, (name, _, _) in EXTRA.items():
            self.by[plain(name)] = slug
        for slug, names in ALIASES.items():
            for n in names.split(";"):
                self.by[plain(n)] = slug

    def find(self, text):
        t = plain(re.sub(r"\[[^\]]*\]|\([^)]*\)|[*+]", " ", text))
        return self.by.get(t) or self.by.get(re.sub(r"^the ", "", t)) or self.by.get(plain(text))


# ---------- same person, different spelling ----------
SKIP = {"al", "el", "bin", "bint", "ibn", "abd", "dr", "mr", "mrs", "ms", "sir", "dame", "prince", "princess", "sheikh",
        "shaikh", "shaykh", "general", "gen", "major", "colonel", "lieutenant", "mp", "de", "da", "do", "dos", "di", "von",
        "van", "der", "jr", "ii", "iii", "iv", "ul", "aka"}


NICK = {k: v for v, ks in {"alexander": "alyaksandr aliaksandr aleksandr oleksandr aleksander alexandr", "isaac": "yitzhak itzhak yitzchak",
                           "benjamin": "binyamin", "ferdinand": "bongbong", "michael": "mikhail mykhailo mikalay", "nicholas": "nikolai nikolay mykola"}.items()
        for k in ks.split()}


def _bones(t):
    t = t.replace("ph", "f").replace("kh", "k").replace("gh", "g").replace("ou", "u").replace("q", "k").replace("c", "k")
    t = re.sub(r"[aeiouwyh]", "", t.replace("dh", "d").replace("j", "k").replace("g", "k").replace("z", "s"))
    return re.sub(r"(.)\1+", r"\1", t)


def _abd(t):
    """Abd al-Aziz, Abdul Aziz, Abdulaziz, Abdel Aziz -> abdaziz"""
    return re.sub(r"\babd(?!ull?ah?\b|all?ah?\b|ou)(?:ul|el|al|ol|er|ur)? ?(?:al |el |ul )?(\w{3,})", r"abd\1", t)


def same_person(a, b):
    from difflib import SequenceMatcher
    ratio = lambda x, y: SequenceMatcher(None, x, y).ratio()
    pa, pb = plain(re.sub(r"\([^)]*\)", " ", a)), plain(re.sub(r"\([^)]*\)", " ", b))
    pa, pb = (" ".join(NICK.get(w, w) for w in _abd(p).split()) for p in (pa, pb))
    if not pa or not pb:
        return False
    x = [t for t in pa.split() if t not in SKIP and len(t) > 1] or pa.split()
    y = [t for t in pb.split() if t not in SKIP and len(t) > 1] or pb.split()
    if len(x) > len(y):
        x, y = y, x

    def link(i, j):
        r = ratio(i, j)
        if min(len(i), len(j)) >= 6 and (i.startswith(j) or j.startswith(i)):
            return 0.9
        bi, bj = _bones(i), _bones(j)
        if len(bi) >= 2 and bi == bj and r >= 0.4:
            return 1.0
        if len(bi) >= 3 and len(bj) >= 3:
            r = max(r, ratio(bi, bj) - 0.05)
        return r
    best = [max(link(i, j) for j in y) for i in x]
    if ratio(pa.replace(" ", ""), pb.replace(" ", "")) >= 0.84 and (len(x) != len(y) or min(best) >= 0.5):
        return True
    if len(x) == 1:
        return best[0] >= 0.85 and (len(y) == 1 or len(x[0]) > 4)
    if min(best) >= 0.68:
        return True
    # Two exact names out of a long one (extra middle names on both sides), or same surname and a short first name.
    if len(x) >= 4 and sum(r >= 0.85 for r in best) >= 3 and ratio(x[0], y[0]) >= 0.85:
        return True
    tx, ty = pa.split(), pb.split()
    return len(x) <= 2 and tx[-1] == ty[-1] and len(tx[-1]) > 3 and min(len(tx[0]), len(ty[0])) > 1 and (
        tx[0].startswith(ty[0]) or ty[0].startswith(tx[0]))


# ---------- helpers ----------
MONTHS = {m: i for i, m in enumerate("january february march april may june july august september october november december".split(), 1)}


def when(text):
    """'30 May 2023', 'May 30, 2023', 'January 2023', '2023' -> ISO. Vague dates use their first day."""
    t = re.sub(r"\[[^\]]*\]", " ", text)
    m = re.search(r"(\d{1,2})\s+([A-Z][a-z]+)\s+(\d{4})", t)
    if m and m.group(2).lower() in MONTHS:
        parts = int(m.group(3)), MONTHS[m.group(2).lower()], int(m.group(1))
    else:
        m = re.search(r"([A-Z][a-z]+)\s+(\d{1,2}),?\s+(\d{4})", t)
        if m and m.group(1).lower() in MONTHS:
            parts = int(m.group(3)), MONTHS[m.group(1).lower()], int(m.group(2))
        else:
            m = re.search(r"([A-Z][a-z]+)\s+(\d{4})", t)
            if m and m.group(1).lower() in MONTHS:
                parts = int(m.group(2)), MONTHS[m.group(1).lower()], 1
            else:
                m = re.search(r"\b(19|20)\d{2}\b", t)
                if not m:
                    return None
                parts = int(m.group()), 1, 1
    try:
        return date(*parts).isoformat()
    except ValueError:
        return None


def grid(table):
    """Table -> rows of cells, with row and column spans filled in."""
    rows, hold = [], {}
    for tr in table.find_all("tr"):
        row, col, cells = [], 0, iter(tr.find_all(["td", "th"], recursive=False))
        while True:
            if col in hold:
                cell, left = hold.pop(col)
                row.append((cell, False))
                if left > 1:
                    hold[col] = (cell, left - 1)
                col += 1
                continue
            cell = next(cells, None)
            if cell is None:
                if any(c > col for c in hold):
                    row.append((None, False))
                    col += 1
                    continue
                break
            num = lambda k: int(re.sub(r"\D", "", str(cell.get(k) or "1")) or 1)
            for _ in range(min(num("colspan"), 12)):
                row.append((cell, True))
                if num("rowspan") > 1:
                    hold[col] = (cell, num("rowspan") - 1)
                col += 1
        rows.append(row)
    return rows


def text(cell):
    return " ".join(cell.get_text(" ").split()) if cell else ""


def article(a):
    h = a.get("href", "")
    if "redlink" in h or "new" in (a.get("class") or []):
        return None
    m = re.search(r"/wiki/([^?#]+)$", h) or re.match(r"\./([^?#]+)$", h)
    t = unquote(m.group(1)).replace("_", " ") if m else None
    return t if t and not re.match(r"(File|Special|Help|Category|Template|Wikipedia):", t) else None


def person(cell):
    """First real link of a cell (or its plain text) -> (name, article, trailing text)."""
    for a in cell.find_all("a"):
        t = " ".join(a.get_text(" ").split())
        if t and not a.find_parent("sup") and not t.startswith("[") and not a.find("img") and len(t) > 2:
            return t, article(a), text(cell)
    t = re.sub(r"\[[^\]]*\]|\([^)]*\)", " ", text(cell))
    return " ".join(t.split()), None, text(cell)


NOBODY = re.compile(r"^(vacant|none|n/?a|tbd|tba|unknown|disputed|—|–|-)?$", re.I)
RANKS = re.compile(r"^((lieutenant|major|brigadier|army|staff|colonel|vice|rear)[ -])*(general|colonel|admiral|marshal|dr\.?|sir|dame)\s+(?=\S+ \S)", re.I)


# ---------- Wikipedia ----------
def leader_role(title):
    t = title.lower()
    if re.search(r"personal rep|representative|crown prince|general secretary|first secretary|people's assembly|elect\b|designate|"
                 r"deputy|vice|governorate|chairman of the state affairs|leader of the|head of the .*(party|council of state)", t):
        return None
    if re.search(r"governor[- ]general", t):
        return "gg"
    if re.search(r"(sovereignty|presidential|presidency|leadership) council", t):
        return "state"
    if re.search(r"prime minister|premier|chancellor|head of government|taoiseach|council of ministers|president of the government|"
                 r"minister of state|cabinet secretary|minister-president|chief minister", t):
        return "pm"
    if re.search(r"president|king|queen|sultan|em[ie]r|amir|prince|grand duke|emperor|pope|supreme leader|head of state|"
                 r"captain regent|captains regent|monarch|sovereign|o le ao|yang di", t):
        return "state"
    return None


def parse_heads(html, places):
    out = []
    for table in BeautifulSoup(html, "html.parser").find_all("table"):
        rows = grid(table)
        head = next(([text(c).lower() for c, _ in r] for r in rows if r and any("head of state" in text(c).lower() for c, _ in r)), None)
        if not head or not head[0].startswith("state"):
            continue
        for r in rows:
            slug = places.find(text(r[0][0])) if r and r[0][0] else None
            if not slug:
                continue
            seen = set()
            for (cell, fresh), h in list(zip(r, head))[1:]:
                if not cell or not fresh or id(cell) in seen or "head of" not in h:
                    continue
                seen.add(id(cell))
                for i in cell.find_all(["i", "em"]):  # italics = not yet in office
                    i.extract()
                full = re.sub(r"\[[^\]]*\]", "", text(cell))
                title, sep, name = full.partition("–")
                role = leader_role(title)
                if not sep or not role or NOBODY.match(name.strip()):
                    continue
                link = next((a for a in cell.find_all("a") if a.get_text(strip=True) and plain(a.get_text(" ")) in plain(name)
                             and not a.find_parent("sup")), None)
                name = " ".join((link.get_text(" ") if link else re.sub(r"\([^)]*\)", "", name)).split())
                out.append({"slug": slug, "role": role, "name": name, "title": link and article(link), "since": None,
                            "post": " ".join(re.sub(r"\b(Acting|Caretaker|Interim|Transitional)\b", "", title).split()),
                            "acting": bool(re.search(r"acting|caretaker|interim|transition", title, re.I)),
                            "src": "Wikipedia", "url": WIKI + HEADS})
        if len({c["slug"] for c in out}) > 100:
            break  # the later tables hold territories and rival governments
    return out


def parse_dates(html, places):
    """{(slug, article or plain name): [(date, office)]}"""
    out = {}
    for table in BeautifulSoup(html, "html.parser").find_all("table"):
        rows = grid(table)
        head = [text(c).lower() for c, _ in rows[0]] if rows else []
        if not {"leader", "state"} <= set(head) or not any(h.startswith("assumed") for h in head):
            continue
        a, l, s = next(i for i, h in enumerate(head) if h.startswith("assumed")), head.index("leader"), head.index("state")
        o = head.index("office") if "office" in head else None
        # From 2022 on, the year stands only in the heading above the table.
        above = table.find_previous(["h2", "h3", "h4"])
        year = re.fullmatch(r"\s*(20\d{2})\s*(\[.*)?", text(above)) if above else None
        for r in rows[1:]:
            if len(r) <= max(a, l, s) or not all(r[i][0] for i in (a, l, s)):
                continue
            day, slug = re.sub(r"\[[^\]]*\]", "", text(r[a][0])), places.find(text(r[s][0]))
            if year and not re.search(r"\b(19|20)\d{2}\b", day):
                day += " " + year.group(1)
            d = when(day)
            name, title, _ = person(r[l][0])
            cell = r[o][0] if o is not None and len(r) > o else None
            # 'Prime Minister: 2003 - 2014 / President: 28 August 2014 - present': each office has its own date.
            held = [(when(t.partition(":")[2]), t.partition(":")[0]) for t in (text(li) for li in (cell.find_all("li") if cell else []))
                    if ":" in t and "present" in t]
            held = [h for h in held if h[0]] or [(d, text(cell))]
            if d and slug:
                for k in {title, plain(name)} - {None}:
                    out.setdefault((slug, k), []).extend(held)
    return out


def add_dates(claims, dates):
    for c in claims:
        rows = dates.get((c["slug"], c["title"])) or dates.get((c["slug"], plain(c["name"]))) or []
        fit = [d for d, office in rows if leader_role(office.split(";")[0]) == c["role"]
               or any(leader_role(x) == c["role"] for x in office.split(";"))]
        if len(rows) == 1 or fit:
            c["since"] = max(fit) if fit else rows[0][0]


def parse_ministers(html, role, places):
    out, page = [], LISTS[role]
    for table in BeautifulSoup(html, "html.parser").find_all("table"):
        rows = grid(table)
        head = [text(c).lower() for c, _ in rows[0]] if rows else []
        who = next((i for i, h in enumerate(head) if "minister" in h), None)
        start = next((i for i, h in enumerate(head) if "assumed" in h or h in ("since", "took office")), None)
        if who is None or not head[0].startswith(("state", "country")):
            continue
        for r in rows[1:]:
            if len(r) <= who or not r[who][1] or not r[0][0]:
                continue
            slug = places.find(text(r[0][0]))
            if not slug or any(c["slug"] == slug for c in out):
                continue
            name, title, full = person(r[who][0])
            if NOBODY.match(name) or re.search(r"second minister|deputy|vacant", full, re.I):
                continue
            # A cell can end up under the wrong header when the row has fewer cells: look for the last date instead.
            days = [when(text(c)) for c, _ in r[who + 1:] if c is not None and re.search(r"\b(19|20)\d{2}\b", text(c))]
            since = when(text(r[start][0])) if start is not None and len(r) > start and r[start][0] else None
            out.append({"slug": slug, "role": role, "name": RANKS.sub("", name), "title": title,
                        "since": since or (days[-1] if days else None), "post": "", "src": "Wikipedia",
                        "acting": bool(re.search(r"\b(acting|interim|caretaker)\b", full, re.I)), "url": WIKI + page})
    return out


# ---------- World Bank governors ----------
def pdf_words(data):
    import pdfplumber
    pages = []
    with pdfplumber.open(io.BytesIO(data)) as pdf:
        for p in pdf.pages:
            words = p.extract_words(extra_attrs=["fontname"], keep_blank_chars=False, x_tolerance=1.5)
            pages.append([(w["x0"] / p.width, w["top"], w["text"], "bold" in w["fontname"].lower()) for w in words])
    return pages


def parse_bank(pages, places):
    """Three columns: member | governor | alternate. A bold line starts a person, the lines under it are the title."""
    out, as_of = [], None
    for words in pages:
        m = re.search(r"([A-Z][a-z]+ \d{1,2}, \d{4})", " ".join(w[2] for w in sorted(words, key=lambda w: (round(w[1]), w[0]))[-40:]))
        as_of = (when(m.group(1)) if m else None) or as_of
        hx = {w[2]: w[0] for w in words if w[3] and w[2] in ("Member", "Governor", "Alternate")}
        if len(hx) < 3:
            continue
        top = max(w[1] for w in words if w[3] and w[2] in ("Member", "Governor", "Alternate"))
        g, a = hx["Governor"] - 0.01, hx["Alternate"] - 0.01
        cols = {"m": [], "g": [], "a": []}
        for x, y, t, b in words:
            if y > top + 5:
                cols["m" if x < g else "g" if x < a else "a"].append((y, x, t, b))
        lines = {}
        for k, ws in cols.items():
            ls = []
            for y, x, t, b in sorted(ws):
                if ls and abs(ls[-1][0] - y) < 4:
                    ls[-1][1].append((x, t))
                    ls[-1][2] = ls[-1][2] and b
                else:
                    ls.append([y, [(x, t)], b])
            lines[k] = [(y, " ".join(t for _, t in sorted(ts)), b) for y, ts, b in ls]
        members = []
        for y, t, _ in lines["m"]:
            if re.match(r"[*+] Not a|Corporate", t):
                continue
            if members and y - members[-1][2] < 20 and not places.find(members[-1][1]):
                members[-1] = [members[-1][0], members[-1][1] + " " + t, y]
            else:
                members.append([y, t, y])
        for k in ("g", "a"):
            block = None
            blocks = []
            for y, t, b in lines[k]:
                if b and block and not block[2] and y - block[0] < 40:
                    block[1] += " " + t  # a long name on two lines
                elif b:
                    block = [y, t, []]
                    blocks.append(block)
                elif block:
                    block[2].append(t)
            for y, name, below in blocks:
                near = min(members, key=lambda m: abs(m[0] - y), default=None)
                if not near or abs(near[0] - y) > 14:
                    continue
                slug = places.find(near[1])
                title = []
                for t in below[:5]:
                    if title and re.match(r"(Minist(ry|[èe]re|[ée]rio|erio)|Department|Office of|Treasury\b|Bank of|Banco|Banque|Central Bank|[\w ]*\bBank$|\d|P\.? ?O|B\.? ?P)", t):
                        break
                    title.append(t)
                title = " ".join(title)
                name = re.sub(r"^((H\.? ?E\.?|Hon\.?|Mr\.?|Mrs\.?|Ms\.?|Dr\.?|Prof\.?|Sen\.?|Rt\.?|Right|The|Honou?rable|Sir|Dato'?|Datuk|Seri)\s+)+", "", name).split(",")[0].strip()
                if not slug or not name:
                    continue
                role = None
                if not re.search(r"deput\w*\b(?! (prime|premier))|vice[- ](?!(prime|premier|president|chancellor))|delegate|under|permanent|director|advis|assistant|second|viceminist|\bII\b", title, re.I):
                    if re.search(r"minister|secretary of (the )?(treasury|finance)|treasurer|chancellor", title, re.I) and \
                            re.search(r"\bfinances?\b|treasur|exchequer", title, re.I):
                        role = "finance"
                    elif re.match(r"(governor|president|chair)", title, re.I) and re.search(r"bank|monetary|reserve", " ".join(below[:3]), re.I) \
                            and not re.search(r"development bank|investment bank", title, re.I):
                        role = "bank"
                if role and not any(c["slug"] == slug and c["role"] == role for c in out):
                    out.append({"slug": slug, "role": role, "name": " ".join(name.split()), "title": None, "since": None,
                                "post": title, "acting": bool(re.search(r"\bacting|interim", title, re.I)), "src": "World Bank", "url": BANK_PDF})
    for c in out:
        c["as_of"] = as_of
    return out if as_of else []


# ---------- Wikidata: every other minister ----------
STOP = set("minister ministers ministry secretary of for the and state in charge federal national cabinet government republic s "
           "department affairs acting".split())


def subject(label):
    w = plain(label.replace("defence", "defense").replace("labour", "labor")).split()
    return [x for x in w if x not in STOP]


def wikidata_ministers(get, country_q, iso_slug):
    """People whose 'position held' is a minister of the country, with a start and no end date."""
    q2slug = {}
    for iso, qs in country_q.items():
        if iso in iso_slug:
            for q in qs:
                q2slug[q] = iso_slug[iso]
    ids, best = sorted(q2slug), {}
    for i in range(0, len(ids), 12):
        values = " ".join("wd:" + q for q in ids[i:i + 12])
        data = get(SPARQL, {"format": "json", "query": f"""SELECT ?c ?p ?en ?post ?start ?t WHERE {{
  VALUES ?c {{ {values} }} ?pos wdt:P1001|wdt:P17 ?c ; rdfs:label ?post . FILTER(lang(?post)="en")
  FILTER(REGEX(?post, "minister|secretary of", "i")) ?p p:P39 ?st . ?st ps:P39 ?pos ; pq:P580 ?start .
  FILTER(?start > "2021-01-01T00:00:00Z"^^xsd:dateTime) FILTER NOT EXISTS {{ ?st pq:P582 ?end }}
  FILTER NOT EXISTS {{ ?p wdt:P570 ?dead }} ?p rdfs:label ?en FILTER(lang(?en)="en")
  OPTIONAL {{ ?a schema:about ?p ; schema:isPartOf <https://en.wikipedia.org/> ; schema:name ?t }} }}"""})
        for b in (data or {}).get("results", {}).get("bindings", []):
            v = lambda k: b.get(k, {}).get("value")
            slug, post, start = q2slug.get(v("c").rsplit("/", 1)[1]), v("post"), v("start")[:10]
            subj = " ".join(subject(post))
            if not slug or not subj or start > date.today().isoformat() or re.search(
                    r"deputy|prime|shadow|junior|vice|parliamentary|assistant|former|minister of state|first minister|list of|under-?secretary|state secretary|"
                    r"secretary of state of", post, re.I) or (re.search(r"secretary of state", post, re.I) and slug != "united-kingdom"):
                continue
            key = (slug, subj)
            if key not in best or start > best[key]["since"]:
                best[key] = {"slug": slug, "role": "min:" + subj, "name": v("en"), "title": v("t"), "since": start, "post": post,
                             "acting": False, "src": "Wikidata", "url": v("p").replace("http:", "https:")}
        time.sleep(1)
    return list(best.values())


# ---------- collecting ----------
class Web:
    def __init__(self, agent):
        self.s = requests.Session()
        self.s.headers["User-Agent"] = agent
        self.agent = agent

    def wiki(self, page):
        for i in range(4):
            r = self.s.get(WIKI_API, params={"action": "parse", "page": page, "prop": "text", "format": "json",
                                             "formatversion": 2, "redirects": 1, "maxlag": 5}, timeout=60)
            if r.status_code == 200 and "parse" in r.json():
                time.sleep(1)
                return r.json()["parse"]["text"]
            time.sleep(5 * 2 ** i)
        raise RuntimeError(f"Wikipedia: {page} (HTTP {r.status_code})")

    def allowed(self, url):
        u = urlparse(url)
        r = self.s.get(f"{u.scheme}://{u.netloc}/robots.txt", timeout=40)
        if r.status_code in (401, 403):
            return False
        rp = urllib.robotparser.RobotFileParser()
        rp.parse(r.text.splitlines() if r.status_code == 200 else [])
        return rp.can_fetch(self.agent, url)

    def bank(self):
        if not self.allowed(BANK_PDF):
            raise RuntimeError("World Bank: automated reading not allowed")
        r = self.s.get(BANK_PDF, timeout=90)
        r.raise_for_status()
        if r.content[:4] != b"%PDF":
            raise RuntimeError("World Bank: not a PDF")
        return r.content


def collect(web, places, store, today, wikidata=None):
    """Reads every source. A source that fails, or looks broken, keeps its last good copy. Returns (claims, notes)."""
    def heads():
        c = parse_heads(web.wiki(HEADS), places)
        add_dates(c, parse_dates(web.wiki(DATES), places))
        return c
    jobs = {"leaders": (heads, 150)}
    for role, page in LISTS.items():
        jobs[role] = (lambda role=role, page=page: parse_ministers(web.wiki(page), role, places), 100)
    jobs["worldbank"] = (lambda: parse_bank(pdf_words(web.bank()), places), 100)
    if wikidata:
        jobs["wikidata"] = (wikidata, 1)
    claims, notes, saved = [], {}, store.setdefault("lists", {})
    for name, (job, least) in jobs.items():
        try:
            got = job()
            n = len({c["slug"] for c in got})
            if n < least:
                raise RuntimeError(f"only {n} countries found")
            saved[name] = {"read": today, "claims": got}
            notes[name] = {"ok": True, "read": today, "claims": len(got), "countries": n}
        except Exception as e:  # one broken source must never stop the update
            old = saved.get(name, {"read": None, "claims": []})
            if old["read"] and (date.fromisoformat(today) - date.fromisoformat(old["read"])).days > 30:
                old = {"read": old["read"], "claims": []}
            notes[name] = {"ok": False, "read": old["read"], "claims": len(old["claims"]), "error": str(e)[:200]}
            got = old["claims"]
        for c in got:
            c.setdefault("as_of", None)
            c["as_of"] = c["as_of"] or saved.get(name, {}).get("read")
            claims.append(c)
        print("SOURCE", name, notes[name], flush=True)
    return claims, notes


def settle(claims, store, today):
    """Anyone can edit Wikipedia and Wikidata, so a new minister must still be there on the next day's reading.
    The leaders page is protected and the World Bank list is official: those count at once."""
    first, out = "settled" not in store, []
    done, wait = store.setdefault("settled", {}), store.setdefault("waiting", {})
    now = {}
    for c in claims:
        if c["src"] == "World Bank" or c["role"] in ("state", "pm", "gg"):
            out.append(c)
            continue
        k = f"{c['slug']}|{c['role']}|{c['src']}"
        now[k] = c
        old = done.get(k)
        if first or (old and same_person(old["name"], c["name"])):
            done[k] = {**c, "seen": today}
            wait.pop(k, None)
        else:
            w = wait.get(k)
            if w and same_person(w["name"], c["name"]) and w["on"] < today:
                done[k] = {**c, "seen": today}
                wait.pop(k)
            elif not w or not same_person(w["name"], c["name"]):
                wait[k] = {"name": c["name"], "on": today}
    for k in list(wait):
        if k not in now:
            wait.pop(k)
    for k, c in list(done.items()):
        if (date.fromisoformat(today) - date.fromisoformat(c["seen"])).days > 7:
            done.pop(k)
        else:
            out.append(c)
    return out
