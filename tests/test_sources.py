import csv
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import cia  # noqa: E402
import merge  # noqa: E402
import sources  # noqa: E402

with (ROOT / "data" / "countries.csv").open(encoding="utf-8", newline="") as f:
    PLACES = sources.Places(list(csv.DictReader(f)))
A = lambda t, href=None: f'<a href="/wiki/{(href or t).replace(" ", "_")}" title="{t}">{t}</a>'
FLAG = '<span class="flagicon"><a href="/wiki/File:Flag.svg"><img src="x"/></a></span> '


def heads(rows):
    """rows: (state, [state cells], [government cells]) laid out with row spans, as on the real page."""
    out = '<table class="wikitable"><tr><th>Colour key</th></tr></table><table class="wikitable"><tr><th>State</th><th>Head of state</th><th>Head of government</th></tr>'
    for state, hs, hg in rows:
        n = max(len(hs), len(hg), 1)
        for i in range(n):
            out += "<tr>" + (f'<th rowspan="{n}">{FLAG}{A(state)}</th>' if i == 0 else "")
            if not hg:
                out += f'<td colspan="2">{hs[i]}</td>' if i < len(hs) else ""
            else:
                out += f'<td>{hs[i]}</td>' if i < len(hs) else ""
                out += (f'<td rowspan="{n - len(hg) + 1}">{hg[i]}</td>' if i == len(hg) - 1 else f"<td>{hg[i]}</td>") if i < len(hg) else ""
            out += "</tr>"
    return out + "</table>"


def ministers(rows, what="finance"):
    out = f'<table class="wikitable sortable"><tr><th>State</th><th>List</th><th>Current {what} minister</th><th colspan="2">Political affiliation</th><th>Assumed office</th></tr>'
    for state, who, since in rows:
        out += f'<tr><td>{FLAG}{A(state)}</td><td>{A("List", "Ministry of X")}</td><td>{who}</td><td style="background:red"></td><td>{A("Party")}</td><td>{since}</td></tr>'
    return out + "</table>"


def claim(role, name, since=None, src="Wikipedia", as_of="2026-12-27", **k):
    return {"slug": "x", "role": role, "name": name, "title": None, "since": since, "as_of": as_of, "src": src, "url": "u",
            "acting": False, "post": "", **k}


def rows(*items):
    return [{"country": "X", "slug": "x", "section": "", "position": p, "category": cia.category(p, ""), "name": n,
             "honorific": "", "status": "current"} for p, n in items]


def result(updated, posts, claims):
    out, changed = merge.merge_country("x", "X", updated, rows(*posts), claims)
    return [(r["position"], r["name"], r["check"]) for r in out], changed


class Reading(unittest.TestCase):
    def test_places(self):
        for t, s in [("The Gambia", "gambia-the"), ("Bahamas, The", "bahamas-the"), ("Egypt, Arab Republic of", "egypt"),
                     ("Antigua and Barbuda +", "antigua-and-barbuda"), ("Congo, Democratic Republic of the", "congo-democratic-republic-of-the"),
                     ("Türkiye", "turkey"), ("São Tomé and Príncipe", "sao-tome-and-principe"), ("Ivory Coast", "cote-divoire"),
                     ("Myanmar", "burma"), ("Guinea", "guinea"), ("Dominica", "dominica"), ("Korea, Republic of", "korea-south"),
                     ("United States", "united-states"), ("Palestine", "palestine"), ("Georgia[a]", "georgia"), ("Atlantis", None)]:
            self.assertEqual(PLACES.find(t), s, t)

    def test_heads(self):
        c = sources.parse_heads(heads([
            ("Saudi Arabia", [f'{A("King")} – {A("Salman", "Salman of Saudi Arabia")}'], [f'{A("Prime Minister")} – {A("Mohammed bin Salman")}']),
            ("Antigua and Barbuda", [f'{A("King")} – {A("Charles III")}<sup><a href="#n">[b]</a></sup>', f'<small>{A("Governor-General")} – {A("Rodney Williams")}</small>'],
             [f'{A("Prime Minister")} – {A("Gaston Browne")}']),
            ("Angola", [f'{A("President")} – {A("João Lourenço")}'], []),
            ("Belgium", [f'{A("King")} – {A("Philippe", "Philippe of Belgium")}'], [f'<small>Caretaker {A("Prime Minister")} – {A("Bart De Wever")}</small>']),
            ("Peru", [f'{A("President")} – {A("Keiko Fujimori")}', f'<i>{A("President-elect")} – {A("Someone Else")}</i>'], [f'{A("Prime Minister")} – {A("Luis Galarreta")}']),
        ]), PLACES)
        self.assertEqual([(x["slug"], x["role"], x["name"], x["title"], x["acting"], x["post"]) for x in c], [
            ("saudi-arabia", "state", "Salman", "Salman of Saudi Arabia", False, "King"),
            ("saudi-arabia", "pm", "Mohammed bin Salman", "Mohammed bin Salman", False, "Prime Minister"),
            ("antigua-and-barbuda", "state", "Charles III", "Charles III", False, "King"),
            ("antigua-and-barbuda", "pm", "Gaston Browne", "Gaston Browne", False, "Prime Minister"),
            ("antigua-and-barbuda", "gg", "Rodney Williams", "Rodney Williams", False, "Governor-General"),
            ("angola", "state", "João Lourenço", "João Lourenço", False, "President"),
            ("belgium", "state", "Philippe", "Philippe of Belgium", False, "King"),
            ("belgium", "pm", "Bart De Wever", "Bart De Wever", True, "Prime Minister"),
            ("peru", "state", "Keiko Fujimori", "Keiko Fujimori", False, "President"),
            ("peru", "pm", "Luis Galarreta", "Luis Galarreta", False, "Prime Minister")])

    def test_dates(self):
        t = ('<table><tr><th>Assumed office</th><th>Leader</th><th>State</th><th>Office</th></tr>'
             f'<tr><td rowspan="2">27 March 2026</td><td>{A("Balen Shah")}</td><td>{FLAG}{A("Nepal")}</td><td>Prime Minister</td></tr>'
             f'<tr><td>{A("Xi")}</td><td>{A("Fiji")}</td><td>President</td></tr>'
             f'<tr><td>23 January 2015</td><td>{A("Salman", "Salman of Saudi Arabia")}</td><td>{A("Saudi Arabia")}</td><td>King; Prime Minister (to 27 September 2022)</td></tr></table>')
        d = sources.parse_dates(t, PLACES)
        c = [claim("pm", "Balen Shah", slug="nepal", title="Balen Shah"), claim("state", "Salman", slug="saudi-arabia", title="Salman of Saudi Arabia")]
        sources.add_dates(c, d)
        self.assertEqual([x["since"] for x in c], ["2026-03-27", "2015-01-23"])

    def test_dates_with_the_year_in_the_heading(self):
        head = '<tr><th>Assumed office</th><th>Leader</th><th>State</th><th>Office</th></tr>'
        t = (f'<h3>2010–2014</h3><table>{head}<tr><td>14 March 2003</td><td>{A("Erdogan")}</td><td>{A("Turkey")}</td><td><ul><li>Prime Minister: 14 March 2003 – 28 August 2014</li>'
             f'<li>President: 28 August 2014 – present</li></ul></td></tr></table>'
             f'<h3>2022</h3><table>{head}<tr><td>27 September</td><td>{A("Mohammed bin Salman")}</td><td>{A("Saudi Arabia")}</td><td>Prime Minister<sup>[a]</sup></td></tr></table>')
        c = [claim("state", "Erdogan", slug="turkey", title="Erdogan"), claim("pm", "Mohammed bin Salman", slug="saudi-arabia", title="Mohammed bin Salman")]
        sources.add_dates(c, sources.parse_dates(t, PLACES))
        self.assertEqual([x["since"] for x in c], ["2014-08-28", "2022-09-27"])

    def test_ministers(self):
        c = sources.parse_ministers(ministers([
            ("Afghanistan", f'{A("Nasir Akhund")} (acting)', "30 May 2023"), ("Andorra", '<a href="/w/index.php?title=Cesar_Marquina&redlink=1" class="new">Cesar Marquina</a>', "January 2023"),
            ("Brunei", f'{A("Hassanal Bolkiah")} (monarch)', "26 February 1997"), ("Brunei", f'{A("Amin Liew Abdullah")} (second minister)', "30 January 2018"),
            ("Burundi", 'Alain Ndikumana<sup><a href="#1">[1]</a></sup>', "5 August 2025<sup>[2]</sup>"), ("Chad", "Vacant", "")]), "finance", PLACES)
        self.assertEqual([(x["slug"], x["name"], x["title"], x["since"], x["acting"]) for x in c], [
            ("afghanistan", "Nasir Akhund", "Nasir Akhund", "2023-05-30", True), ("andorra", "Cesar Marquina", None, "2023-01-01", False),
            ("brunei", "Hassanal Bolkiah", "Hassanal Bolkiah", "1997-02-26", False), ("burundi", "Alain Ndikumana", None, "2025-08-05", False)])

    def test_world_bank(self):
        W, y = [], [0]

        def line(x, t, bold=False, dy=0):
            for i, w in enumerate(t.split()):
                W.append((x + i * 0.02, y[0] + dy, w, bold))
        y[0] = 60; line(.24, "GOVERNORS AND ALTERNATES", True)
        y[0] = 90; line(.03, "Member", True); line(.24, "Governor", True); line(.60, "Alternate", True)

        def member(name, gov, alt):
            y[0] += 40; line(.037, name, dy=3)
            for i in range(max(len(gov), len(alt))):
                for x, col in ((.24, gov), (.60, alt)):
                    if i < len(col):
                        line(x, col[i], i == 0)
                y[0] += 14
        member("Algeria", ["H.E. Mohammed Lamine Lebbou", "Minister of Finance", "Ministère des Finances", "Algiers"], ["Ms. Nawal Lammari", "Director, Multilateral Relations"])
        member("Angola", ["H.E. Victor Hugo Guilherme", "Minister of Planning", "Ministry of Planning"], ["H.E. Vera Daves de Sousa", "Minister of Finance", "Ministry of Finance"])
        member("Antigua and Barbuda +", ["Hon. Gaston Browne, MP", "Prime Minister and Minister of Finance and", "Corporate Governance", "Ministry of Finance"], ["Ms. Rasona Davis-Crump", "Financial Secretary", "Ministry of Finance"])
        member("Bulgaria", ["H.E. Galab Donev", "Deputy Prime Minister and Minister of", "Finance"], ["Mr. Radoslav Milenkov", "Deputy Governor", "Bulgarian National Bank"])
        member("Chad", ["H.E. Tahir Hamid Nguilin", "State Minister, Minister of Finance, Budget,", "Economy"], ["Ms. Fatima Haram Acyl", "Minister Delegate to the Minister of Finance,"])
        member("Malaysia", ["H.E. Amir Hamzah Azizan", "Minister of Finance II"], ["Mr. A B", "Secretary General"])
        member("Nicaragua", ["Hon. Nicolas Espinoza", "Viceminister of Finance and Public Credit"], ["Mr. C D", "Director"])
        y[0] += 40; line(.037, "Mozambique", dy=3); line(.24, "H.E. Carla Alexandra Oliveira", True); y[0] += 14
        line(.24, "Fernandes Loveira", True); y[0] += 14; line(.24, "Minister of Finance"); y[0] += 14
        member("Saudi Arabia", ["H.E. Mohammed A. Al-Jadaan", "Minister of Finance"], ["Mr. Ayman Mohammed Alsayari", "Governor", "Saudi Central Bank"])
        y[0] += 40; line(.03, "* Not a member of IFC."); line(.75, "Corporate Secretariat"); y[0] += 14; line(.75, "December 22, 2026")
        c = sources.parse_bank([W], PLACES)
        self.assertEqual({(x["slug"], x["role"], x["name"], x["as_of"]) for x in c}, {
            ("algeria", "finance", "Mohammed Lamine Lebbou", "2026-12-22"), ("angola", "finance", "Vera Daves de Sousa", "2026-12-22"),
            ("antigua-and-barbuda", "finance", "Gaston Browne", "2026-12-22"), ("bulgaria", "finance", "Galab Donev", "2026-12-22"), ("chad", "finance", "Tahir Hamid Nguilin", "2026-12-22"),
            ("mozambique", "finance", "Carla Alexandra Oliveira Fernandes Loveira", "2026-12-22"),
            ("saudi-arabia", "finance", "Mohammed A. Al-Jadaan", "2026-12-22"), ("saudi-arabia", "bank", "Ayman Mohammed Alsayari", "2026-12-22")})

    def test_same_person(self):
        for a, b in [("Abdelfattah Elsisi", "Abdel Fattah el-Sisi"), ("Abd-al-Hamid Dubaybah", "Abdul Hamid Dbeibeh"), ("Muhammad al-Jadan", "Mohammed Al-Jadaan"),
                     ("Abdulaziz bin Saud Al Saud", "Abd Al-Aziz bin Saud bin Nayif bin Abd al-Aziz Al Saud"), ("Abdullah Al-Swaha", "Abdallah al-Swaha"),
                     ("Ishiba Shigeru", "Shigeru Ishiba"), ("Rashid Bughfa", "Rashed Abughufa"), ("Alyaksandr Turchyn", "Alexander Turchin"), ("Ferdinand Marcos Jr.", "Bongbong Marcos"),
                     ("La’Aulialemalietoa Leuatea Polataivao Schmidt", "Laʻauli Leuatea Schmidt"), ("Yitzhak Goldknopf", "Isaac Goldknopf"), ("Joao Manuel Goncalves Lourenco", "João Lourenço")]:
            self.assertTrue(sources.same_person(a, b), (a, b))
        for a, b in [("Salman bin Abd al-Aziz Al Saud", "Mohammed bin Salman"), ("Seedy Keita", "Mambury Njie"), ("Ali Hoseini-Khamenei", "Mojtaba Khamenei"),
                     ("Ahmad Nawaf al-Sabah", "Ahmad Abdullah Al-Sabah"), ("Kim Jong Un", "Kim Jong Il")]:
            self.assertFalse(sources.same_person(a, b), (a, b))


class Deciding(unittest.TestCase):
    def test_saudi_prime_minister(self):
        out, _ = result("2022-09-15", [("King & Prime Minister", "Salman bin Abd al-Aziz Al Saud"), ("Crown Prince & Deputy Prime Minister", "Muhammad Bin Salman bin Abd al-Aziz Al Saud"),
                                       ("Minister of Defense", "Muhammad Bin Salman bin Abd al-Aziz Al Saud"), ("Minister of Finance", "Muhammad al-Jadan")],
                        [claim("state", "Salman", "2015-01-23", post="King"), claim("pm", "Mohammed bin Salman", "2022-09-27", post="Prime Minister"),
                         claim("defence", "Khalid bin Salman", "2022-09-27"), claim("finance", "Mohammed Al-Jadaan", "2016-10-31")])
        self.assertEqual(out, [("King", "Salman bin Abd al-Aziz Al Saud", "same"), ("Prime Minister", "Mohammed bin Salman", "added"),
                               ("Crown Prince", "Muhammad Bin Salman bin Abd al-Aziz Al Saud", ""),
                               ("Minister of Defense", "Khalid bin Salman", "newer"), ("Minister of Finance", "Muhammad al-Jadan", "same")])

    def test_older_wikipedia_entry_does_not_win(self):
        # Wikipedia still had a minister from 2018; the CIA (2024) and the World Bank (2026) agree on Keita.
        for extra in ([], [claim("finance", "Seedy K.M. Keita", None, "World Bank", "2026-12-22")]):
            out, _ = result("2024-04-05", [("Minister of Finance & Economic Affairs", "Seedy Keita")], [claim("finance", "Mambury Njie", "2018-07-09")] + extra)
            self.assertEqual(out[0][1:], ("Seedy Keita", "same" if extra else ""))

    def test_official_list_beats_old_date_but_not_a_recent_appointment(self):
        bank = claim("finance", "Mohammed Lamine Lebbou", None, "World Bank", "2026-12-22")
        out, _ = result("2026-04-20", [("Minister of Finance", "Abdelkrim Bouzerd")], [claim("finance", "Abdelkrim Bouzred", "2025-02-02"), bank])
        self.assertEqual(out[0][1:], ("Mohammed Lamine Lebbou", "newer"))
        out, _ = result("2026-04-20", [("Minister of Finance", "Abdelkrim Bouzerd")], [claim("finance", "Brand New", "2026-12-15"), bank])
        self.assertEqual(out[0][1:], ("Brand New", "newer"))
        out, _ = result("2024-04-20", [("Minister of Finance", "Old Name")], [claim("finance", "Temenuzhka Petkova", "2025-01-16"), claim("finance", "Galab Donev", None, "World Bank", "2026-12-22")])
        self.assertEqual(out[0][1:], ("Galab Donev", "newer"))

    def test_right_row_is_chosen(self):
        out, _ = result("2026-07-23", [("Chancellor of the Exchequer", "John Healey"), ("Chief Secretary to the Treasury", "Emma Reynolds")], [claim("finance", "John Healy", None, "World Bank", "2026-12-22")])
        self.assertEqual([x[1:] for x in out], [("John Healey", "same"), ("Emma Reynolds", "")])
        out, _ = result("2026-08-17", [("Minister for Finance", "Katy Gallagher"), ("Treasurer", "Jim Chalmers")], [claim("finance", "Jim Chalmers", None, "World Bank", "2026-12-22")])
        self.assertEqual([x[1:] for x in out], [("Katy Gallagher", ""), ("Jim Chalmers", "same")])
        out, _ = result("2025-12-15", [("Minister of Social Affairs & Micro-Finance", "Veronique Tognifode"), ("Minister of State in Charge of Economy & Finance", "Romuald Wadagni")],
                        [claim("finance", "Aristide Medenou", None, "World Bank", "2026-12-22")])
        self.assertEqual([x[1:] for x in out], [("Veronique Tognifode", ""), ("Aristide Medenou", "newer")])
        out, _ = result("2026-10-08", [("Minister of Economy & Energy", "Istvan Kapitany"), ("Min of Finance", "Andras Karman")], [claim("finance", "András Kármán", None, "World Bank", "2026-12-22")])
        self.assertEqual([x[1:] for x in out], [("Istvan Kapitany", ""), ("Andras Karman", "same")])

    def test_lagging_official_list_is_only_flagged(self):
        # Cornwall was minister in 2023; the CIA page of November 2026 already has his successor.
        out, _ = result("2026-11-23", [("Minister for Finance", "David E. Andrew")], [claim("finance", "Dennis Cornwall", "2023-04-28"), claim("finance", "Dennis Cornwall", None, "World Bank", "2026-12-22")])
        self.assertEqual(out[0][1:], ("David E. Andrew", "conflict"))

    def test_minister_of_a_replaced_government_is_not_used(self):
        out, _ = result("2022-09-21", [("Prime Minister", "Ulisses Correia E Silva"), ("Minister of Health", "Old Health")],
                        [claim("pm", "Francisco Carvalho", "2026-06-19"), claim("min:health", "Middle One", "2022-10-25", "Wikidata")])
        self.assertEqual(out[1][1:], ("Old Health", "outdated"))

    def test_new_government_marks_the_rest(self):
        out, changed = result("2025-05-23", [("Prime Minister", "Ishiba Shigeru"), ("Minister of Finance", "Kato Katsunobu"), ("Minister of Health, Labor, & Welfare", "Fukuoka Takamaro")],
                              [claim("pm", "Sanae Takaichi", "2025-10-21"), claim("state", "Naruhito", "2019-05-01", post="Emperor"), claim("finance", "Satsuki Katayama", "2025-10-21")])
        self.assertEqual(out, [("Prime Minister", "Sanae Takaichi", "newer"), ("Emperor", "Naruhito", "added"), ("Minister of Finance", "Satsuki Katayama", "newer"),
                               ("Minister of Health, Labor, & Welfare", "Fukuoka Takamaro", "outdated")])
        self.assertEqual(changed["name"], "Sanae Takaichi")

    def test_shared_posts(self):
        out, _ = result("2024-01-01", [("Prime Minister and Minister of Finance", "Ann Lee"), ("Deputy Prime Minister and Minister of Foreign Affairs", "Bob Ray"), ("Deputy Minister of Defense", "Cy Doe")],
                        [claim("pm", "Ann Lee", "2023-01-01"), claim("finance", "Dee Fox", "2025-01-01"), claim("foreign", "Eve Gill", "2025-02-01"), claim("defence", "Hal Ives", "2025-02-01")])
        self.assertEqual(out, [("Prime Minister", "Ann Lee", "same"), ("Minister of Finance", "Dee Fox", "added"), ("Minister of Foreign Affairs", "Eve Gill", "newer"),
                               ("Deputy Minister of Defense", "Cy Doe", "")])

    def test_wikidata_minister_needs_a_clear_match(self):
        posts = [("Minister of Health & Population", "Old Health"), ("Minister of Education", "Old Edu"), ("Minister of State for Health", "Junior One")]
        out, _ = result("2024-01-01", posts, [claim("min:health", "New Health", "2025-03-01", "Wikidata"), claim("min:higher education", "Wrong", "2025-03-01", "Wikidata"),
                                              claim("min:population", "Wrong Two", "2025-03-01", "Wikidata")])
        self.assertEqual([x[1] for x in out], ["New Health", "Old Edu", "Junior One"])
        out, _ = result("2026-01-01", posts, [claim("min:health", "New Health", "2025-03-01", "Wikidata")])
        self.assertEqual(out[0][1], "Old Health")

    def test_leader_posts(self):
        for p, want in [("President", {"state"}), ("Acting President", {"state"}), ("Co-President", {"state"}), ("Supreme Pontiff, Roman Catholic Church", {"state"}), ("Caretaker Prime Minister", {"pm"}),
                        ("Prime Minister, First Lord of the Treasury", {"pm"}), ("Premier, State Council", {"pm"}), ("Chancellor", {"pm"}), ("King & Prime Minister", {"state", "pm"}), ("Governor General", {"gg"}),
                        ("Acting President and Speaker of the National Assembly of Kosovo", {"state"}), ("President, Presidency Council", {"state"}), ("President of the Government", {"pm"}),
                        ("President, Treasury Board", set()), ("President of the Constitutional Court", set()), ("President, King's Privy Council for Canada", set()), ("Prime Minister's Chief of Staff", set()),
                        ("President's Representative for Climate Issues", set()), ("Vice President", set()), ("Deputy Prime Minister", set()), ("Chancellor of the Exchequer", set()), ("President of Zanzibar", set()),
                        ("Crown Prince & Deputy Prime Minister", set()), ("President, Institute of Territorial Planning", set()), ("Head of the Office of the Prime Minister and Minister of Cabinet Affairs", set())]:
            self.assertEqual(merge.leader(p), want, p)

    def test_edits_must_last_a_day(self):
        store = {}
        old, bad = claim("finance", "Ann Lee", "2024-01-01"), claim("finance", "Mickey Mouse", "2026-12-28")
        run = lambda c, d: [x["name"] for x in sources.settle([dict(c)], store, d)]
        self.assertEqual(run(old, "2026-12-27"), ["Ann Lee"])
        self.assertEqual(run(bad, "2026-12-28"), ["Ann Lee"])
        self.assertEqual(run(bad, "2026-12-28"), ["Ann Lee"])
        self.assertEqual(run(old, "2026-12-29"), ["Ann Lee"])
        self.assertEqual(run(bad, "2026-12-30"), ["Ann Lee"])
        self.assertEqual(run(bad, "2026-12-31"), ["Mickey Mouse"])

    def test_a_broken_source_keeps_its_last_copy(self):
        class Web:
            def __init__(self, ok): self.ok = ok
            def wiki(self, page): raise RuntimeError("down")
            def bank(self): raise RuntimeError("down")
        store = {"lists": {"finance": {"read": "2026-12-26", "claims": [claim("finance", "Ann Lee", "2024-01-01")]}}}
        got, notes = sources.collect(Web(False), PLACES, store, "2026-12-27")
        self.assertEqual([c["name"] for c in got], ["Ann Lee"])
        self.assertFalse(any(n["ok"] for n in notes.values()))
        got, _ = sources.collect(Web(False), PLACES, store, "2027-03-01")
        self.assertEqual(got, [])


if __name__ == "__main__":
    unittest.main()
