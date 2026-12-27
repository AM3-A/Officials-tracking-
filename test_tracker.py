import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import arabic  # noqa: E402
import cia  # noqa: E402
import update  # noqa: E402


def page(updated, items):
    """Same structure as a CIA page: h3 = section, h4 = post, p = name."""
    body = "".join(f"<h3>{i}</h3>" if isinstance(i, str) else f"<div><h4>{i[0]}</h4><p>{i[1]}</p></div>" for i in items)
    return (f"<main><div><h1>X</h1><p></p></div><div><h2>Leaders and Cabinet Members</h2>"
            f"<div><strong>Last Updated</strong>: {updated}</div><div>Intro text.</div>{body}</div>"
            f"<div><h2>Explore Foreign Governments</h2><p>Search over 195 governments</p></div></main>")


class Parsing(unittest.TestCase):
    def test_page(self):
        upd, r = cia.parse(page("4/5/2024", [
            ("Pres.", "Adama BARROW"), ("Min. of Agriculture", "Demba SABALLY<span>, Dr.</span>"),
            ("Min. of Finance &amp; Economic Affairs", "Seedy KEITA"), ("Ambassador to the US", ""),
            ("Governor, Central Bank", "(Vacant)"), ("Prime Min.", "Jean DUPONT (Acting)")]), "Gambia, The", "gambia-the")
        self.assertEqual(upd, "2024-04-05")
        self.assertEqual([(x["position"], x["name"], x["honorific"], x["status"], x["category"]) for x in r], [
            ("President", "Adama Barrow", "", "current", "head"),
            ("Minister of Agriculture", "Demba Sabally", "Dr.", "current", "minister"),
            ("Minister of Finance & Economic Affairs", "Seedy Keita", "", "current", "minister"),
            ("Ambassador to the US", "", "", "not listed", "diplomat"),
            ("Governor, Central Bank", "", "", "vacant", "bank"),
            ("Prime Minister", "Jean Dupont", "", "acting", "head")])

    def test_sections(self):
        _, r = cia.parse(page("12/5/2023", ["National Govt.", ("Presidency Member (Serb)", "Zeljka CVIJANOVIC"),
                                          "Federation Govt.", ("Pres.", "Lidija BRADERA")]), "B", "b")
        self.assertEqual([(x["section"], x["category"]) for x in r],
                         [("National Government", "head"), ("Federation Government", "minister")])

    def test_names(self):
        for raw, want in [("Muhammad al-MANFI", "Muhammad al-Manfi"), ("Jamal ABU-QARIN", "Jamal Abu-Qarin"),
                          ("Mary O'BRIEN", "Mary O'Brien"), ("CHARLES III", "Charles III"), ("Lamin B. DIBBA", "Lamin B. Dibba"),
                          ("John MCDONALD, Jr.", "John McDonald Jr."), ("Joao Manuel Goncalves LOURENCO", "Joao Manuel Goncalves Lourenco")]:
            self.assertEqual(cia.clean_name(raw)[0], want)

    def test_unknown_layout_is_an_error(self):
        with self.assertRaises(cia.PageError):
            cia.parse("<main><h1>New design</h1></main>", "X", "x")


def person(qid, en, ar, country="Q1005", dead=False, politician=True):
    c = lambda i: [{"mainsnak": {"datavalue": {"value": {"id": i}}}, "rank": "normal"}]
    e = {"id": qid, "labels": {"en": {"value": en}}, "aliases": {}, "claims": {"P31": c("Q5"), "P27": c(country)}}
    if ar:
        e["labels"]["ar"] = {"value": ar}
    if dead:
        e["claims"]["P570"] = c("x")
    if politician:
        e["claims"]["P106"] = c("Q82955")
    return e


class Arabic(unittest.TestCase):
    def test_choose(self):
        q = {"Q1005"}
        good = person("Q1", "Adama Barrow", "أداما بارو")
        self.assertEqual(arabic.choose("Adama Barrow", q, [good]), ("Q1", "أداما بارو"))
        self.assertIsNone(arabic.choose("Adama Barrow", q, [person("Q2", "Adama Barrow", "x", country="Q145")]))
        self.assertIsNone(arabic.choose("Adama Barrow", q, [person("Q2", "Adama Barrow", "x", dead=True)]))
        self.assertIsNone(arabic.choose("Adama Barrow", q, [person("Q2", "Adama Traore", "x")]))
        self.assertIsNone(arabic.choose("Adama Barrow", q, [good, person("Q3", "Adama Barrow", "y")]))
        self.assertEqual(arabic.choose("Adama Barrow", q, [good, person("Q3", "Adama Barrow", "y", politician=False)])[0], "Q1")

    def test_wikidata_flow_and_outage(self):
        cache = {}
        w = arabic.Wikidata("t", cache, 60)
        q = "http://www.wikidata.org/entity/"

        def ok(url, p):
            if "query" in p and "P35" in p["query"]:
                return {"results": {"bindings": [{"iso": {"value": "GM"}, "p": {"value": q + "Q1"},
                                                  "en": {"value": "Adama Barrow"}, "ar": {"value": "آداما بارو"}}]}}
            if "query" in p:
                return {"results": {"bindings": [{"iso": {"value": "GM"}, "c": {"value": q + "Q1005"}}]}}
            if p["action"] == "wbsearchentities":
                return {"search": [{"id": "Q7"}]}
            return {"entities": {"Q7": person("Q7", "Seedy Keita", "سيدي كيتا")}}
        w._get = ok
        w.load_countries()
        self.assertEqual(w.lookup("Seedy Keita", "GM")["ar"], "سيدي كيتا")
        cache = json.loads(json.dumps(cache))
        w = arabic.Wikidata("t", cache, 60)
        w._get = lambda *_: None  # Wikidata offline
        w.load_countries()
        self.assertEqual(w.head("Adama Barrow", "GM")[1], "آداما بارو")
        self.assertEqual(w.lookup("Seedy Keita", "GM")["ar"], "سيدي كيتا")
        self.assertIsNone(w.lookup("Someone New", "GM"))

    def test_head_spelling_variants(self):
        w = arabic.Wikidata("t", {}, 1)
        w.heads = {"LY": [("Q1", "Mohamed al-Menfi", "محمد المنفي"), ("Q2", "Abdul Hamid al-Dbeibah", "عبد الحميد الدبيبة")]}
        self.assertEqual(w.head("Muhammad al-Manfi", "LY")[1], "محمد المنفي")
        self.assertIsNone(w.head("Emmanuel Macron", "LY"))

    def test_spelling_is_arabic_only(self):
        for n in ["Seedy Keita", "Abd-al-Hamid Dubaybah", "Zeljka Cvijanovic", "Li Qiang", "O'Brien", "B. X."]:
            self.assertRegex(arabic.spell(n, "GM"), r"^[\u0621-\u064a ]+$")
        self.assertEqual(arabic.spell("Muhammad al-Manfi", "LY"), "محمد المنفي")
        self.assertEqual(arabic.spell("Abd-al-Hamid Dubaybah", "LY").split(" د")[0], "عبد الحميد")
        self.assertEqual(arabic.spell("Jamal Smith", "GB"), "جمال سميث")
        self.assertEqual(arabic.spell("Abdul Aziz", "PK"), "عبد العزيز")
        self.assertEqual(arabic.spell("Muhammad bin Salman Al Saud", "SA"), "محمد بن سلمان آل سعود")


class Fake:
    pages, blocked = {}, False

    def __init__(self, *_):
        pass

    def page(self, slug):
        if Fake.blocked:
            raise PermissionError("refused")
        if slug not in Fake.pages:
            raise cia.PageError(slug)
        return Fake.pages[slug]


class WholeRun(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.d, self.s = Path(self.t.name) / "data", Path(self.t.name) / "site"
        Fake.blocked = False
        slugs = [l.split(",")[-3] for l in (ROOT / "data/countries.csv").read_text(encoding="utf-8").splitlines()[1:]]
        Fake.pages = {s: page("6/1/2026", [("Pres.", "Ann LEE"), ("Min. of Finance", "Bob RAY")]) for s in slugs}

    def tearDown(self):
        self.t.cleanup()

    def run_it(self):
        with mock.patch.object(cia, "Client", Fake), mock.patch.object(
                sys, "argv", ["x", "--data", str(self.d), "--site", str(self.s), "--wikidata-minutes", "0", "--no-sources", "--full"]):
            update.main()
        return json.loads((self.d / "officials.json").read_text(encoding="utf-8"))

    def test_changes_failures_and_corrections(self):
        r = self.run_it()
        self.assertEqual((len(r["countries"]), len(r["officials"])), (199, 398))
        self.assertEqual(json.loads((self.s / "data/changes.json").read_text()), [])
        (self.d / "arabic_names.csv").write_text("country,name,name_ar\n\"Gambia, The\",Cy Doe,سي دو\n", encoding="utf-8")
        Fake.pages["gambia-the"] = page("12/20/2026", [("Pres.", "Ann LEE"), ("Min. of Finance", "Cy DOE")])
        del Fake.pages["france"]  # one page fails: yesterday's rows stay
        r = self.run_it()
        self.assertEqual((len(r["officials"]), r["failed"]), (398, ["France"]))
        ch = json.loads((self.s / "data/changes.json").read_text(encoding="utf-8"))
        self.assertEqual([(c["country"], c["change"], c["before"], c["after"]) for c in ch],
                         [("Gambia, The", "Replaced", "Bob Ray", "Cy Doe")])
        o = next(o for o in r["officials"] if o["name"] == "Cy Doe")
        self.assertEqual((o["name_ar"], o["ar_source"]), ("سي دو", "manual"))
        self.assertIn("google.com/search?q=Cy+Doe+Minister+of+Finance+The+Gambia", o["google"])

    def test_block_or_mass_failure_keeps_old_data(self):
        self.run_it()
        was = (self.d / "officials.json").read_bytes()
        Fake.blocked = True
        with self.assertRaises(PermissionError):
            self.run_it()
        Fake.blocked, Fake.pages = False, dict(list(Fake.pages.items())[:50])
        with self.assertRaises(SystemExit):
            self.run_it()
        self.assertEqual((self.d / "officials.json").read_bytes(), was)


if __name__ == "__main__":
    unittest.main()
