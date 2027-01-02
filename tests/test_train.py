import unittest
from types import SimpleNamespace

try:
    import torch

    from galofone.talk import CHANGE
    from galofone.train import Collate
except ImportError:
    raise unittest.SkipTest("needs the train extra") from None

MARK = 14


class Processor:
    """Like the real one: words in, the next word asked for, and special words not asked for."""

    tokenizer = SimpleNamespace(convert_tokens_to_ids=lambda word: MARK)

    def __init__(self, loses=False):
        self.loses = loses

    def __call__(self, audio, text, output_labels):
        ids = [[1, *(MARK if w == CHANGE else 100 + len(w) for w in t.replace(CHANGE, f" {CHANGE} ").split()), 2] for t in text]
        size = max(map(len, ids))
        x = torch.tensor([i + [0] * (size - len(i)) for i in ids])
        if self.loses:
            x[x == MARK] = 99
        y = x[:, 1:].clone()
        y[y == MARK] = -100
        return {"decoder_input_ids": x[:, :-1], "labels": y}


class Marks(unittest.TestCase):
    batch = [(None, f"Foste lá?{CHANGE}Fui.{CHANGE}E então"), (None, "Só uma pessoa")]

    def test_every_mark_is_asked_for_one_place_before_it_goes_in(self):
        x = Collate(Processor())(self.batch)
        self.assertEqual((x["labels"][:, :-1] == MARK).tolist(), (x["decoder_input_ids"][:, 1:] == MARK).tolist())
        self.assertEqual(int((x["labels"] == MARK).sum()), 2)

    def test_training_stops_if_a_mark_is_lost(self):
        with self.assertRaises(ValueError):
            Collate(Processor(loses=True))(self.batch)


if __name__ == "__main__":
    unittest.main()
