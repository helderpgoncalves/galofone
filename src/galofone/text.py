"""One way to compare texts, used by every measurement."""

import re
import unicodedata

from num2words import num2words


def norm(s):
    s = unicodedata.normalize("NFC", s).lower().replace("-", " ")
    return " ".join(re.sub(r"[^\w\s]", " ", s).split())


def spoken(s):
    """Numbers as words, so that "28,4%" and "vinte e oito vírgula quatro por cento" compare equal; so do both spellings
    of a consonant that is not said ("aspecto", "aspeto")."""
    s = modern(unicodedata.normalize("NFC", s))
    s = re.sub(r"(?<=\d)\.(?=\d{3}\b)", "", s).replace("%", " por cento").replace("€", " euros")
    s = re.sub(r"(\d+),(\d+)", lambda m: f"{num2words(int(m[1]), lang='pt')} vírgula {num2words(int(m[2]), lang='pt')}", s)
    s = re.sub(r"\d+", lambda m: num2words(int(m[0]), lang="pt") if len(m[0]) < 10 else m[0], s)
    s = re.sub(
        r"\b(Sr|Dr)(a?)(s?)\.", lambda m: {"Sr": "senhor", "Dr": "doutor"}[m[1]] + (m[2] or ("e" if m[3] else "")) + m[3], s
    )
    return norm(s)


def looped(s):
    """A few words said over and over: the way recognisers of this kind fail."""
    return bool(re.search(r"\b(\w+(?: \w+){0,5})(?: \1\b){3,}", s))


# Spelling of Brazil for words that Portugal writes in another way. Only forms that do not exist in Portugal are here.
SPELLING = {
    "déficit": "défice",
    "déficits": "défices",
    "registro": "registo",
    "registros": "registos",
    "porcentagem": "percentagem",
    "porcentagens": "percentagens",
    "comitê": "comité",
    "comitês": "comités",
    "clichê": "cliché",
    "clichês": "clichés",
    "bebê": "bebé",
    "bebês": "bebés",
    "cotidiano": "quotidiano",
    "cotidiana": "quotidiana",
    "umidade": "humidade",
    "úmido": "húmido",
    "úmida": "húmida",
    "conosco": "connosco",
    "mídia": "média",
    "dezesseis": "dezasseis",
    "dezessete": "dezassete",
    "dezenove": "dezanove",
}
# Other words, not another spelling: somebody may have said them, so they are counted and never replaced.
VOCABULARY = {
    "equipe",
    "equipes",
    "ônibus",
    "planejamento",
    "gerenciamento",
    "gerenciar",
    "bilhão",
    "bilhões",
    "trilhão",
    "trilhões",
}
SAME = {
    "estômago",
    "estômagos",
    "fêmea",
    "fêmeas",
    "dêmos",
    "rhône",
    "même",
} | VOCABULARY  # written with a circumflex in Portugal too
LETTERS = re.compile(r"[^\W\d_]+(?:-[^\W\d_]+)*")
NOUN = re.compile(r"(?<!que )(?<!não )\b(o|do|no|ao|um|sob|sem|pelo) controle\b", re.I)
FACT = re.compile(r"\b(o|do|ao|pelo) fato (?=que\b|de (?!treino|banho|macaco|gala|cerimónia))", re.I)


# Consonants Portugal stopped writing with the 1990 agreement and Brazil may still write. Only words where it is never said.
SILENT = re.compile(
    r"\b(?:(?:pers|pros|retros)pec(?=tiv)|respec(?=tiv)|aspec(?=tos?\b)|direc(?=t(?:[oa]s?\b|amente|iv|or|riz)|ç(?:ão|ões)\b)"
    r"|(?:in)?correc(?=t[oa]s?\b|ç)|inspec(?=t[oa]r|ç)|(?:con|per|re|ex|inter)cep(?=ç)|excep(?=cion|t[ou])|detec(?=t[aáeo]|ç)"
    r"|(?:sub|inter)?sec(?=tor(?:es|ia[li]s?)?\b)|ac(?=tos?\b|tua|tiv|ç(?:ão|ões)\b)|objec(?=tiv|t[oa]s?\b|ç)|projec(?=t[oa]|ç)"
    r"|colec(?=tiv|ç)|reflec(?=t)|protec(?=ç|t)|selec(?=ç)|redac(?=ç|t)|reac(?=ç)|frac(?=ç)|afec(?=t)"
    r"|efec(?=t)|adop(?=t|ç)|óp(?=tim)|arquitec(?=t)|el[eé]c(?=tr[iíoó]))",
    re.I,
)
HESITATION = re.compile(r"(^|[.?!…]\s+)?(?:\beh\b[,.…]*\s*)+(\w)?", re.I)


def modern(text):
    """Spelling in force in Portugal: "aspeto", "respetivo", "conceção"."""
    return SILENT.sub(lambda m: m[0][:-1], text)


def fluent(text):
    """Without the "eh" of somebody looking for a word."""
    return HESITATION.sub(lambda m: (m[1] or "") + ((m[2] or "").upper() if m[1] is not None else m[2] or ""), text).strip()


def european(text):
    """The same words as Portugal writes them. What was said does not change, only its spelling."""

    def one(m):
        w = m[0].lower()
        new = SPELLING.get(w, w)
        if new == w and "-" not in w and w not in SAME:  # econômico, gênero: open vowel in Portugal
            new = re.sub(r"[êô](?=[mn][aeiouáéíóúãõâ])", lambda v: "é" if v[0] == "ê" else "ó", w)
        if new == w:
            return m[0]
        return new.upper() if m[0].isupper() and len(w) > 1 else new.capitalize() if m[0][0].isupper() else new

    return FACT.sub(r"\1 facto ", NOUN.sub(r"\1 controlo", LETTERS.sub(one, text)))


def brazilian(text):
    """Words of a text that Portugal writes, or says, in another way."""
    before, after = LETTERS.findall(text), LETTERS.findall(european(text))
    return [a for a, b in zip(before, after) if a != b or a.lower() in VOCABULARY]
