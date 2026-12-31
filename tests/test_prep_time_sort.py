import importlib
import os
import tempfile
import unittest
from unittest.mock import patch


class PrepTimeSortTestCase(unittest.TestCase):
    def setUp(self):
        # Isolate DB per test run by patching models.DB_PATH BEFORE importing app
        self._tmpdir = tempfile.TemporaryDirectory()
        self._db_path = os.path.join(self._tmpdir.name, "chefmate_test.db")

        self._patcher = patch("models.DB_PATH", self._db_path)
        self._patcher.start()

        # app.py calls init_db() on import, so import/reload within patch context
        import app as chefmate_app  # noqa: WPS433

        self.chefmate_app = importlib.reload(chefmate_app)

        self.app = self.chefmate_app.app
        self.app.config.update({"TESTING": True})
        self.client = self.app.test_client()

        self._seed_recipes()

    def tearDown(self):
        self._patcher.stop()
        self._tmpdir.cleanup()

    def _seed_recipes(self):
        conn = self.chefmate_app.get_conn()
        with conn:
            conn.execute(
                "INSERT INTO recipes (title, ingredients, instructions, prep_time_minutes) VALUES (?, ?, ?, ?)",
                ("t5", "i", "ins", "5"),
            )
            conn.execute(
                "INSERT INTO recipes (title, ingredients, instructions, prep_time_minutes) VALUES (?, ?, ?, ?)",
                ("t30", "i", "ins", "30"),
            )
            conn.execute(
                "INSERT INTO recipes (title, ingredients, instructions, prep_time_minutes) VALUES (?, ?, ?, ?)",
                ("t120", "i", "ins", "120"),
            )
            # invalid / blank should sort last
            conn.execute(
                "INSERT INTO recipes (title, ingredients, instructions, prep_time_minutes) VALUES (?, ?, ?, ?)",
                ("tblank", "i", "ins", ""),
            )
            conn.execute(
                "INSERT INTO recipes (title, ingredients, instructions, prep_time_minutes) VALUES (?, ?, ?, ?)",
                ("tnonnum", "i", "ins", "abc"),
            )
            conn.execute(
                "INSERT INTO recipes (title, ingredients, instructions, prep_time_minutes) VALUES (?, ?, ?, ?)",
                ("tonehour", "i", "ins", "1 hour"),
            )
        conn.close()

    def _assert_titles_in_order(self, html: str, titles: list[str]):
        last_idx = -1
        for t in titles:
            idx = html.find(f">{t}<")
            self.assertNotEqual(idx, -1, f"title {t} not found in response")
            self.assertGreater(idx, last_idx, f"title {t} not in expected order")
            last_idx = idx

    def test_sort_prep_time_asc_invalid_last(self):
        resp = self.client.get("/?sort=prep_time_asc")
        self.assertEqual(resp.status_code, 200)
        html = resp.get_data(as_text=True)

        self._assert_titles_in_order(html, ["t5", "t30", "t120"])
        # invalid/blank should be after numeric
        self.assertGreater(html.find(">tblank<"), html.find(">t120<"))
        self.assertGreater(html.find(">tnonnum<"), html.find(">t120<"))
        self.assertGreater(html.find(">tonehour<"), html.find(">t120<"))

    def test_sort_prep_time_desc_invalid_last(self):
        resp = self.client.get("/?sort=prep_time_desc")
        self.assertEqual(resp.status_code, 200)
        html = resp.get_data(as_text=True)

        self._assert_titles_in_order(html, ["t120", "t30", "t5"])
        # invalid/blank should be after numeric
        self.assertGreater(html.find(">tblank<"), html.find(">t5<"))
        self.assertGreater(html.find(">tnonnum<"), html.find(">t5<"))
        self.assertGreater(html.find(">tonehour<"), html.find(">t5<"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
