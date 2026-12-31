"""Build the parliament test sets once: voices never heard in training, real measured rooms, fixed noise.

References come from the gazette where it already matches the older recogniser, never from the model being taught.
"""

import argparse
import collections
import json
import os
import random

import numpy as np
import soundfile as sf

from .audio import RATE, Reader, far, rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", required=True)
    p.add_argument("--split", required=True)
    p.add_argument("--rooms", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--n", type=int, default=240)
    a = p.parse_args()
    rng, pick, read = np.random.default_rng(5), [], Reader()
    good = [r for r in rows(a.data, a.split) if r["cer"] is not None and r["cer"] <= 0.03 and 4 <= r["duration"] <= 25]
    by = collections.defaultdict(list)
    for r in good:
        by[r["speaker_id"]].append(r)
    random.seed(5)
    for v in by.values():
        random.shuffle(v)
    while len(pick) < a.n and any(by.values()):  # voices in turn
        pick += [v.pop() for v in by.values() if v]
    room = open(a.rooms).read().split()
    out = {"clean": [], "far": []}
    for i, r in enumerate(pick[: a.n]):
        y, h = read(r), sf.read(room[i % len(room)], dtype="float32", always_2d=True)[0][:, 0]
        h = h[max(int(np.abs(h).argmax()) - 40, 0) :][: RATE * 2]
        for k, z in (("clean", y), ("far", far(y, h / np.sqrt((h**2).sum()), [0, 5, 10][i % 3], rng))):
            f = f"{a.out}/{a.split}-{k}/{i:03d}.wav"
            os.makedirs(os.path.dirname(f), exist_ok=True)
            sf.write(f, z, RATE)
            out[k].append(dict(wav=f, ref=r["wrd"], voice=str(r["speaker_id"])))
    for k, v in out.items():
        json.dump(v, open(f"{a.out}/{a.split}-{k}.json", "w"), ensure_ascii=False)
    print(len(out["far"]), "utterances", len({x["voice"] for x in out["far"]}), "voices")


if __name__ == "__main__":
    main()
