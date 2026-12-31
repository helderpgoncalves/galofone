import unittest

from galofone.score import paired
from galofone.select import repair
from galofone.text import looped, spoken


class Text(unittest.TestCase):
    def test_numbers_compare_as_spoken(self):
        self.assertEqual(spoken("28,4% em 2009"), spoken("vinte e oito vírgula quatro por cento em dois mil e nove"))
        self.assertEqual(spoken("1.165 euros"), spoken("mil cento e sessenta e cinco euros"))
        self.assertEqual(spoken("Sr. Deputado, Sras. Ministras"), "senhor deputado senhoras ministras")

    def test_two_against_one_repairs_a_word(self):
        self.assertEqual(repair("O Déficit subiu.", "o défice subiu", "O défice subiu.")[0], "O Défice subiu.")

    def test_one_against_one_changes_nothing(self):
        self.assertEqual(repair("O déficit subiu.", "o défice subiu", "O valor subiu.")[0], "O déficit subiu.")

    def test_abbreviations_are_not_mistakes(self):
        self.assertEqual(
            repair("A Sra. Ministra falou.", "a senhora ministra falou", "A senhora ministra falou.")[0],
            "A Sra. Ministra falou.",
        )

    def test_paired_comparison_sees_the_better_model(self):
        items = [dict(ref="um dois três quatro", voice=str(i)) for i in range(8)]
        r = paired(items, ["um dois três"] * 8, ["um dois três quatro"] * 8)
        self.assertEqual((r["difference"], r["high"], r["voices_better"]), (-25.0, -25.0, 8))

    def test_loops(self):
        self.assertTrue(looped("e depois e depois e depois e depois"))
        self.assertFalse(looped("muito muito obrigado senhor presidente"))


if __name__ == "__main__":
    unittest.main()
