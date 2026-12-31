"""Why does training hurt? Loss on speech kept aside, by learning rate and by what is allowed to move."""

import copy
import json
import random
import sys

import numpy as np
import torch
from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor

from .train import Collate, Speech, groups

init, chosen, rooms = sys.argv[1:4]
torch.cuda.set_per_process_memory_fraction(0.3)
items = [json.loads(x) for x in open(chosen)]
random.seed(3)
random.shuffle(items)
P = AutoProcessor.from_pretrained(init)
R = list(np.load(rooms, allow_pickle=True))
data, make = Speech(items, R, [], 0.5), Collate(P)
clean, far = Speech(items, R, [], 1.1), Speech(items, R, [], -1)
held = {
    k: [make([d[(i, 7 + i)] for i in range(a, a + 12)]) for a in range(0, 96, 12)] for k, d in (("clean", clean), ("far", far))
}
train = [make([data[(i, i)] for i in range(a, a + 12)]) for a in range(200, 200 + 12 * 60, 12)]
base = AutoModelForSpeechSeq2Seq.from_pretrained(init, dtype=torch.float32).to("cuda")
print(
    "attention",
    base.config._attn_implementation,
    "dropout",
    {m.p for m in base.modules() if isinstance(m, torch.nn.Dropout)},
    flush=True,
)
gpu = lambda x: {k: v.to("cuda") for k, v in x.items()}


def loss(m, x):
    with torch.autocast("cuda", torch.bfloat16):
        return m(**gpu(x)).loss


def look(m):
    m.eval()
    with torch.no_grad():
        return {k: round(float(np.mean([loss(m, x).item() for x in v])), 4) for k, v in held.items()}


print("start", look(base), flush=True)
base.zero_grad()
loss(base, train[0]).backward()
g = {}
for n, w in base.named_parameters():
    if w.grad is not None:
        g[n] = w.grad.norm().item()
print("largest gradients", [(n, round(v, 2)) for n, v in sorted(g.items(), key=lambda x: -x[1])[:12]], flush=True)
print("no gradient", sorted({n.split(".")[1] for n, w in base.named_parameters() if w.grad is None}), flush=True)
base.zero_grad(set_to_none=True)
for step in map(float, sys.argv[4:]):
    m = copy.deepcopy(base)
    parts = groups(m, step)
    ws = [w for g in parts for w in g["params"]]
    opt, seen = torch.optim.AdamW(parts, weight_decay=0.01, betas=(0.9, 0.98), fused=True), []
    first = [q["lr"] for q in opt.param_groups]
    for i, x in enumerate(train):
        for q, lr in zip(opt.param_groups, first):
            q["lr"] = lr * min(1, (i + 1) / 20)
        now = loss(m, x)
        now.backward()
        torch.nn.utils.clip_grad_norm_(ws, 1.0)
        opt.step()
        opt.zero_grad(set_to_none=True)
        seen.append(now.item())
    print(
        "step",
        step,
        len(parts),
        "groups train",
        round(np.mean(seen[:20]), 4),
        round(np.mean(seen[-20:]), 4),
        "held",
        look(m),
        flush=True,
    )
    del m, opt, ws
print("DONE")
