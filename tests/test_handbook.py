import itertools
import shutil
import tempfile
import unittest
from pathlib import Path
from book.lab import pass_k, avaliar, resolver, VERSOES
from scripts.check import ROOT, skill


class Handbook(unittest.TestCase):
    def test_probabilities_by_enumeration(self):
        for n in range(1, 9):
            for c in range(n+1):
                for k in range(1, n+1):
                    groups = list(itertools.combinations([1]*c+[0]*(n-c), k))
                    for actual, predicate in zip(pass_k(n,c,k), (any, all)):
                        self.assertAlmostEqual(actual, sum(map(predicate, groups))/len(groups))

    def test_invalid_counts(self):
        for args in [(0,0,0), (2,3,1), (3,1,4), (2,-1,1)]:
            with self.assertRaises(ValueError):
                pass_k(*args)

    def test_grader(self):
        for rows in itertools.permutations(VERSOES):
            self.assertTrue(avaliar(resolver(rows)))
        for output in [[], [("Norte",3)]*2, [("Sul",1),("Norte",3)], list(VERSOES)]:
            self.assertFalse(avaliar(output))

    def test_broken_skill_rejected(self):
        src = ROOT/"skills"/"design-agent-evals"
        with tempfile.TemporaryDirectory() as tmp:
            dest = shutil.copytree(src, Path(tmp)/src.name)
            skill(dest)
            (dest/"template.md").unlink()
            with self.assertRaises(ValueError):
                skill(dest)
