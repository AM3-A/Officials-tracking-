"""Decides, post by post, which source has the most recent name.

A name from another source replaces the CIA's only when it is demonstrably newer:
  - the person took office after the CIA last updated that country, or
  - an official list published after that date (World Bank) names someone else, or
  - it is a head of state or government: Wikipedia's protected leaders page, read today, wins. A CIA page can
    carry a recent date because of another post while its leader is out of date.
Otherwise the CIA name stays. If the others disagree without proof of being newer, the post is flagged.
"""
import re
from difflib import SequenceMatcher
from datetime import date, timedelta

import groups
from sources import EXTRA, plain, same_person, subject

LABEL = {"state": "Head of State", "pm": "Prime Minister", "gg": "Governor General", "foreign": "Minister of Foreign Affairs",
         "finance": "Minister of Finance", "defence": "Minister of Defense", "interior": "Minister of Interior", "bank": "Governor, Central Bank"}
US = {"foreign": "Secretary of State", "finance": "Secretary of the Treasury", "defence": "Secretary of Defense",
      "interior": "Secretary of Homeland Security", "bank": "Chairman, Federal Reserve"}
TOPIC = {
    "foreign": [r"foreign(?! (trade|invest|commerc|econom|exchange))|external (affairs|relations)", r"international relations|international affairs|international cooperation"],
    "finance": [r"(?<![-\w])finances?\b|treasury|treasurer|exchequer|\bhacienda\b", r"\beconom(y|ic affairs)\b"],
    "defence": [r"defen[sc]e|armed forces|military affairs|\barmies\b"],
    "interior": [r"\binterior\b|home affairs|home department|internal affairs|homeland security", r"public security|internal security"],
}
LEAD = r"^((acting|caretaker|interim|transitional|transition|co-?)[ -]*)*"
JUNIOR = re.compile(LEAD + r"(deputy minister|vice minister|minister of state(?! and| &| in charge|,)|state minister|chief secretary|parliamentary|minister.delegate|assistant|"
                    r"parliamentary|under.?secretary|junior|resident minister|second minister|minister in the ministry|"
                    r"ambassador|chief of staff|director|adviser|advisor|special )", re.I)


def leader(position):
    """The leader roles a CIA post covers. 'King & Prime Minister' covers two."""
    p = re.sub(LEAD, "", position.lower())
    out = set()
    if re.match(r"minister of state (&|and) president of the govern", p):  # Monaco
        return {"pm"}
    if re.match(r"(chair\w*|president),? (of the )?(transitional )?(presidential |presidency |sovereignty |leadership )+council", p):
        return {"state"}
    if re.match(r"governor[- ]general", p):
        return {"gg"}
    if re.match(r"(president|presidency|premier)[’']?s\b|prime minister[’']s", p):
        return out
    if re.match(r"(president( of the (republic|state|nation)\b.*| and (minister|speaker|head|commander|prime|supreme).*|, (presidency council|swiss confederation|state affairs"
                r" commission|people|republic|head|commander|supreme|transition).*| \(.*)?$|king\b(?!')|queen\b|sultan\b|em[ie]r\b|amir\b|grand duke|emperor|pope\b|"
                r"supreme (leader|pontiff)|overall taliban leader|head of state|chief of state|captain regent|presidency member|monarch|"
                r"prince of)", p):
        out.add("state")
    if re.match(r"(prime minister\b|premier\b(?!,? (of the )?(ministry))|chancellor($| and|,)|head of government|taoiseach|"
                r"chairman, council of ministers|president of the (government$|council of ministers))", p) or \
            re.search(r"(&|and) prime minister$", p) and "deputy" not in p:
        out.add("pm")
    return out


def pick(rows, role, claims=()):
    """The CIA row that holds this post, or None. A row whose person another source confirms comes first."""
    if role == "bank":
        c = [r for r in rows if r["category"] == "bank" and not re.search(r"deputy|vice|trade bank|development", r["position"], re.I)]
        return c[0] if c else None
    for pattern in TOPIC.get(role) or groups.TOPIC[role]:
        c = []
        for r in rows:
            if r["section"] and "national" not in r["section"].lower() or r["category"] in ("bank", "diplomat"):
                continue
            m = re.search(pattern, r["position"], re.I)
            if m and not JUNIOR.match(r["position"]) and re.search(r"\bmin(ister)?\b|secretary|chancellor|treasurer", r["position"], re.I) \
                    and not re.search(r"(minister of state|minister) in the|financial services|attached to", r["position"], re.I):
                after = len(re.split(r"\b(?:minister|secretary of state|secretary)\b(?: of| for)?", r["position"][:m.start()], flags=re.I)[-1])
                sure = not any(r["name"] and same_person(r["name"], x["name"]) for x in claims)
                c.append((sure, bool(re.match(LEAD + "secretary of state for", r["position"], re.I)), after, len(r["position"]), id(r), r))
        if c:
            return min(c)[-1]
    return None


def split(position):
    """'Prime Minister and Minister of Finance' -> ('Prime Minister', 'Minister of Finance')."""
    m = re.match(r"(.*?\b(?:prime minister|vice president|president|premier|vice chancellor)\b.*?)\s*(?:,|&|and)+\s*((?:minister|secretary)\b.*)$",
                 position, re.I)
    return (m.group(1).strip(" ,&"), m.group(2)) if m else (None, position)


def decide(cia_name, cia_date, claims):
    """-> (verdict, claim). verdict: same | newer | conflict | none"""
    dated = [c for c in claims if c["since"] and c["since"] > cia_date]
    lists = [c for c in claims if c["src"] == "World Bank" and c["as_of"] and c["as_of"] > cia_date]
    live = [c for c in claims if c["src"] == "Wikipedia" and c["role"] in ("state", "pm", "gg") and c["as_of"] and c["as_of"] > cia_date]
    new = max(dated, key=lambda c: c["since"], default=None)
    official = lists[0] if lists else None
    if official and new and not same_person(official["name"], new["name"]):
        # An official list can lag a little behind a very recent appointment, not a year behind.
        recent = (date.fromisoformat(official["as_of"]) - timedelta(days=60)).isoformat()
        if new["since"] < recent:
            new = None
    if official and not new and any(c["since"] and c["since"] <= cia_date and same_person(c["name"], official["name"]) for c in claims):
        # This person was already in office when the CIA page was written, and the CIA names someone else:
        # the list is lagging, so being printed later proves nothing.
        return ("same", official) if cia_name and same_person(cia_name, official["name"]) else ("conflict", official) if cia_name else ("none", None)
    best = new or official or (live[0] if live else None)
    if best:
        if cia_name and same_person(cia_name, best["name"]):
            return "same", best
        if best["since"] and best["since"] <= cia_date and cia_name:
            # Already in office when the CIA page was written: a similar surname is a spelling variant, not a successor.
            x, y = plain(cia_name).split()[-1], plain(best["name"]).split()[-1]
            if SequenceMatcher(None, x, y).ratio() >= 0.75:
                return "same", best
            if best["since"] < (date.fromisoformat(cia_date) - timedelta(days=180)).isoformat():
                best = {**best, "since": ""}  # the date of an earlier term
        return "newer", best
    if cia_name:
        for c in claims:
            if same_person(cia_name, c["name"]):
                return "same", c
        # Someone who took office before the CIA's date and is not on the CIA page has most likely left since.
        undated = [c for c in claims if not c["since"]]
        return ("conflict", undated[0]) if undated else ("none", None)
    return "none", None


def stamp(row, check, claim=None, cia_name=""):
    row["check"] = check
    row["source"] = claim["src"] if claim and check in ("newer", "added") else "CIA"
    row["since"] = (claim or {}).get("since") or ""
    row["as_of"] = (claim or {}).get("as_of") or ""
    row["other"] = claim["src"] if claim else ""
    row["other_url"] = claim["url"] if claim else ""
    row["other_name"] = claim["name"] if claim and check == "conflict" else ""
    row["cia_name"] = cia_name
    row["title"] = (claim or {}).get("title") or "" if check != "conflict" else ""
    return row


def install(row, claim):
    """Puts the newer person in the row."""
    was = row["name"]
    row.update(name=claim["name"], honorific="", status="acting" if claim["acting"] else "current")
    return stamp(row, "newer", claim, was)


def merge_country(slug, country, cia_date, rows, claims):
    rows = [stamp(dict(r), "") for r in rows]
    by = {}
    for c in claims:
        by.setdefault(c["role"], []).append(c)
    changed = None  # the new head of the executive, if there is one

    def new_row(role, claim, position, after):
        r = {"country": country, "slug": slug, "section": "", "position": position, "honorific": "", "name": claim["name"],
             "category": "head" if role in ("state", "pm", "gg") else "bank" if role == "bank" else "minister",
             "status": "acting" if claim["acting"] else "current"}
        rows.insert(after, stamp(r, "added", claim))
        return r

    for role in ("state", "pm", "gg"):
        have = [r for r in rows if role in leader(r["position"]) and (not r["section"] or "national" in r["section"].lower())]
        says = []
        for c in by.get(role, []):
            if not any(same_person(c["name"], s["name"]) for s in says):
                says.append(c)
        left, spare = [], list(says)
        for r in have:
            hit = next((c for c in spare if r["name"] and same_person(r["name"], c["name"])), None)
            if hit:
                spare.remove(hit)
                if not r["check"]:
                    stamp(r, "same", hit)
            else:
                left.append(r)
        if not have:
            for c in spare:
                if c["name"] == "Charles III" and slug != "united-kingdom":
                    continue
                new_row(role, c, c["post"] or LABEL[role], sum(bool(leader(r["position"])) for r in rows))
        elif len(left) == 1 and len(spare) == 1:
            r, c = left[0], spare[0]
            verdict, c = decide(r["name"], cia_date, [c])
            if verdict == "newer":
                others = leader(r["position"]) - {role}
                if others and r["check"] == "same":  # King & Prime Minister: the king stays, the prime minister is new
                    r["position"] = re.sub(r"\s*(,|&|and)\s*(prime minister|premier)\s*$", "", r["position"], flags=re.I)
                    new_row(role, c, LABEL[role], rows.index(r) + 1)
                else:
                    first, rest = split(r["position"])
                    if first:
                        r["position"] = first
                    install(r, c)
                if role == "pm" or not by.get("pm"):
                    changed = c
            elif verdict == "conflict":
                stamp(r, "conflict", c)

    for role in ("foreign", "finance", "defence", "interior", "bank"):
        if not by.get(role):
            continue
        r = pick(rows, role, by[role])
        if not r:
            continue
        lead = bool(leader(r["position"]))
        verdict, c = decide(r["name"], cia_date, by[role])
        if verdict == "same" and not r["check"]:
            stamp(r, "same", c)
        elif verdict == "newer" and not (lead and r["check"] in ("newer", "added")):
            first, rest = split(r["position"])
            if lead:  # 'Prime Minister and Minister of Finance': only the ministry changed hands
                if first:
                    r["position"] = first
                new_row(role, c, rest if first else LABEL[role], sum(bool(leader(x["position"])) for x in rows))
            else:
                r["position"] = rest
                install(r, c)
        elif verdict == "conflict" and not r["check"]:
            stamp(r, "conflict", c)

    # Other ministers: Wikidata, only with a start date after the CIA's, and only when the subject clearly matches one post.
    for role, cs in by.items():
        if not role.startswith("min:"):
            continue
        want, c = set(role[4:].split()), cs[0]
        if c["since"] <= cia_date or (changed and changed["since"] and c["since"] < changed["since"]):
            continue  # also skipped: ministers of a government that has itself been replaced since
        fit = []
        for r in rows:
            if r["category"] != "minister" or r["section"] or JUNIOR.match(r["position"]) or not re.search(r"minister|secretary", r["position"], re.I):
                continue
            s = subject(split(r["position"])[1])
            if s and s[0] in want and want <= set(s):
                fit.append(r)
        if len(fit) == 1 and fit[0]["check"] in ("", "same"):
            r = fit[0]
            if r["name"] and same_person(r["name"], c["name"]):
                if not r["check"]:
                    stamp(r, "same", c)
            elif not r["check"]:
                r["position"] = split(r["position"])[1]
                install(r, c)

    if changed:
        for r in rows:
            # Someone promoted to prime minister is no longer the deputy.
            if changed["role"] == "pm" and not r["check"] and same_person(r["name"] or "-", changed["name"]):
                cut = re.sub(r"\s*(,|&|and)?\s*(first )?deputy prime minister\s*(,|&|and)?\s*", "", r["position"], flags=re.I)
                if cut and cut != r["position"]:
                    r["position"] = cut
                    continue
            if r["category"] == "minister" and not r["check"] and r["name"]:
                r["check"] = "outdated"
    for r in rows:
        r["keys"] = [k for k in ("state", "pm") if k in leader(r["position"]) and (not r["section"] or "national" in r["section"].lower())]
    for role in groups.VIEWS:
        r = pick(rows, role, by.get(role, ())) if role not in ("state", "pm") else None
        if r:
            r["keys"].append(role)
    for r in rows:
        if leader(r["position"]):
            r["category"] = "head"
        elif r["category"] == "head":
            r["category"] = "minister"
    return rows, changed


def merge(countries, officials, claims, today):
    """-> (countries, officials) with every post decided."""
    by_rows, by_claims, out = {}, {}, []
    for o in officials:
        by_rows.setdefault(o["slug"], []).append(o)
    for c in claims:
        by_claims.setdefault(c["slug"], []).append(c)
    countries = {k: dict(v) for k, v in countries.items()}
    for slug, (name, ar, _) in EXTRA.items():
        got = {c["role"]: c for c in reversed(by_claims.get(slug, []))}
        if not got:
            continue
        countries[slug] = {"name": name, "ar": ar, "url": "", "updated": "", "extra": True}
        for role in ("state", "pm", "foreign", "finance", "defence", "interior", "bank"):
            if role in got:
                c = got[role]
                label = c["post"] if role in ("state", "pm") and c["post"] else (US if slug == "united-states" else LABEL)[role]
                by_rows.setdefault(slug, []).append(stamp({
                    "country": name, "slug": slug, "section": "", "position": label, "name": c["name"], "honorific": "",
                    "category": "head" if role in ("state", "pm") else "bank" if role == "bank" else "minister",
                    "status": "acting" if c["acting"] else "current", "keys": [role]}, "added", c))
    for slug in sorted(countries, key=lambda s: countries[s]["name"].lower()):
        meta = countries[slug]
        if meta.get("extra"):
            out += by_rows[slug]
            continue
        rows, changed = merge_country(slug, meta["name"], meta["updated"], by_rows.get(slug, []), by_claims.get(slug, []))
        meta["new_leader"] = {"name": changed["name"], "since": changed["since"] or ""} if changed else None
        out += rows
    return {k: countries[k] for k in sorted(countries, key=lambda s: countries[s]["name"].lower())}, out
