"""Write down what was really said: the gazette edits speech, so the large model listens again.

python -m galofone.label MODEL SPLIT OUT.jsonl [--share i/n]
Restartable: utterances already in OUT are skipped.
"""

import argparse
import json
import os
import random
import time

import jiwer
import torch
from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor

from .audio import Reader, rows
from .evaluate import transcribe
from .text import looped, norm


def main():
    p = argparse.ArgumentParser()
    p.add_argument("model"), p.add_argument("split"), p.add_argument("out")
    (
        p.add_argument("--data", required=True),
        p.add_argument("--share", default="0/1"),
        p.add_argument("--batch", type=int, default=32),
    )
    p.add_argument("--limit", type=int, default=0)
    a = p.parse_args()
    i, n = map(int, a.share.split("/"))
    done = {json.loads(x)["ID"] for x in open(a.out)} if os.path.exists(a.out) else set()
    todo = [r for r in rows(a.data, a.split)[i::n] if r["ID"] not in done and 1 <= r["duration"] <= 30.5]
    # whole blocks in random order: whatever is done so far is a fair sample, and reading stays quick
    random.seed(0)
    lot = {k: random.random() for k in sorted({(r["file"], r["at"] // 90) for r in todo})}
    todo = sorted(todo, key=lambda r: (lot[r["file"], r["at"] // 90], r["at"]))[: a.limit or None]
    processor = AutoProcessor.from_pretrained(a.model)
    model = AutoModelForSpeechSeq2Seq.from_pretrained(a.model, dtype=torch.bfloat16).to("cuda").eval()
    read, t, sec = Reader(), time.time(), 0
    with open(a.out, "a") as out:
        for b in range(0, len(todo), a.batch):
            part = todo[b : b + a.batch]
            for r, h in zip(part, transcribe(model, processor, [read(r) for r in part], a.batch)):
                x, auto, gazette = norm(h), norm(r["transcription"] or ""), norm(r["wrd"] or "")
                r = dict(r, text=h, looped=looped(x), date=str(r["date"]))
                # two independent listeners, then the edited record
                r["to_auto"] = round(jiwer.wer(auto, x), 4) if auto else None
                r["to_gazette"] = round(jiwer.wer(gazette, x), 4) if gazette else None
                out.write(json.dumps(r, ensure_ascii=False) + "\n")
            out.flush()
            sec += sum(r["duration"] for r in part)
            if b // a.batch % 20 == 0:
                print(f"{b + len(part)}/{len(todo)} {sec / 3600:.1f} h, {sec / (time.time() - t):.0f}x", flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
