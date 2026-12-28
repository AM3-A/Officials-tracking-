"""Reads the public CIA World Leaders pages (one HTML page per government)."""
import re
import time
import urllib.robotparser
from datetime import datetime

import requests
from bs4 import BeautifulSoup

BASE = "https://www.cia.gov/resources/world-leaders/foreign-governments/"
ROBOTS = "https://www.cia.gov/robots.txt"
DEFAULT_DELAY = 10  # seconds between pages, as asked for in the site's robots.txt


class PageError(Exception):
    pass


ABBR = [
    ("Dep.", "Deputy"), ("Min.", "Minister"), ("Pres.", "President"), ("Gen.", "General"),
    ("Govt.", "Government"), ("Sec.", "Secretary"), ("Dir.", "Director"), ("Chmn.", "Chairman"),
    ("Intl.", "International"), ("Mbr.", "Member"), ("Admin.", "Administration"),
    ("Dept.", "Department"), ("Ctte.", "Committee"), ("Org.", "Organization"),
]
SUFFIXES = {"jr", "sr", "ii", "iii", "iv"}


def expand(text):
    text = " ".join(text.split())
    for short, full in ABBR:
        text = re.sub(r"(?<![A-Za-z])" + re.escape(short), full, text)
    return text


def _case(word):
    """KEITA -> Keita, al-MANFI -> al-Manfi, O'BRIEN -> O'Brien. Mixed case is left alone."""
    def fix(part):
        m = re.fullmatch(r"(Mc|Mac|De|Di|La|Le)([A-Z]{3,})", part)  # McFADDEN
        if m:
            return m.group(1) + m.group(2).capitalize()
        if len(part) < 2 or not part.isupper() or re.fullmatch(r"[IVX]{2,}", part):
            return part
        if part.startswith("MC") and len(part) > 4:
            return "Mc" + part[2:].capitalize()
        return part.capitalize()
    return re.sub(r"[^\W\d_]+", lambda m: fix(m.group()), word)


def clean_name(raw):
    """Returns (name, honorific, status)."""
    text = " ".join(raw.split()).replace(" ,", ",")
    status = "current"
    if re.search(r"\bacting\b", text, re.I):
        status = "acting"
        text = re.sub(r"\(?\bacting\b\)?", "", text, flags=re.I)
    if not re.search(r"[^\W\d_]", text):
        return "", "", "not listed"
    if re.search(r"\bvacant\b", text, re.I):
        return "", "", "vacant"
    name, _, rest = text.partition(",")
    name, rest = name.strip(), rest.strip(" ,")
    if rest.lower().strip(".") in SUFFIXES:
        name, rest = f"{name} {rest}", ""
    name = " ".join(_case(w) for w in name.split())
    # A possessive 's after an all-caps word is not a new name part.
    return name, rest, status


def category(position, section):
    p = position.lower()
    if re.search(r"ambassador|permanent representative|charge d", p):
        return "diplomat"
    if re.search(r"bank|monetary authority", p) and re.search(r"governor|president|chairman|director|head", p):
        return "bank"
    national = not section or "national" in section.lower()
    if national and re.match(
        r"(chief of state|head of|president\b|co-prince|king|queen|sultan|emir|amir|pope|"
        r"supreme leader|prime minister|premier|chancellor(?! of the)|governor general|"
        r"presidency member|captain regent|federal president|state president|taoiseach|"
        r"monarch|grand duke|prince\b(?!ss)|chairman, (council of ministers|presidential))", p):
        return "head"
    return "minister"


def parse(html, country, slug):
    """Page HTML -> (updated_iso, rows). Relies on headings (h3 = section, h4 = post) + paragraph."""
    soup = BeautifulSoup(html, "html.parser")
    root = soup.find("main") or soup
    m = re.search(r"Last\s+Updated\s*:\s*(\d{1,2}/\d{1,2}/\d{4})", root.get_text(" "))
    updated = datetime.strptime(m.group(1), "%m/%d/%Y").date().isoformat() if m else None
    rows, section, started = [], "", False
    for h in root.find_all(["h2", "h3", "h4"]):
        label = h.get_text(" ", strip=True)
        if h.name == "h2":
            if started and "explore" in label.lower():
                break
            started = started or "leaders" in label.lower()
            continue
        if not started or not label:
            continue
        if h.name == "h3":
            section = expand(label)
            continue
        names = []
        for sib in h.find_next_siblings():
            if sib.name in ("h2", "h3", "h4") or sib.find(["h2", "h3", "h4"]):
                break
            if sib.name == "p":
                names.append(sib.get_text("", strip=False))
        position = expand(label)
        for raw in names or [""]:
            name, honorific, status = clean_name(raw)
            rows.append({
                "country": country, "slug": slug, "section": section, "position": position,
                "category": category(position, section), "name": name,
                "honorific": honorific, "status": status,
            })
    if not rows or not updated:
        raise PageError(f"{country}: page layout not recognised")
    return updated, rows


class Client:
    def __init__(self, user_agent):
        self.s = requests.Session()
        self.s.headers["User-Agent"] = user_agent
        self.agent = user_agent
        self.last = 0.0
        self.delay = DEFAULT_DELAY
        r = self.s.get(ROBOTS, timeout=40)
        r.raise_for_status()
        rp = urllib.robotparser.RobotFileParser()
        rp.parse(r.text.splitlines())
        self.robots = rp
        self.delay = max(DEFAULT_DELAY, rp.crawl_delay(user_agent) or 0)

    def page(self, slug):
        url = f"{BASE}{slug}/"
        if not self.robots.can_fetch(self.agent, url):
            raise PermissionError("The CIA site no longer allows automated reading of these pages.")
        err = None
        for _ in range(3):
            time.sleep(max(0, self.last + self.delay - time.monotonic()))
            self.last = time.monotonic()
            try:
                r = self.s.get(url, timeout=40)
            except requests.RequestException as e:
                err = e
                continue
            if r.status_code in (401, 403, 451):
                raise PermissionError(f"The CIA site refused the request (HTTP {r.status_code}).")
            if r.status_code == 200:
                r.encoding = "utf-8"
                return r.text
            err = PageError(f"HTTP {r.status_code}")
            if r.status_code == 404:
                break
        raise PageError(f"{slug}: {err}")
