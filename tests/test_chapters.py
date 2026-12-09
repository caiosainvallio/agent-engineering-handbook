"""Run the standalone examples from the book, including their assertions."""
import re
import subprocess
import sys
import unittest
from pathlib import Path


class ChapterExamples(unittest.TestCase):
    def test_printed_examples(self):
        book = Path(__file__).resolve().parents[1] / "book"
        for name in ("arquiteturas", "benchmarks", "frameworks", "inferencia", "ai-engineer"):
            with self.subTest(chapter=name):
                text = (book / (name + ".qmd")).read_text()
                examples = re.findall(r"^```python\n(.*?)^```$", text, re.M | re.S)
                self.assertTrue(examples)
                for example in examples:
                    self.assertIn("assert ", example)
                    subprocess.run([sys.executable, "-I", "-c", example],
                                   check=True, timeout=10)

    def test_talk_evidence_links(self):
        source = Path(__file__).resolve().parents[1] / "book" / "palestras.qmd"
        sections = re.split(r"^#### .*?\{#p[0-9]+\}$", source.read_text(), flags=re.M)[1:]
        ids = set()
        for section in sections:
            talk = re.findall(r"https://ai[.]engineer/talks/([\w-]{11})-", section)
            self.assertEqual(len(talk), 1)
            ids.add(talk[0])
            links = re.findall(r"\[(\d+):(\d+)\]\(https://www[.]youtube[.]com/watch[?]v=([\w-]+)&t=(\d+)s\)", section)
            self.assertEqual(len({link[3] for link in links}), 2)
            for minutes, seconds, video, offset in links:
                self.assertEqual(video, talk[0])
                self.assertEqual(60 * int(minutes) + int(seconds), int(offset))
        self.assertEqual(len(sections), 24)
        self.assertEqual(len(ids), 24)
