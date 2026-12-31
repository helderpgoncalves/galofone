import unittest

from galofone.score import paired
from galofone.select import doubt, mend, repair
from galofone.text import brazilian, european, fluent, looped, modern, spoken


class Text(unittest.TestCase):
    def test_numbers_compare_as_spoken(self):
        self.assertEqual(spoken("28,4% em 2009"), spoken("vinte e oito vírgula quatro por cento em dois mil e nove"))
        self.assertEqual(spoken("1.165 euros"), spoken("mil cento e sessenta e cinco euros"))
        self.assertEqual(spoken("Sr. Deputado, Sras. Ministras"), "senhor deputado senhoras ministras")

    def test_a_zero_after_the_comma_counts(self):
        self.assertNotEqual(spoken("2,05"), spoken("2,5"))
        self.assertEqual(spoken("2,05"), spoken("dois vírgula zero cinco"))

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

    def test_consonants_nobody_says(self):
        for old, new in {
            "O aspecto e a perspectiva respectiva": "O aspeto e a perspetiva respetiva",
            "Acção directa do sector, em actos": "Ação direta do setor, em atos",
            "a concepção, a excepção e o projecto eléctrico": "a conceção, a exceção e o projeto elétrico",
            "reflectido e óptimo": "refletido e ótimo",
            "o factor indirecto da inactividade": "o fator indireto da inatividade",
            "contas desactualizadas, a colecta e a factura exacta": "contas desatualizadas, a coleta e a fatura exata",
            "actores proteccionistas, susceptíveis de infracção": "atores protecionistas, suscetíveis de infração",
            "accionistas, extracção e hidroeléctricas": "acionistas, extração e hidroelétricas",
        }.items():
            self.assertEqual(modern(old), new)
            self.assertEqual(spoken(old), spoken(new))
        same = (
            "O facto, o pacto, o contacto, o impacto intacto, a secção, a ficção, a convicção, a opção, a corrupção e o carácter "
            "intelectual do espectador compacto na Direct."
        )
        self.assertEqual(modern(same), same)

    def test_hesitation_goes_and_the_sentence_stays(self):
        self.assertEqual(fluent("Eh, o senhor, eh, disse. Eh... não."), "O senhor, disse. Não.")
        self.assertEqual(fluent("nós, eh, eh preocupa-nos"), "nós, preocupa-nos")
        self.assertEqual(fluent("O chefe tem mel."), "O chefe tem mel.")

    def test_a_verb_the_older_recogniser_lost_is_not_a_doubt(self):
        x = "trata se de um facto"
        self.assertEqual(mend("Trata-se de um facto.", x, "se de um facto"), x)
        self.assertEqual(mend("Trata-se de um facto.", x, "isto se de um facto"), "isto se de um facto")
        self.assertEqual(mend("A lei trata.", "a lei trata", "a trata"), "a trata")

    def test_a_word_needs_a_second_source(self):
        self.assertEqual(doubt("a b c d", "a b c d", "a c d"), (0, False))
        self.assertEqual(doubt("a b x d", "a b c d", "a b c d"), (0.5, False))
        self.assertEqual(doubt("a b c x", "a b c", "a b c"), (0.25, True))


if __name__ == "__main__":
    unittest.main()
