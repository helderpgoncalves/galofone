import unittest

from galofone.score import paired
from galofone.select import repair
from galofone.text import brazilian, european, looped, spoken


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

    def test_spelling_of_portugal(self):
        for brazil, portugal in {
            "O déficit econômico": "O défice económico",
            "Antônio e o Comitê": "António e o Comité",
            "o controle do gênero": "o controlo do género",
            "o fato de não haver registro": "o facto de não haver registo",
        }.items():
            self.assertEqual(european(brazil), portugal)
            self.assertTrue(brazilian(brazil))

    def test_what_is_already_portuguese_stays(self):
        for s in (
            "Dói-me o estômago, e a fêmea também.",
            "Dêmos um passeio junto ao Rhône.",
            "Quero que controle a despesa, que o controle bem.",
            "Vestiu o fato de treino, de fato e gravata.",
            "Eles têm-no e vêm amanhã; a avó e o avô também.",
        ):
            self.assertEqual(european(s), s)
            self.assertEqual(brazilian(s), [])

    def test_other_words_are_counted_and_left(self):
        self.assertEqual(european("a equipe"), "a equipe")
        self.assertEqual(brazilian("a equipe"), ["equipe"])


if __name__ == "__main__":
    unittest.main()
