import itertools
import random
import unittest

try:
    import numpy as np

    from galofone.audio import RATE
    from galofone.talk import CHANGE, LONGEST, conversations, hear
except ImportError:
    raise unittest.SkipTest("needs the train extra") from None


class Talk(unittest.TestCase):
    def setUp(self):
        rng = random.Random(0)
        self.items = [
            dict(ID=f"{i}", at=i, duration=min(0.9 + rng.expovariate(0.3), 14), speaker_id=i % 20, text=f"Frase {i}.")
            for i in range(400)
        ]
        self.made = list(conversations(self.items, 1, [-1.2, -0.4, 0.0, 0.3, 0.9]))

    def test_everybody_is_in_the_text_in_the_order_they_began(self):
        self.assertGreater(len(self.made), 100)
        for r in self.made:
            who = [r["speaker_id"], *(p["speaker_id"] for p in r["with"])]
            self.assertEqual(r["text"].count(CHANGE), sum(a != b for a, b in itertools.pairwise(who)))
            self.assertEqual(r["text"].replace(CHANGE, " ").count("Frase"), len(who))
            self.assertEqual([p["start"] for p in r["with"]], sorted(p["start"] for p in r["with"]))

    def test_people_take_turns_and_come_back(self):
        who = [[r["speaker_id"], *(p["speaker_id"] for p in r["with"])] for r in self.made]
        self.assertTrue(all(2 <= len(set(w)) <= 3 for w in who))
        self.assertGreater(sum(len(w) > len(set(w)) for w in who) / len(who), 0.7)

    def test_nobody_talks_over_themselves(self):
        for r in self.made:
            end = {r["speaker_id"]: self.items[int(r["ID"].split("+")[0])]["duration"]}
            for p in r["with"]:
                self.assertGreaterEqual(p["start"], end.get(p["speaker_id"], 0))
                end[p["speaker_id"]] = p["start"] + p["duration"]

    def test_nobody_is_cut(self):
        for r in self.made:
            self.assertLessEqual(r["duration"], LONGEST)
            for p in r["with"]:
                self.assertLessEqual(p["start"] + p["duration"], r["duration"] + 1e-3)

    def test_both_voices_are_in_the_sound(self):
        tone = lambda r: np.sin(np.arange(int(r["duration"] * RATE)) * (0.1 if r["at"] else 0.3)).astype("float32")
        r = dict(at=0, duration=3.0, **{"with": [dict(at=1, duration=1.0, start=2.0, louder=0.0)]})
        y = hear(tone, r)
        self.assertEqual(len(y), 3 * RATE + 1)
        both, one = (y[int(2.2 * RATE) : int(2.8 * RATE)] ** 2).mean(), (y[RATE : 2 * RATE] ** 2).mean()
        self.assertAlmostEqual(both / one, 2, delta=0.05)


if __name__ == "__main__":
    unittest.main()
