"""Tests for the dashboard ingredient/keyword search (KAN-21, AC-1).

Every test runs against a throwaway SQLite file in a temporary directory.

Run from the repository root:
    python -m unittest discover -s tests -v
"""

import html
import os
import re
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import models  # noqa: E402

# app.py calls init_db() on import, so the database must be redirected first.
with tempfile.TemporaryDirectory() as _import_dir:
    with mock.patch.object(models, "DB_PATH", os.path.join(_import_dir, "chefmate.db")):
        from app import app  # noqa: E402

EMPTY_STATE = "No recipes match your search."

RECIPES = [
    # (title, ingredients, instructions)
    ("Garlic Bread", "bread\r\nbutter", "Toast it."),
    ("Tomato Pasta", "pasta\r\ngarlic\r\ntomato", "Boil and mix."),
    ("Chicken Soup", "chicken\r\nwater", "Simmer with saffron."),
    ("Dark Brownie", "100% cocoa\r\nsugar", "Bake."),
    ("Milk Cocoa", "100 g cocoa\r\nmilk", "Stir."),
    ("Scones", "self_raising flour", "Bake."),
    ("Pancakes", "self-raising flour", "Fry."),
    ("Odd Seasoning", "salt\\pepper mix", "Shake."),
]
ALL_TITLES = [title for title, _, _ in RECIPES]


class SearchTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        patcher = mock.patch.object(
            models, "DB_PATH", os.path.join(tmp.name, "chefmate.db")
        )
        patcher.start()
        self.addCleanup(patcher.stop)

        models.init_db()
        self.client = app.test_client()

    def seed(self, recipes=RECIPES):
        conn = models.get_conn()
        with conn:
            conn.executemany(
                "INSERT INTO recipes (title, ingredients, instructions, prep_time_minutes)"
                " VALUES (?, ?, ?, 10)",
                recipes,
            )
        conn.close()

    def get_page(self, q=None):
        query = {} if q is None else {"q": q}
        response = self.client.get("/", query_string=query)
        self.assertEqual(response.status_code, 200)
        return response.get_data(as_text=True)

    @staticmethod
    def titles(page):
        cells = re.findall(r"<tr>\s*<td>\d+</td>\s*<td>(.*?)</td>", page, re.S)
        return [html.unescape(cell) for cell in cells]

    def assert_search(self, q, expected):
        self.assertEqual(sorted(self.titles(self.get_page(q))), sorted(expected), repr(q))

    # Unfiltered list

    def test_no_query_lists_every_recipe(self):
        self.seed()
        self.assert_search(None, ALL_TITLES)

    def test_empty_or_blank_query_lists_every_recipe(self):
        self.seed()
        self.assert_search("", ALL_TITLES)
        self.assert_search("   ", ALL_TITLES)

    # Matching

    def test_matches_title(self):
        self.seed()
        self.assert_search("Soup", ["Chicken Soup"])

    def test_matches_ingredients(self):
        self.seed()
        self.assert_search("butter", ["Garlic Bread"])

    def test_matches_title_or_ingredients(self):
        self.seed()
        self.assert_search("garlic", ["Garlic Bread", "Tomato Pasta"])

    def test_matches_partial_words(self):
        self.seed()
        self.assert_search("hick", ["Chicken Soup"])

    def test_matching_ignores_case(self):
        self.seed()
        self.assert_search("GaRLiC", ["Garlic Bread", "Tomato Pasta"])

    def test_instructions_are_not_searched(self):
        self.seed()
        self.assert_search("saffron", [])

    # Literal wildcard and escape characters

    def test_percent_is_literal(self):
        self.seed()
        self.assert_search("%", ["Dark Brownie"])
        self.assert_search("100%", ["Dark Brownie"])
        self.assert_search("gar%bread", [])

    def test_underscore_is_literal(self):
        self.seed()
        self.assert_search("_", ["Scones"])
        self.assert_search("self_raising", ["Scones"])
        self.assert_search("Garli_", [])

    def test_backslash_is_literal(self):
        self.seed()
        self.assert_search("\\", ["Odd Seasoning"])
        self.assert_search("salt\\pepper", ["Odd Seasoning"])
        self.assert_search("\\%", [])
        self.assert_search("\\_", [])

    def test_wildcards_are_literal_in_titles(self):
        self.seed([("50%_off\\ Stew", "beef", "Stew."), ("500 Stew", "beef", "Stew.")])
        self.assert_search("50%_off\\", ["50%_off\\ Stew"])

    # Safety

    def test_sql_in_query_is_treated_as_text(self):
        self.seed()
        self.assert_search("' OR 1=1 --", [])
        self.assert_search("'; DROP TABLE recipes; --", [])
        self.assert_search(None, ALL_TITLES)

    def test_query_is_html_escaped(self):
        self.seed()
        page = self.get_page('"><script>alert(1)</script>')
        self.assertNotIn("<script>", page)

    # Page elements

    def test_search_form_and_clear_link(self):
        page = self.get_page()
        self.assertRegex(page, r'<form[^>]*method="get"[^>]*action="/"')
        self.assertRegex(page, r'<input[^>]*name="q"')
        self.assertRegex(page, r'<a href="/">Clear</a>')

    def test_query_stays_in_search_box(self):
        self.seed()
        self.assertRegex(self.get_page("garlic"), r'name="q"[^>]*value="garlic"')

    def test_empty_state_when_nothing_matches(self):
        self.seed()
        page = self.get_page("nomatch")
        self.assertIn(EMPTY_STATE, page)
        self.assertEqual(self.titles(page), [])

    def test_no_empty_state_when_something_matches(self):
        self.seed()
        self.assertNotIn(EMPTY_STATE, self.get_page("garlic"))

    def test_no_empty_state_without_a_search(self):
        self.assertNotIn(EMPTY_STATE, self.get_page())
        self.assertNotIn(EMPTY_STATE, self.get_page("  "))

    # End to end

    def test_recipe_added_through_the_form_is_searchable(self):
        response = self.client.post(
            "/add",
            data={
                "title": "Lemon Rice",
                "ingredients": "rice\r\nlemon",
                "instructions": "Cook.",
                "prep_time_minutes": "25",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assert_search("lemon", ["Lemon Rice"])


if __name__ == "__main__":
    unittest.main()
