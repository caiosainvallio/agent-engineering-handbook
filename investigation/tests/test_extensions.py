import unittest
from investiga.knowledge import exercise
from investiga.integrations import run_metadata


class Extensions(unittest.TestCase):
    def test_memory(self):
        r = exercise()
        self.assertEqual((r["before"], r["after"]), ([17, 21], [17, 23]))
        self.assertNotIn("metric", r["top_two"]["exact"])
        self.assertIn("metric", r["top_two"]["aliases"])

    def test_metadata(self):
        actual = run_metadata(
            dict(
                run_id=9,
                state=dict(result_state="FAILED", state_message="private"),
                secret="hidden",
            )
        )
        self.assertNotIn("private", str(actual))
        self.assertNotIn("hidden", str(actual))
        self.assertEqual(actual["publication"], "requires independent lineage")

    def test_unknown_receipt(self):
        from investiga.client import confirm

        with self.assertRaises(ValueError):
            confirm(dict(status="confirmed", schema=3, receipt="r", hash="x"), "x")
