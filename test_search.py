"""Smoke tests for the search backend.

Run with:  python -m unittest test_search.py
"""

import unittest

from manual import SECTIONS
from search import (
    SearchHit,
    ctrl_f_search,
    has_any_results,
    rag_search,
)


class CtrlFSearchTests(unittest.TestCase):
    def test_returns_namedtuple_with_three_fields(self):
        hits = ctrl_f_search("descale")
        self.assertGreater(len(hits), 0)
        for hit in hits:
            self.assertIsInstance(hit, SearchHit)
            self.assertEqual(len(hit), 3)
            self.assertTrue(hit.link.startswith("manual://"))
            self.assertTrue(hit.context)
            self.assertTrue(hit.title)

    def test_case_insensitive(self):
        lower = ctrl_f_search("descale")
        upper = ctrl_f_search("DESCALE")
        self.assertEqual([h.link for h in lower], [h.link for h in upper])

    def test_empty_query_returns_empty(self):
        self.assertEqual(ctrl_f_search(""), [])
        self.assertEqual(ctrl_f_search("   "), [])

    def test_no_matches_returns_empty(self):
        self.assertEqual(ctrl_f_search("zzz-no-such-keyword"), [])

    def test_one_hit_per_section(self):
        hits = ctrl_f_search("the")
        self.assertEqual(len({h.link for h in hits}), len(hits))


class RagSearchTests(unittest.TestCase):
    def test_returns_answer_and_hits(self):
        response = rag_search("how do I steam milk for a latte?")
        self.assertTrue(response.answer)
        self.assertGreater(len(response.hits), 0)
        for hit in response.hits:
            self.assertIsInstance(hit, SearchHit)

    def test_top_hit_is_relevant(self):
        response = rag_search("descale the boiler")
        self.assertIn("descal", response.hits[0].title.lower())

    def test_no_relevant_match_returns_sorry(self):
        response = rag_search("bluetooth pairing settings")
        self.assertEqual(response.hits, [])
        self.assertIn("not available", response.answer.lower())

    def test_results_sorted_by_relevance(self):
        response = rag_search("milk steam wand")
        titles = [h.title for h in response.hits]
        self.assertIn("Steaming and Frothing Milk", titles)
        self.assertEqual(titles[0], "Steaming and Frothing Milk")


class HasAnyResultsTests(unittest.TestCase):
    def test_true_when_ctrl_f_only(self):
        ctrl = ctrl_f_search("descale")
        rag = rag_search("zzz-no-such-keyword")
        self.assertTrue(has_any_results(ctrl, rag))

    def test_false_when_both_empty(self):
        ctrl = ctrl_f_search("zzz-no-such-keyword")
        rag = rag_search("zzz-no-such-keyword")
        self.assertFalse(has_any_results(ctrl, rag))


class ManualSanityTests(unittest.TestCase):
    def test_links_unique(self):
        links = [s.link for s in SECTIONS]
        self.assertEqual(len(links), len(set(links)))


if __name__ == "__main__":
    unittest.main()
