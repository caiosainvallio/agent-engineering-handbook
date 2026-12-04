"""Run the four standalone examples from the book, including their assertions."""
import re
import subprocess
import sys
import unittest
from pathlib import Path


class ChapterExamples(unittest.TestCase):
    def test_printed_examples(self):
        book = Path(__file__).resolve().parents[1] / "book"
        for name in ("arquiteturas", "benchmarks", "frameworks", "inferencia"):
            with self.subTest(chapter=name):
                text = (book / (name + ".qmd")).read_text()
                examples = re.findall(r"^```python\n(.*?)^```$", text, re.M | re.S)
                self.assertTrue(examples)
                for example in examples:
                    self.assertIn("assert ", example)
                    subprocess.run([sys.executable, "-I", "-c", example],
                                   check=True, timeout=10)
