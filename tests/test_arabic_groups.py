import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import cia  # noqa: E402
import groups  # noqa: E402
import merge  # noqa: E402
import posts  # noqa: E402
import sources  # noqa: E402


def claim(name, since="", role="state"):
    return {"slug": "x", "role": role, "name": name, "title": None, "since": since, "post": "", "acting": False, "src": "Wikipedia", "url": "u", "as_of": "2026-12-28"}


class Leaders(unittest.TestCase):
    def test_current_list_wins_even_if_cia_date_is_later(self):
        self.assertEqual(merge.decide("Susan DOUGAN", "2026-03-03", [claim("Stanley John", "2026-01-06", "gg")])[0], "newer")

    def test_spelling_variants_are_the_same_person(self):
        self.assertEqual(merge.decide("Alcyion Cynthia Kiro", "2026-08-17", [claim("Cindy Kiro", "2021-10-21", "gg")])[0], "same")
        self.assertEqual(merge.decide("Wachiralongkon", "2026-04-07", [claim("Vajiralongkorn", "2016-10-13")])[0], "same")

    def test_date_of_an_earlier_term_is_dropped(self):
        verdict, c = merge.decide("Luong Cuong", "2025-06-23", [claim("Tô Lâm", "2024-05-22")])
        self.assertEqual((verdict, c["since"]), ("newer", ""))

    def test_governorate_is_not_head_of_state(self):
        self.assertIsNone(sources.leader_role("President of the Governorate"))

    def test_mc_names(self):
        self.assertIn("McFadden", cia._case("Pat McFADDEN"))


class Arabic(unittest.TestCase):
    def test_titles(self):
        self.assertEqual(posts.arabic("Minister of Finance"), "وزير المالية")
        self.assertEqual(posts.arabic("Prime Minister", "saudi-arabia"), "رئيس مجلس الوزراء")
        self.assertEqual(posts.arabic("Minister of Religious Affairs", "egypt"), "وزير الأوقاف")

    def test_unknown_title_stays_empty(self):
        self.assertIsNone(posts.arabic("Minister of Zorbing Qwerty"))


class Groups(unittest.TestCase):
    def test_sizes(self):
        size = {k: len(v[2].split()) for k, v in groups.GROUPS.items()}
        self.assertEqual(size, {"gcc": 6, "arab": 22, "g20": 19, "oic": 57})

    def test_every_country_has_one_region(self):
        everyone = [s for v in groups.REGIONS.values() for s in v[2].split()]
        self.assertEqual(len(everyone), len(set(everyone)))
        for v in groups.GROUPS.values():
            self.assertLessEqual(set(v[2].split()), set(everyone))


if __name__ == "__main__":
    unittest.main()
