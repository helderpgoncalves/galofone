import unittest

try:
    from galofone.together import count
except ImportError:
    raise unittest.SkipTest("needs the train extra") from None

TALK = dict(
    said=[
        dict(who="A", a=0, b=4, text="Ontem fui ao mercado comprar peixe."),
        dict(who="B", a=3, b=5, text="Hum, estava fresco?"),
        dict(who="A", a=5, b=6, text="Sim."),
    ]
)


class Together(unittest.TestCase):
    def test_either_order_is_right_for_people_who_talk_together(self):
        for text in (
            "Ontem fui ao mercado comprar peixe. Estava fresco? Sim.",
            "Ontem fui ao mercado estava fresco comprar peixe sim",
        ):
            self.assertEqual(count(TALK, text), [9, 0, 0, 0, 8, 0, 0], text)

    def test_the_voice_that_was_not_written_is_counted_as_lost(self):
        self.assertEqual(count(TALK, "Ontem fui ao mercado comprar peixe. Sim."), [9, 0, 2, 0, 8, 0, 2])
        self.assertEqual(count(TALK, "Ontem fui ao mercado comprar peixe. Estava frio? Sim."), [9, 1, 0, 0, 8, 1, 0])

    def test_nobody_may_change_their_own_order(self):
        self.assertGreater(sum(count(TALK, "Comprar peixe ontem fui ao mercado. Estava fresco? Sim.")[1:4]), 0)


if __name__ == "__main__":
    unittest.main()
