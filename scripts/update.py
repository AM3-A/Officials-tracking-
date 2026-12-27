"""Daily update: CIA pages -> Arabic names -> data files, web page data and Excel."""
import argparse
import csv
import json
import os
import shutil
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import quote_plus

import requests

sys.path.insert(0, str(Path(__file__).parent))
import arabic  # noqa: E402
import cia  # noqa: E402
import excel  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
STALE_DAYS = 180
CH = ["date", "country", "position", "change", "before", "after"]


def agent():
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    contact = f"https://github.com/{repo}" if repo else "https://github.com"
    return f"officials-tracker/1.0 ({contact}) python-requests/{requests.__version__}"


def load(path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(path)


def label(o):
    return {"vacant": "(vacant)", "not listed": "(not listed)"}.get(
        o["status"], o["name"] + (" (acting)" if o["status"] == "acting" else ""))


def diff(old, new, slugs, today):
    """Compares only countries that existed before and were read successfully now."""
    def group(rows):
        g = {}
        for o in rows:
            if o["slug"] in slugs:
                g.setdefault((o["slug"], o["country"], o["section"], o["position"]), []).append(label(o))
        return g
    a, b, out = group(old), group(new), []
    for k in list(dict.fromkeys([*b, *a])):
        x, y = a.get(k, []), b.get(k, [])
        gone, came = [n for n in x if n not in y], [n for n in y if n not in x]
        if not gone and not came:
            continue
        kind = "New post" if not x else "Post removed" if not y else \
            "Replaced" if gone and came else "Added" if came else "Left"
        out.append(dict(zip(CH, (today, k[1], k[3] + (f" ({k[2]})" if k[2] else ""), kind,
                                 "; ".join(gone), "; ".join(came)))))
    return out


def google(o):
    if not o["name"]:
        return ""
    country = " ".join(reversed(o["country"].split(", ")))  # "Gambia, The" -> "The Gambia"
    return "https://www.google.com/search?q=" + quote_plus(f"{o['name']} {o['position']} {country}")


def add_arabic(officials, iso, data, wd):
    over = arabic.load_overrides(data / "arabic_names.csv")
    order = {"head": 0, "minister": 1, "bank": 2, "diplomat": 3}
    seen = {}
    for o in sorted(officials, key=lambda o: order[o["category"]]):
        o["google"] = google(o)
        if not o["name"]:
            o["name_ar"], o["ar_source"] = "", ""
            continue
        code, key = iso[o["slug"]], (o["slug"], o["name"])
        if key not in seen:
            fixed = arabic.override(over, o["country"], o["name"])
            head = wd.head(o["name"], code) if wd and o["category"] == "head" else None
            if fixed:
                seen[key] = (fixed, "manual")
            elif head:
                seen[key] = (head[1], "wikidata")
            else:
                hit = wd.lookup(o["name"], code) if wd else None
                seen[key] = (hit["ar"], "wikidata") if hit and hit.get("ar") else \
                    (arabic.spell(o["name"], code), "auto")
        o["name_ar"], o["ar_source"] = seen[key]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, default=ROOT / "data")
    ap.add_argument("--site", type=Path, default=ROOT / "site")
    ap.add_argument("--only", help="comma-separated slugs, for a quick trial (writes nothing)")
    ap.add_argument("--rebuild", action="store_true", help="rebuild from saved data without reading the CIA site")
    ap.add_argument("--wikidata-minutes", type=float, default=75)
    a = ap.parse_args()
    today = date.today().isoformat()

    with (ROOT / "data" / "countries.csv").open(encoding="utf-8", newline="") as f:
        listing = list(csv.DictReader(f))
    iso = {c["slug"]: c["iso"] for c in listing}
    prev = load(a.data / "officials.json", {"countries": {}, "officials": []})
    before = {}
    for o in prev["officials"]:
        before.setdefault(o["slug"], []).append(o)

    if a.only:
        client = cia.Client(agent())
        for slug in a.only.split(","):
            name = next(c["country"] for c in listing if c["slug"] == slug)
            updated, rows = cia.parse(client.page(slug), name, slug)
            print(f"\n{name} (updated {updated})")
            for r in rows:
                print(f"  {r['position']}: {label(r)}  {arabic.spell(r['name'], iso[slug])}")
        return

    countries, officials, read, failed = {}, [], set(), []
    client = None if a.rebuild else cia.Client(agent())
    for c in listing:
        slug, old = c["slug"], prev["countries"].get(c["slug"])
        meta = {"name": c["country"], "ar": c["arabic"], "url": f"{cia.BASE}{slug}/"}
        if not a.rebuild:
            try:
                meta["updated"], rows = cia.parse(client.page(slug), c["country"], slug)
                # A page that suddenly loses most of its posts is more likely broken than real.
                if len(rows) < 0.4 * len(before.get(slug, [])):
                    raise cia.PageError(f"{c['country']}: only {len(rows)} posts, had {len(before[slug])}")
                countries[slug] = meta
                officials += rows
                read.add(slug)
                continue
            except PermissionError:
                raise
            except Exception as e:  # keep yesterday's data for this country
                failed.append(c["country"])
                print("WARNING", e, flush=True)
        if old:
            countries[slug] = {**meta, "updated": old["updated"], "read_failed": not a.rebuild}
            officials += before.get(slug, [])
    if not a.rebuild and len(read) < 0.8 * len(listing):
        sys.exit(f"STOPPED: only {len(read)} of {len(listing)} countries could be read. Saved data was not changed.")
    print(f"Read {len(read)} countries, {len(officials)} posts, {len(failed)} failed", flush=True)

    cache = load(a.data / "wikidata_cache.json", {})
    wd = None
    if a.wikidata_minutes > 0:
        wd = arabic.Wikidata(agent(), cache, a.wikidata_minutes * 60)
        wd.load_countries()
    add_arabic(officials, iso, a.data, wd)

    path, changes = a.data / "changes.csv", []
    if path.exists():
        with path.open(encoding="utf-8-sig", newline="") as f:
            changes = list(csv.DictReader(f))
    new = diff(prev["officials"], officials, read & set(before), today)
    changes = new + changes
    a.data.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, CH)
        w.writeheader()
        w.writerows(changes)

    now = prev.get("checked", "") if a.rebuild else datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    result = {"checked": now, "stale_days": STALE_DAYS, "failed": failed, "countries": countries, "officials": officials}
    save(a.data / "officials.json", result)
    save(a.data / "wikidata_cache.json", cache)
    out = a.site / "data"
    out.mkdir(parents=True, exist_ok=True)
    shutil.copy(a.data / "officials.json", out / "officials.json")
    (out / "changes.json").write_text(json.dumps(changes[:1000], ensure_ascii=False), encoding="utf-8")
    excel.write(out / "officials.xlsx", officials, countries, changes, now, STALE_DAYS)
    n = {}
    for o in officials:
        n[o["ar_source"] or "no name"] = n.get(o["ar_source"] or "no name", 0) + 1
    print(f"{len(new)} changes. Arabic names: {n}")


if __name__ == "__main__":
    main()
