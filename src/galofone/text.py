"""One way to compare texts, used by every measurement."""

import re
import unicodedata

from num2words import num2words


def norm(s):
    s = unicodedata.normalize("NFC", s).lower().replace("-", " ")
    return " ".join(re.sub(r"[^\w\s]", " ", s).split())


def spoken(s):
    """Numbers as words, so that "28,4%" and "vinte e oito vírgula quatro por cento" compare equal."""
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
