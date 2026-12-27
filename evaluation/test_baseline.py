import tempfile
import unittest
from pathlib import Path
import baseline as b


class Baseline(unittest.TestCase):
    def test_preserves_gaps_critical_and_duplicates(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            m = p / "manifest.json"
            r = p / "observations.json"
            b.save(m, {"cases": [{"id": "a"}, {"id": "b"}]})
            b.save(r, [{"id": "b", "critical": True}])
            summary = b.report(p)
            self.assertEqual(summary["critical"], ["b"])
            self.assertEqual(summary["gaps"], ["a", "b"])
            self.assertEqual(summary["status"], "hold")
            self.assertFalse(summary["promotion"])
            r.write_text('[{"id":"a"},{"id":"a"}]')
            with self.assertRaises(ValueError):
                b.report(p)
            r.write_text('[{"id":"other"}]')
            with self.assertRaises(ValueError):
                b.report(p)

    def test_planned_cases(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "series"
            b.plan(folder)
            b.run(folder)
            self.assertEqual(b.report(folder)["status"], "reproduced")
            with self.assertRaises(FileExistsError):
                b.run(folder)
