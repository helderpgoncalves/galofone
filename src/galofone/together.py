"""Errors in the talk of several people, where two of them may speak at the same time.

python -m galofone.together SET.json TRANSCRIPTS.json

A set is a list of {"wav", "voice", "said": [{"who", "a", "b", "text"}, ...]}. A model writes one text. Two people who talk together
have no right order between them, so any order is accepted, as long as each person keeps their own: this is MIMO-WER with one output.
Sounds of hesitation do not count, in the reference or in the transcript.
"""

import json
import re
import sys

import numpy as np

from .text import spoken

SOUNDS = re.compile(r"(?<![\w-])(?:hum|ah|hã|eh|hm|uh|ham|ahn)(?![\w-])[,.…]*\s*", re.I)


def words(text):
    return spoken(SOUNDS.sub("", text)).split()


def _align(a, b, h):
    """What happened to each word of the two people: 0 written, 1 swapped, 2 missing; and how many words are extra."""
    n, m, k = len(a), len(b), len(h)
    cost, step = np.full((n + 1, m + 1, k + 1), 60000, np.uint16), np.zeros((n + 1, m + 1, k + 1), np.uint8)
    cost[0, 0, 0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            for x in range(k + 1):
                if i + j + x == 0:
                    continue
                best, how = 60000, 0
                if x and cost[i, j, x - 1] + 1 < best:
                    best, how = cost[i, j, x - 1] + 1, 1
                if i and cost[i - 1, j, x] + 1 < best:
                    best, how = cost[i - 1, j, x] + 1, 2
                if j and cost[i, j - 1, x] + 1 < best:
                    best, how = cost[i, j - 1, x] + 1, 3
                if i and x and cost[i - 1, j, x - 1] + (a[i - 1] != h[x - 1]) < best:
                    best, how = cost[i - 1, j, x - 1] + (a[i - 1] != h[x - 1]), 4
                if j and x and cost[i, j - 1, x - 1] + (b[j - 1] != h[x - 1]) < best:
                    best, how = cost[i, j - 1, x - 1] + (b[j - 1] != h[x - 1]), 5
                cost[i, j, x], step[i, j, x] = best, how
    of_a, of_b = np.zeros(n, np.uint8), np.zeros(m, np.uint8)
    i, j, x, extra = n, m, k, 0
    while i + j + x:
        how = step[i, j, x]
        if how == 1:
            x, extra = x - 1, extra + 1
        elif how == 2:
            i -= 1
            of_a[i] = 2
        elif how == 3:
            j -= 1
            of_b[j] = 2
        elif how == 4:
            i, x = i - 1, x - 1
            of_a[i] = a[i] != h[x]
        else:
            j, x = j - 1, x - 1
            of_b[j] = b[j] != h[x]
    return of_a, of_b, extra


try:
    import numba

    _align = numba.njit(cache=True)(_align)
except ImportError:
    pass  # the same answer, a thousand times slower


def count(x, text):
    """[words, swapped, missing, extra, words said while somebody else talked, and of those, how many were lost]."""
    said = sorted(x["said"], key=lambda s: s["a"])
    much = {}
    for s in said:
        much[s["who"]] = much.get(s["who"], 0) + len(words(s["text"]))
    main = max(much, key=much.get)
    lines, over = ([], []), ([], [])  # the one who talks most, and everybody else
    for s in said:
        w, side = words(s["text"]), s["who"] != main
        together = any(
            q["who"] != s["who"] and q["a"] < s["b"] - 0.05 and q["b"] > s["a"] + 0.05 and words(q["text"]) for q in said
        )
        lines[side].extend(w)
        over[side].extend([together] * len(w))
    number = {}
    code = lambda ws: np.array([number.setdefault(w, len(number)) for w in ws], np.int32)
    a, b, extra = _align(code(lines[0]), code(lines[1]), code(words(text)))
    how, together = np.concatenate([a, b]), np.array(over[0] + over[1], bool)
    return [int(v) for v in (len(how), (how == 1).sum(), (how == 2).sum(), extra, together.sum(), (how[together] > 0).sum())]


def main():
    items, texts = (json.load(open(f, encoding="utf-8")) for f in sys.argv[1:3])
    n, swapped, missing, extra, together, lost = np.sum([count(x, t) for x, t in zip(items, texts, strict=True)], 0)
    print(f"{n} words, error {100 * (swapped + missing + extra) / n:.1f}%: {swapped} swapped, {missing} missing, {extra} extra")
    print(f"{together} words said while somebody else talked, {100 * lost / max(together, 1):.1f}% lost")


if __name__ == "__main__":
    main()
