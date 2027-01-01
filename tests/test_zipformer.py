import unittest

try:
    import torch

    from galofone.zipformer import ALLOWED, Pieces, Pintainho
except ImportError:
    torch = None


@unittest.skipUnless(torch, "needs torch")
class Small(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.manual_seed(0)
        cls.model = Pintainho().eval()

    def test_a_batch_hears_what_each_one_hears_alone(self):
        f = self.model.sound(torch.randn(3, 24000) / 10)
        with torch.no_grad():
            together, alone = self.model.hear(f), torch.cat([self.model.hear(x[None]) for x in f])
        self.assertEqual(together.shape, (3, 36, 512))
        self.assertLess(float((together - alone).abs().max()), 1e-4)

    def test_what_is_recalled_step_by_step_is_what_training_uses(self):
        y = torch.tensor([[5, 40, 41, 42]])
        whole = self.model.recall(torch.nn.functional.pad(y, (2, 0)).unfold(1, 2, 1))
        self.assertTrue(torch.allclose(whole[0, 2], self.model.recall(y[:, :2])[0], atol=1e-6))

    def test_the_loss_in_parts_is_the_loss_of_all(self):
        from galofone import zipformer

        f, texts = self.model.sound(torch.randn(3, 24000) / 10), [[5, 40], [6, 7, 8, 9, 50], []]
        whole, was = self.model.loss(f, texts), zipformer.AT_ONCE
        zipformer.AT_ONCE = 1  # one utterance at a time
        try:
            self.assertAlmostEqual(float(self.model.loss(f, texts)), float(whole), places=4)
        finally:
            zipformer.AT_ONCE = was

    def test_silence_costs_what_the_usual_loss_says(self):
        from torchaudio.functional import rnnt_loss

        f = self.model.sound(torch.randn(1, 24000) / 10)
        with torch.no_grad():
            p = self.model.choose(
                self.model.hear(f)[:, :, None], self.model.recall(torch.zeros(1, 1, 2, dtype=torch.long))[:, None]
            )
            n = torch.tensor([p.shape[1]], dtype=torch.int32)
            usual = rnnt_loss(p, torch.zeros(1, 0, dtype=torch.int32), n, n * 0, blank=0, reduction="sum")
            self.assertAlmostEqual(float(self.model.loss(f, [[]])) / float(usual), 1, places=4)

    def test_words_go_to_pieces_and_back(self):
        own = ["<blk>", "<sos/eos>", "<unk>", "▁", ","] + ["."] * 27 + ["▁a", "ão", "▁ma", "m", "a", "n", "h", "ã"]
        pieces = [""] * 4128
        for i, p in zip(ALLOWED, own):
            pieces[i] = p
        p = Pieces(pieces)
        self.assertEqual(p.decode(p.encode("amanhã, a mamã.")), "amanhã, a mamã.")

    def test_rounded_weights_are_those_of_the_file_and_the_full_ones_come_back(self):
        import numpy as np

        from galofone.tzf import File, Rounded

        file = File.__new__(File)
        file.weights = {
            n: (tuple(w.shape), 4, 64, 1, 0) if w.dim() > 1 else (tuple(w.shape), 32, 0, 0, 0)
            for n, w in self.model.named_parameters()
        }
        full = {n: w.detach().clone() for n, w in self.model.named_parameters()}
        r = Rounded(self.model, file)
        r.press()
        for n, w in self.model.named_parameters():
            if w.dim() < 2:
                continue
            file.raw = b"\0" * 4 + file.store(n, full[n].numpy())
            file.weights[n] = (*file.weights[n][:4], 4)
            self.assertTrue(np.allclose(file.load(n), w.detach().numpy(), atol=1e-6), n)
        r.release()
        self.assertTrue(all(torch.equal(w, full[n]) for n, w in self.model.named_parameters()))


if __name__ == "__main__":
    unittest.main()
