import re
import unittest

from galofone.report import ROOT, SETS, load, render
from galofone.score import score


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


class Benchmarks(unittest.TestCase):
    def test_the_page_is_what_the_transcripts_say(self):
        self.assertEqual(read("docs/benchmarks.md"), render())

    def test_every_result_covers_its_whole_set(self):
        sets, runs = load()
        for name, r in runs.items():
            for s, x in r.items():
                self.assertEqual(len(x["hyps"]), len(sets[s]), f"{name} {s}")
                self.assertRegex(x["revision"], r"^([0-9a-f]{40}|[0-9a-f]{64}|macOS [\d.]+)$")

    def test_numbers_in_the_readmes_are_measured(self):
        sets, runs = load()
        q = [score(sets[s], r[s]["hyps"]) for r in runs.values() for s in SETS if s in r]
        # from the counts: rounding an already rounded number would give 6.5 for 6.445
        real = {f"{100 * (x['swapped'] + x['missing'] + x['extra']) / x['words']:.1f}" for x in q}
        for f in ("README.md", "README.pt.md"):
            table = re.search(r"<!-- benchmarks -->(.*?)<!-- /benchmarks -->", read(f), re.S)[1]
            found = {x.replace(",", ".") for x in re.findall(r"\d+[.,]\d", table)}
            self.assertTrue(found)
            self.assertLessEqual(found, real, f)


if __name__ == "__main__":
    unittest.main()
