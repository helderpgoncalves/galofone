"""Talk of several people at once, made from recordings of one person at a time.

python -m galofone.talk LABELS.jsonl OUT.jsonl --hours 150 [--gaps GAPS.json]

People in a conversation start before the other ends, or say a short word while the other goes on. A model that only heard one person
at a time drops one of the two. Here each line is a small conversation of two or three people who take short turns and come back, and
its text has all of them in the order they began, with a mark where the person changes.

GAPS.json holds real moments between turns: seconds from the end of one person to the start of the next, negative when they overlap.
"""

import argparse
import bisect
import collections
import itertools
import json
import random

import numpy as np

from .audio import RATE

CHANGE = "<|spkchange|>"
LONGEST = 28.0
SHORTEST, TURN = 0.8, 2.4  # seconds, and the mean above the shortest: half of 52,013 real turns last up to 2.2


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
    """Small conversations where two or three people take turns and come back, until there are this many hours of them."""
    rng, total, tries, clips = random.Random(seed), 0.0, 0, collections.defaultdict(list)
    for r in items:
        if SHORTEST <= r["duration"] <= 16:
            clips[r["speaker_id"]].append(r)
    clips = {k: sorted(v, key=lambda r: r["duration"]) for k, v in clips.items() if sum(r["duration"] < 6 for r in v) >= 3}
    if len(clips) < 3:
        raise SystemExit("talk needs three people with three recordings under 6 s each")
    length = {k: [r["duration"] for r in v] for k, v in clips.items()}
    people = sorted(clips, key=str)
    weight = [sum(d < 6 for d in length[k]) for k in people]  # who has more short turns to give speaks more often
    while total < hours * 3600 and tries < 100 * len(items) + 1000:
        tries += 1
        here = set()
        while len(here) < (3 if tries % 3 == 0 else 2):
            here.add(rng.choices(people, weight)[0])
        here, full = sorted(here, key=str), rng.uniform(8, LONGEST)
        said, used, last, end, who, own = [], set(), (0.0, 0.0), 0.0, None, {}
        while end < full:
            who = rng.choice([p for p in here if p != who])
            wide = 3 + len(clips[who]) // 10  # not always the same few recordings of that length
            near = bisect.bisect(length[who], SHORTEST + rng.expovariate(1 / TURN))
            r = clips[who][rng.randrange(max(0, near - wide), min(len(clips[who]), near + wide))]
            start = max(moment(rng, last, r["duration"], gaps), own.get(who, 0) + 0.1) if said else 0.0
            if r["ID"] in used or start + r["duration"] > LONGEST:
                break
            said.append((start, r))
            used.add(r["ID"])
            own[who] = start + r["duration"]
            if own[who] > last[1]:
                last = start, own[who]
            end = max(end, own[who])
        if len(said) < 2:
            continue
        said.sort(key=lambda x: x[0])
        text = said[0][1]["text"]
        for (_, a), (_, b) in itertools.pairwise(said):
            text += (CHANGE if a["speaker_id"] != b["speaker_id"] else " ") + b["text"]
        louder = {p: rng.gauss(0, 4) for p in here}  # a person is near or far for the whole conversation
        first = said[0][1]
        yield dict(
            first,
            ID="+".join(r["ID"] for _, r in said),
            duration=end,
            text=text,
            **{
                "with": [
                    dict(r, start=round(s, 3), louder=round(louder[r["speaker_id"]] - louder[first["speaker_id"]], 1))
                    for s, r in said[1:]
                ]
            },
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
