"""Talk of several people at once, made from recordings of one person at a time.

python -m galofone.talk LABELS.jsonl OUT.jsonl --hours 150 [--gaps GAPS.json]

People in a conversation start before the other ends, or say a short word while the other goes on. A model that only heard one person
at a time drops one of the two. Here each line is a small conversation of two or three people, and its text has all of them in the
order they began, with a mark where the person changes.

GAPS.json holds real moments between turns: seconds from the end of one person to the start of the next, negative when they overlap.
"""

import argparse
import bisect
import json
import random

import numpy as np

from .audio import RATE

CHANGE = "<|spkchange|>"
LONGEST = 28.0


def hear(read, r):
    """The sound of a line: one recording, or several placed where the line says."""
    y = read(r)
    if "with" not in r:
        return y
    out = np.zeros(int(r["duration"] * RATE) + 1, "float32")
    out[: len(y)] = y[: len(out)]
    power = float(np.sqrt((y**2).mean())) + 1e-6
    for p in r["with"]:
        z, at = read(p), int(p["start"] * RATE)
        z = z * (power / (float(np.sqrt((z**2).mean())) + 1e-6) * 10 ** (p["louder"] / 20))
        z = z[: len(out) - at]
        out[at : at + len(z)] += z
    return out


def moment(rng, before, length, gaps):
    """Where the next person starts, after a turn from `before[0]` to `before[1]`."""
    a, b = before
    if length < 2.5 and b - a > length + 1 and rng.random() < 0.5:  # a short word while the other goes on
        return rng.uniform(a + 0.5, b - length)
    return max(b + rng.choice(gaps), a + 0.3)


def conversations(items, hours, gaps, seed=1):
    """Small conversations of different people, until there are this many hours of them."""
    rng, total, tries = random.Random(seed), 0.0, 0
    near = sorted((r for r in items if 0.8 <= r["duration"] <= 16), key=lambda r: r["duration"])
    length = [r["duration"] for r in near]
    short = near[: bisect.bisect(length, 2.5)]
    while total < hours * 3600 and tries < 100 * len(near) + 1000:
        tries += 1
        first = rng.choice(near)
        said, people = [(0.0, first)], {first["speaker_id"]}
        last, end = (0.0, first["duration"]), first["duration"]
        for _ in range(rng.choice((1, 1, 2, 3))):
            r = rng.choice(short if short and rng.random() < 0.4 else near)
            if r["speaker_id"] in people:
                continue
            start = moment(rng, last, r["duration"], gaps)
            if max(end, start + r["duration"]) > LONGEST:
                continue
            said.append((start, r))
            people.add(r["speaker_id"])
            if start + r["duration"] > last[1]:
                last = start, start + r["duration"]
            end = max(end, start + r["duration"])
        if len(said) < 2:
            continue
        others = sorted(said[1:], key=lambda x: x[0])
        yield dict(
            first,
            ID="+".join(r["ID"] for _, r in [said[0], *others]),
            duration=end,
            text=CHANGE.join([first["text"], *(r["text"] for _, r in others)]),
            **{"with": [dict(r, start=round(s, 3), louder=round(rng.gauss(0, 4), 1)) for s, r in others]},
        )
        total += end


def main():
    p = argparse.ArgumentParser()
    p.add_argument("labels")
    p.add_argument("out")
    p.add_argument("--hours", type=float, required=True)
    p.add_argument("--gaps", required=True)
    p.add_argument("--seed", type=int, default=1)
    a = p.parse_args()
    items = [json.loads(x) for x in open(a.labels, encoding="utf-8")]
    gaps = json.load(open(a.gaps))
    n = 0
    with open(a.out, "w", encoding="utf-8") as f:
        for r in conversations(items, a.hours, gaps, a.seed):
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            n += 1
    print(n, "conversations")


if __name__ == "__main__":
    main()
