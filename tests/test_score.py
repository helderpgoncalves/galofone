import unittest

from galofone.score import holm, paired


def voices(*errors):
    """One recording of 100 words per voice; each pair is the errors of the old and of the new model."""
    items = [dict(ref="", voice=i) for i in range(len(errors))]
    return items, [[100, a, 0, 0] for a, _ in errors], [[100, b, 0, 0] for _, b in errors]


class Score(unittest.TestCase):
    def test_p_counts_every_way_to_swap_the_models(self):
        # eight voices, all better by the same: only 2 of the 256 ways are as far from zero
        self.assertEqual(paired(*voices(*[(10, 5)] * 8))["p"], round(2 / 256, 5))

    def test_equal_models_are_not_told_apart(self):
        self.assertEqual(paired(*voices(*[(10, 10)] * 8))["p"], 1)

    def test_p_is_never_zero_when_the_ways_are_drawn(self):
        self.assertEqual(paired(*voices(*[(10, 5)] * 40))["p"], round(1 / 4097, 5))

    def test_p_and_interval_agree(self):
        for errors in (
            [(10, 7), (9, 8), (12, 7), (8, 8), (11, 9), (10, 6), (9, 5)],
            [(10, 7), (9, 12), (12, 7), (8, 9), (11, 9)],
        ):
            r = paired(*voices(*errors))
            self.assertEqual(r["p"] <= 0.05, r["high"] < 0 or r["low"] > 0, r)

    def test_holm(self):
        for got, want in zip(holm([0.01, 0.04, 0.03, 0.005]), [0.03, 0.06, 0.06, 0.02], strict=True):
            self.assertAlmostEqual(got, want)


if __name__ == "__main__":
    unittest.main()
