import unittest

try:
    import torch
except ImportError:
    torch = None


@unittest.skipIf(torch is None, "needs torch")
class Squeeze(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(0)
        self.model = torch.nn.Sequential(torch.nn.Linear(512, 512), torch.nn.Linear(512, 512))

    def test_few_values_per_group_and_the_full_weights_come_back(self):
        from galofone.squeeze import ROWS, Squeezed

        w = self.model[0].weight
        full, s = w.detach().clone(), Squeezed(self.model, {"0.weight": 2})
        s.press()
        for rows in w.detach().split(ROWS):
            self.assertLessEqual(len(rows.unique()), 4)
        s.release()
        self.assertTrue(torch.equal(w, full))

    def test_more_bits_lose_less_and_the_table_is_near_the_best_known(self):
        from galofone.squeeze import assign, fit

        x = torch.randn(4, 200_000)
        loss = [((t := fit(x, b, rounds=200)).gather(1, assign(x, t)) - x).pow(2).mean().item() for b in (2, 3)]
        self.assertAlmostEqual(loss[0], 0.1175, delta=0.003)  # Max, 1960: best possible for a normal distribution
        self.assertAlmostEqual(loss[1], 0.0345, delta=0.002)

    def test_size_counts_places_tables_and_the_rest(self):
        from galofone.squeeze import megabytes

        n = 512 * 512
        expected = n * 2 / 8 + 32 * 4 * 2 + n * 2 + 2 * 512 * 2
        self.assertAlmostEqual(megabytes(self.model, {"0.weight": 2}) * 1e6, expected)


if __name__ == "__main__":
    unittest.main()
