"""Write the training speech to disk for trainers that read files: each utterance once clean and once across a room.

python -m galofone.render CHOSEN.jsonl OUT_DIR --rooms rooms.npy --sounds sounds.txt
"""

import argparse
import json
import os
from multiprocessing import Pool

import numpy as np
import soundfile as sf

from .audio import RATE, Reader, across


def start(rooms, sounds, out):
    global room, sound, folder, read
    room, sound, folder, read = np.load(rooms, allow_pickle=True), open(sounds).read().split(), out, Reader()


def some(job):
    lines = []
    for i, r in job:
        rng, y = np.random.default_rng(i), read(r)
        for k, z in (("clean", y), ("far", across(y, room, sound, rng))):
            f = f"{folder}/{k}/{i // 1000:04d}/{i:07d}.flac"
            os.makedirs(os.path.dirname(f), exist_ok=True)
            sf.write(f, z.clip(-1, 1), RATE)
            lines.append(json.dumps(dict(id=f"{k}-{i}", audio=f, text=r["text"], duration=len(z) / RATE), ensure_ascii=False))
    return lines


def main():
    p = argparse.ArgumentParser()
    (
        p.add_argument("chosen"),
        p.add_argument("out"),
        p.add_argument("--rooms", required=True),
        p.add_argument("--sounds", required=True),
    )
    a = p.parse_args()
    items = sorted(enumerate(map(json.loads, open(a.chosen))), key=lambda x: (x[1]["file"], x[1]["at"]))
    jobs = [items[i : i + 60] for i in range(0, len(items), 60)]
    with Pool(8, start, (a.rooms, a.sounds, os.path.abspath(a.out))) as pool, open(f"{a.out}.jsonl", "w") as out:
        for n, lines in enumerate(pool.imap_unordered(some, jobs)):
            out.write("\n".join(lines) + "\n")
            if n % 50 == 0:
                print(n, "/", len(jobs), flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
