"""Fine-tune the small model on far-field European Portuguese.

Half of the audio stays clean, half is heard from across a room; the text is always what was said.
Stops by itself when the held-out sets stop improving.
"""

import argparse
import copy
import json
import math
import os
import random
import time

import numpy as np
import soundfile as sf
import torch
from torch.utils.data import DataLoader, Dataset, Sampler
from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor

from .audio import RATE, Reader, across, noise
from .evaluate import transcribe
from .score import score
from .squeeze import Squeezed, divergence, megabytes, plan
from .talk import CHANGE, hear

PROMPT = "<|startofcontext|><|startoftranscript|><|pnc|><|verbatim|><|pt|>"


class Speech(Dataset):
    def __init__(self, items, room, sounds, clean):
        self.items, self.room, self.sounds, self.clean, self.read = items, room, sounds, clean, None

    def __len__(self):
        return len(self.items)

    def __getitem__(self, key):
        i, seed = key
        rng, self.read = np.random.default_rng(seed), self.read or Reader()
        r = self.items[i]
        y, text = hear(self.read, r)[: 30 * RATE], r["text"]  # the model splits anything longer
        if rng.random() < 0.01:  # a room with nobody talking must give no text, and no longer than the speech it replaces:
            # everything in a batch is stretched to the longest, and short speech comes a hundred at a time
            y, text = noise(min(int(rng.uniform(2, 12) * RATE), max(len(y), RATE)), rng) * 10 ** rng.uniform(-3, -1.3), ""
        elif rng.random() > self.clean:
            y = across(y, self.room, self.sounds, rng)
        else:
            y = y * 10 ** rng.uniform(-1, 0.1)
        return y.astype("float32"), text


def groups(model, step):
    """Each weight moves in proportion to its own size.

    This model keeps some of its weights around 0.002 and others around 0.15: one learning rate for all of them
    either ruins the first or leaves the second still. `step` is the typical relative change of an update.
    """
    by = {}
    for n, w in model.named_parameters():
        w.requires_grad = (
            not n.startswith("alignment") and "alignment_head" not in n and "word_" not in n
        )  # the timing heads stay
        if w.requires_grad:
            by.setdefault(round(math.log2(w.detach().float().pow(2).mean().sqrt().item() + 1e-12)), []).append(w)
    return [dict(params=ws, lr=step * 2.0**k) for k, ws in sorted(by.items())]


class Collate:
    def __init__(self, processor):
        self.processor = processor
        self.change = processor.tokenizer.convert_tokens_to_ids(CHANGE)

    def __call__(self, batch):
        torch.set_num_threads(1)
        x = self.processor(
            audio=[y for y, _ in batch], text=[PROMPT + t + "<|endoftext|>" for _, t in batch], output_labels=True
        )
        x.pop("audio_chunk_index", None)
        # The processor asks for no special word but the last, and so never for the mark between two people: a model taught
        # that way stops after the first of them. Each label is the word after the one that goes in.
        x["labels"][:, :-1][x["decoder_input_ids"][:, 1:] == self.change] = self.change
        if int((x["labels"] == self.change).sum()) != sum(t.count(CHANGE) for _, t in batch):
            raise ValueError("a mark between two people is missing from what the model is asked to write")
        return dict(x)


class Batches(Sampler):
    """Batches of similar length and equal total duration, different in every pass."""

    def __init__(self, items, seconds, seed):
        self.items, self.seconds, self.seed = items, seconds, seed

    def __iter__(self):
        rng, n = random.Random(self.seed), 0
        while True:
            order = list(range(len(self.items)))
            rng.shuffle(order)
            for a in range(0, len(order), 4000):
                pool = sorted(order[a : a + 4000], key=lambda i: self.items[i]["duration"] + rng.random())
                out, now = [], []
                for i in pool:
                    if now and self.items[i]["duration"] * (len(now) + 1) > self.seconds:
                        out.append(now)
                        now = []
                    now.append(i)
                out.append(now)
                rng.shuffle(out)
                for b in out:
                    yield [(i, (n := n + 1) + self.seed * 10**6) for i in b]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--init", required=True)
    p.add_argument("--train", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--sets", nargs="+", required=True)
    p.add_argument("--rooms", required=True)
    p.add_argument("--sounds", default="")
    p.add_argument("--step-size", type=float, default=1e-4)
    p.add_argument("--steps", type=int, default=6000)
    p.add_argument("--warmup", type=int, default=300)
    p.add_argument("--seconds", type=float, default=480)
    p.add_argument("--accumulate", type=int, default=2)
    p.add_argument("--clean", type=float, default=0.5)
    p.add_argument("--every", type=int, default=500)
    p.add_argument("--patience", type=int, default=4)
    p.add_argument("--memory", type=float, default=0.33)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--squeeze", type=float, default=0, help="learn to fit in this many megabytes, following --init")
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)
    torch.manual_seed(a.seed)
    random.seed(a.seed)
    torch.cuda.set_per_process_memory_fraction(a.memory)
    items = [json.loads(x) for x in open(a.train)]
    room = [h for h in np.load(a.rooms, allow_pickle=True)]
    sounds = open(a.sounds).read().split() if a.sounds else []
    print(
        len(items),
        "utterances",
        round(sum(r["duration"] for r in items) / 3600, 1),
        "h",
        len(room),
        "rooms",
        len(sounds),
        "sounds",
        flush=True,
    )
    processor = AutoProcessor.from_pretrained(a.init)
    # full precision weights, half precision arithmetic
    model = AutoModelForSpeechSeq2Seq.from_pretrained(a.init, dtype=torch.float32).to("cuda")
    held = {os.path.basename(s)[:-5]: json.load(open(s)) for s in a.sets}
    waves = {k: [sf.read(x["wav"], dtype="float32")[0] for x in v] for k, v in held.items()}

    def test(step):
        half = copy.deepcopy(model).to(torch.bfloat16).eval()
        r = {k: score(v, transcribe(half, processor, waves[k])) for k, v in held.items()}
        del half
        torch.cuda.empty_cache()
        print(
            "TEST",
            json.dumps(
                dict(
                    step=step,
                    mean=round(sum(x["wer"] for x in r.values()) / len(r), 3),
                    **{k: x["wer"] for k, x in r.items()},
                    extra={k: x["extra"] for k, x in r.items()},
                )
            ),
            flush=True,
        )
        return sum(x["wer"] for x in r.values()) / len(r)

    small = teacher = None
    if a.squeeze:
        teacher = copy.deepcopy(model).to(torch.bfloat16).eval().requires_grad_(False)
        path = f"{a.out}/bits.json"
        if not os.path.exists(path):  # judged on training speech: the development sets only choose checkpoints
            some = random.Random(a.seed).sample(items, 48)
            ears = Speech(some, room, sounds, a.clean)
            x = [Collate(processor)([ears[i, i] for i in range(b, b + 16)]) for b in (0, 16, 32)]
            x = [{k: v.to("cuda", torch.bfloat16 if v.is_floating_point() else None) for k, v in y.items()} for y in x]
            bits, harm = plan(copy.deepcopy(teacher), x, a.squeeze)
            json.dump(dict(bits=bits, harm=harm), open(path, "w"), indent=1)
        small = Squeezed(model, json.load(open(path))["bits"])
        low = sum(b == 2 for b in small.bits.values())
        print(f"{megabytes(model, small.bits):.1f} MB, {low} of {len(small.bits)} matrices at 2 bits", flush=True)

    parts = groups(model, a.step_size)
    weights = [w for g in parts for w in g["params"]]
    opt = torch.optim.AdamW(parts, weight_decay=0.01, betas=(0.9, 0.98), fused=True)
    rate = torch.optim.lr_scheduler.LambdaLR(
        opt, lambda s: min(1, (s + 1) / a.warmup) * (0.05 + 0.95 * 0.5 * (1 + math.cos(math.pi * min(1, s / a.steps))))
    )
    keep, first = f"{a.out}/state.pt", 1
    if os.path.exists(keep):  # stopped to give way to others: go on from there
        old = torch.load(keep, map_location="cuda", weights_only=True)
        model.load_state_dict(old["model"])
        opt.load_state_dict(old["opt"])
        rate.load_state_dict(old["rate"])
        first, best, bad = old["step"] + 1, old["best"], old["bad"]
        if small:
            small.tables = old["tables"]
            small.press()
        del old
        print("RESUMED at", first, flush=True)
    else:
        if small:
            small.press()
        best, bad = test(0), 0
    # a resumed run draws other speech, instead of hearing the beginning again
    data = iter(
        DataLoader(
            Speech(items, room, sounds, a.clean),
            batch_sampler=Batches(items, a.seconds, a.seed * 1000 + first),
            collate_fn=Collate(processor),
            num_workers=6,
            prefetch_factor=4,
            multiprocessing_context="spawn",
        )
    )  # a forked reader hangs once the GPU is in use
    t, total, sec = time.time(), 0.0, 0.0
    for step in range(first, a.steps + 1):
        model.train()
        for m in model.modules():
            if isinstance(m, torch.nn.BatchNorm1d):
                m.eval()  # keep the statistics learned from far more speech
        for _ in range(a.accumulate):
            x = {k: v.to("cuda", non_blocking=True) for k, v in next(data).items()}
            f = x["input_features"]  # hide stretches of time and pitch, the usual SpecAugment
            for b in range(len(f)):
                for _ in range(2):
                    w, s = random.randint(0, 27), random.randint(0, f.shape[-1] - 28)
                    f[b, :, s : s + w] = 0
                for _ in range(4):
                    w, s = random.randint(0, 30), random.randint(0, max(f.shape[1] - 31, 0))
                    f[b, s : s + w] = 0
            with torch.autocast("cuda", torch.bfloat16):
                y = model(**x)
                loss = y.loss
                if small:
                    with torch.no_grad():
                        sure = teacher(**x).logits
                    loss = loss + divergence(y.logits, sure, x["labels"])
                loss = loss / a.accumulate
            loss.backward()
            total += loss.item()
            sec += x["attention_mask"].sum().item() / 100
        norm = torch.nn.utils.clip_grad_norm_(weights, 1.0)
        if not math.isfinite(norm):
            raise SystemExit(f"broken at step {step}")
        if small:  # the update is for the full weights, the next step runs on the squeezed ones
            small.release()
        opt.step()
        rate.step()
        opt.zero_grad(set_to_none=True)
        if small:
            small.press()
        if step % 50 == 0:
            print(
                f"{step} loss {total / 50:.3f} grad {norm:.2f} rate {rate.get_last_lr()[0] / parts[0]['initial_lr']:.2f} {sec / (time.time() - t):.0f}x {torch.cuda.max_memory_allocated() / 2**30:.0f} GB",
                flush=True,
            )
            total = 0.0
        if step % a.every == 0 or step == a.steps:
            now = test(step)
            copy.deepcopy(model).to(torch.bfloat16).save_pretrained(f"{a.out}/{step}")
            processor.save_pretrained(f"{a.out}/{step}")
            best, bad = (now, 0) if now < best else (best, bad + 1)
        if step % 100 == 0 or step % a.every == 0:
            if small:
                small.release()
            torch.save(
                dict(
                    tables=small.tables if small else {},
                    model=model.state_dict(),
                    opt=opt.state_dict(),
                    rate=rate.state_dict(),
                    step=step,
                    best=best,
                    bad=bad,
                ),
                keep + ".new",
            )
            os.replace(keep + ".new", keep)
            if small:
                small.press()
            if bad >= a.patience:
                print("STOPPED: no longer improving", flush=True)
                break
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
