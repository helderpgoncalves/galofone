"""Word error rate with its uncertainty, and the fair comparison of two models."""

import collections
import random

import jiwer

from .text import spoken


def score(items, hyps):
    err, words, parts = [], [], [0, 0, 0]
    for x, h in zip(items, hyps):
        r, h = spoken(x["ref"]), spoken(h)
        o = jiwer.process_words(r, h)
        parts = [a + b for a, b in zip(parts, (o.substitutions, o.deletions, o.insertions))]
        err.append(o.substitutions + o.deletions + o.insertions)
        words.append(len(r.split()))
    rng, ix = random.Random(1), range(len(items))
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


def paired(items, old, new, rounds=4000):
    by = collections.defaultdict(lambda: [0, 0, 0])
    for x, a, b in zip(items, old, new, strict=True):
        r = spoken(x["ref"])
        by[x["voice"]][0] += len(r.split())
        for i, h in ((1, a), (2, b)):
            o = jiwer.process_words(r, spoken(h))
            by[x["voice"]][i] += o.substitutions + o.deletions + o.insertions
    v, rng = list(by.values()), random.Random(1)
    diff = lambda s: 100 * (sum(x[2] for x in s) - sum(x[1] for x in s)) / sum(x[0] for x in s)
    boot = sorted(diff(rng.choices(v, k=len(v))) for _ in range(rounds))
    return dict(
        voices=len(v),
        difference=round(diff(v), 2),
        low=round(boot[int(0.025 * rounds)], 2),
        high=round(boot[int(0.975 * rounds)], 2),
        voices_better=sum(x[2] < x[1] for x in v),
        voices_worse=sum(x[2] > x[1] for x in v),
    )
