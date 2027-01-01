"""Fine-tune Pintainho, the small model for live text, on European Portuguese.

python -m galofone.train_small --init DIR --train LABELS.jsonl --out DIR --sets SET.json... --rooms ROOMS.npy
DIR holds model.safetensors and tokens.json. Same speech and rooms as Galo; stopped, it goes on from where it was.
"""

import argparse
import copy
import json
import math
import os
import random
import shutil
import time

import numpy as np
import soundfile as sf
import torch
from safetensors.torch import load_file, save_file
from torch.utils.data import DataLoader

from .audio import RATE
from .score import score
from .train import Batches, Speech, groups
from .tzf import File, Rounded
from .zipformer import Pieces, Pintainho

QUIET = int(0.8 * RATE)  # the engine adds this after speech: the last word is written once it has been followed by something


def level(waves, quiet):
    """One length for all: speech, then the faint noise of a microphone that hears nobody."""
    out = np.random.default_rng(len(waves[0])).normal(0, 1e-4, (len(waves), max(map(len, waves)) + quiet)).astype("float32")
    for i, y in enumerate(waves):
        out[i, : len(y)] = y
    return torch.from_numpy(out)


class Collate:
    def __init__(self, pieces):
        self.pieces = pieces

    def __call__(self, batch):
        torch.set_num_threads(1)
        return level([y for y, _ in batch], random.randint(QUIET // 4, QUIET)), [self.pieces.encode(t) for _, t in batch]


def transcribe(model, pieces, waves, batch=24):
    order, out = sorted(range(len(waves)), key=lambda i: len(waves[i])), [""] * len(waves)
    device = model.allowed.device
    for a in range(0, len(order), batch):
        ix = order[a : a + batch]
        with torch.inference_mode(), torch.autocast(device.type, torch.bfloat16, enabled=device.type == "cuda"):
            with torch.autocast(device.type, enabled=False):
                f = model.sound(level([waves[i] for i in ix], QUIET).to(device))
            for i, t in zip(ix, model.write(f)):
                out[i] = pieces.decode(t)
    return out


def hide(f):
    """Cover stretches of time and pitch, the usual SpecAugment."""
    f, blank = f.clone(), f.mean()
    for x in f:
        for _ in range(2):
            w = random.randint(0, 27)
            s = random.randint(0, 80 - w)
            x[:, s : s + w] = blank
        for _ in range(len(x) // 300 + 1):
            w = random.randint(0, 40)
            s = random.randint(0, max(len(x) - w, 0))
            x[s : s + w] = blank
    return f


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--init", required=True)
    p.add_argument("--train", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--sets", nargs="+", required=True)
    p.add_argument("--rooms", required=True)
    p.add_argument("--sounds", default="")
    p.add_argument("--step-size", type=float, default=1e-3)
    p.add_argument("--steps", type=int, default=6000)
    p.add_argument("--warmup", type=int, default=300)
    p.add_argument("--seconds", type=float, default=360)
    p.add_argument("--accumulate", type=int, default=2)
    p.add_argument("--clean", type=float, default=0.5)
    p.add_argument("--every", type=int, default=500)
    p.add_argument("--memory", type=float, default=0.33)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--file", help="learn with the weights rounded as this .tzf file of the engine stores them")
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)
    torch.manual_seed(a.seed)
    random.seed(a.seed)
    torch.cuda.set_per_process_memory_fraction(a.memory)
    items = [json.loads(x) for x in open(a.train)]
    room = list(np.load(a.rooms, allow_pickle=True))
    sounds = open(a.sounds).read().split() if a.sounds else []
    print(len(items), "utterances", round(sum(r["duration"] for r in items) / 3600, 1), "h", flush=True)
    pieces = Pieces(json.load(open(f"{a.init}/tokens.json")))
    model = Pintainho()
    model.load_state_dict(load_file(f"{a.init}/model.safetensors"))
    model.to("cuda")
    held = {os.path.basename(s)[:-5]: json.load(open(s)) for s in a.sets}
    waves = {k: [sf.read(x["wav"], dtype="float32")[0] for x in v] for k, v in held.items()}

    rounded = Rounded(model, File(a.file)) if a.file else None

    def test(step):
        if rounded:
            rounded.press()
        hyps = {k: transcribe(model, pieces, waves[k]) for k in held}
        if rounded:
            rounded.release()
        r = {k: score(v, hyps[k]) for k, v in held.items()}
        print("TEST", json.dumps(dict(step=step, **{k: x["wer"] for k, x in r.items()})), flush=True)
        return hyps

    parts = groups(model, a.step_size)
    weights = [w for g in parts for w in g["params"]]
    opt = torch.optim.AdamW(parts, weight_decay=0.01, betas=(0.9, 0.98), fused=True)
    rate = torch.optim.lr_scheduler.LambdaLR(
        opt, lambda s: min(1, (s + 1) / a.warmup) * (0.05 + 0.95 * 0.5 * (1 + math.cos(math.pi * min(1, s / a.steps))))
    )
    keep, first = f"{a.out}/state.pt", 1
    if os.path.exists(keep):
        old = torch.load(keep, map_location="cuda", weights_only=True)
        model.load_state_dict(old["model"])
        opt.load_state_dict(old["opt"])
        rate.load_state_dict(old["rate"])
        first = old["step"] + 1
        del old
        print("RESUMED at", first, flush=True)
    else:
        test(0)
    data = iter(
        DataLoader(
            Speech(items, room, sounds, a.clean),
            batch_sampler=Batches(items, a.seconds, a.seed * 1000 + first),
            collate_fn=Collate(pieces),
            num_workers=6,
            prefetch_factor=4,
            multiprocessing_context="spawn",
        )
    )
    t, total, sec = time.time(), 0.0, 0.0
    for step in range(first, a.steps + 1):
        if rounded:
            rounded.press()
        for _ in range(a.accumulate):
            x, texts = next(data)
            f = hide(model.sound(x.to("cuda", non_blocking=True)))
            with torch.autocast("cuda", torch.bfloat16):
                loss = model.loss(f, texts) / a.accumulate
            loss.backward()
            total += loss.item()
            sec += x.numel() / RATE
        if rounded:
            rounded.release()
        norm = torch.nn.utils.clip_grad_norm_(weights, 1.0)
        if not math.isfinite(norm):
            raise SystemExit(f"broken at step {step}")
        opt.step()
        rate.step()
        opt.zero_grad(set_to_none=True)
        if step % 50 == 0:
            print(
                f"{step} loss {total / 50:.3f} grad {norm:.2f} {sec / (time.time() - t):.0f}x {torch.cuda.max_memory_allocated() / 2**30:.0f} GB",
                flush=True,
            )
            total = 0.0
        if step % a.every == 0 or step == a.steps:
            hyps, to = test(step), f"{a.out}/{step}"
            os.makedirs(to, exist_ok=True)
            save_file({k: v.contiguous() for k, v in copy.deepcopy(model.state_dict()).items()}, f"{to}/model.safetensors")
            shutil.copy(f"{a.init}/tokens.json", to)
            json.dump(hyps, open(f"{to}/hyps.json", "w"), ensure_ascii=False)
        if step % 100 == 0 or step == a.steps:
            state = dict(model=model.state_dict(), opt=opt.state_dict(), rate=rate.state_dict(), step=step)
            torch.save(state, keep + ".new")
            os.replace(keep + ".new", keep)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
