"""Word error rate with its uncertainty, and the fair comparison of two models."""

import collections
import itertools
import random

import jiwer

from .text import spoken


def count(x, h):
    """Words of a reference, and those swapped, missing and extra in a transcript. A transcript that cannot be published is already a count."""
    if not isinstance(h, str):
        return h
    r = spoken(x["ref"])
    o = jiwer.process_words(r, spoken(h))
    return [len(r.split()), o.substitutions, o.deletions, o.insertions]


def score(items, hyps):
    """Word error rate with its 95% interval, by drawing whole voices: sentences of one person are not separate evidence."""
    by, parts = collections.defaultdict(lambda: [0, 0]), [0, 0, 0]
    for i, (x, h) in enumerate(zip(items, hyps, strict=True)):
        n, *wrong = count(x, h)
        parts = [a + b for a, b in zip(parts, wrong)]
        voice = by[x.get("voice", i)]
        voice[0] += sum(wrong)
        voice[1] += n
    err, words = zip(*by.values())
    rng, ix = random.Random(1), range(len(err))
    boot = sorted(
        100 * sum(err[i] for i in s) / sum(words[i] for i in s) for s in (rng.choices(ix, k=len(ix)) for _ in range(1000))
    )
    return dict(
        wer=round(100 * sum(err) / sum(words), 2),
        low=round(boot[25], 2),
        high=round(boot[975], 2),
        swapped=parts[0],
        missing=parts[1],
        extra=parts[2],
        words=sum(words),
    )


def paired(items, old, new, rounds=4096):
    """Difference between two models with its 95% interval, by swapping the two models in whole voices.

    With no difference between them, which one is called new should not matter. The interval holds every difference that
    such swaps do not contradict. Tests of this kind have few voices of unequal length, where resampling voices finds
    differences that do not exist two or three times too often.
    """
    by = collections.defaultdict(lambda: [0, 0, 0])
    for x, a, b in zip(items, old, new, strict=True):
        (n, *first), (_, *second) = count(x, a), count(x, b)
        for i, k in enumerate((n, sum(first), sum(second))):
            by[x["voice"]][i] += k
    v, rng = [(100 * (b - a), n) for n, a, b in by.values()], random.Random(1)
    every = 2 ** len(v) <= rounds
    swaps = itertools.product((1, -1), repeat=len(v)) if every else (rng.choices((1, -1), k=len(v)) for _ in range(rounds))
    sums = [(sum(s * d for s, (d, _) in zip(q, v)), sum(s * n for s, (_, n) in zip(q, v))) for q in swaps]
    total, words = sum(d for d, _ in v), sum(n for _, n in v)

    def possible(x):
        real = abs(total - x * words) - 1e-6
        return sum(abs(d - x * n) >= real for d, n in sums) > 0.05 * len(sums)

    def end(outside):
        inside = total / words
        for _ in range(30):
            x = (inside + outside) / 2
            inside, outside = (x, outside) if possible(x) else (inside, x)
        return round(inside, 2) + 0.0

    return dict(
        voices=len(v),
        difference=round(total / words, 2),
        low=end(-200),
        high=end(200),
        p=round((sum(abs(d) >= abs(total) - 1e-6 for d, _ in sums) + (not every)) / (len(sums) + (not every)), 5),
        voices_better=sum(d < 0 for d, _ in v),
        voices_worse=sum(d > 0 for d, _ in v),
        voices_that_count=round(words**2 / sum(n * n for _, n in v), 1),
    )


def holm(ps):
    """The p-values of several questions asked together, corrected by Holm's method, in the order given."""
    out, worst = [0.0] * len(ps), 0.0
    for rank, i in enumerate(sorted(range(len(ps)), key=ps.__getitem__)):
        worst = max(worst, min(1.0, (len(ps) - rank) * ps[i]))
        out[i] = worst
    return out
