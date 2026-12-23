import unittest
from types import SimpleNamespace
import numpy as np
from chsh import VIEWS, OUTCOMES, probabilities, expectation, sample_numpy, runtime_counts, summarize


class CHSHTests(unittest.TestCase):
    def test_ideal_bound(self):
        ev = {}
        for v in VIEWS:
            p = probabilities(v)
            self.assertAlmostEqual(float(p.sum()), 1)
            ev[v] = expectation(dict(zip(OUTCOMES, p)))
        self.assertAlmostEqual(ev["AB"] + ev["Ab"] + ev["aB"] - ev["ab"], 2 * np.sqrt(2))

    def test_seeded_sampling(self):
        r = sample_numpy(10000)
        self.assertTrue(r["violates_classical_bound"])
        self.assertTrue(all(sum(c.values()) == 10000 for c in r["counts"].values()))
        self.assertFalse(sample_numpy(10000, noise=1)["violates_classical_bound"])

    def test_runtime_results(self):
        fake = [SimpleNamespace(data=SimpleNamespace(c=SimpleNamespace(get_counts=lambda: {"00": 100}))) for _ in VIEWS]
        self.assertEqual(summarize(runtime_counts(fake))["CHSH"], 2)


if __name__ == "__main__":
    unittest.main()
