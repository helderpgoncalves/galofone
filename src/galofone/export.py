"""Put trained weights into the published GGUF, so that everything else in the file stays as its authors made it.

Tensors are paired by value: a GGUF tensor and a checkpoint tensor of the original model are the same if every number is.
python -m galofone.export BASE_DIR BASE.gguf TRAINED_DIR OUT.gguf
"""

import shutil
import sys

import numpy as np
import torch
from gguf import GGMLQuantizationType as Q
from gguf import GGUFReader
from safetensors.torch import load_file


def raw(t):
    """The stored bits of a BF16 GGUF tensor, or None for its other tensors."""
    if t.tensor_type == Q.BF16:
        return np.asarray(t.data).view(np.uint16).reshape(-1)
    if t.tensor_type == Q.F32:
        return np.asarray(t.data).view(np.float32).reshape(-1)


def bits(v, full):
    """The numbers of a checkpoint tensor as the GGUF stores them."""
    return v.float().reshape(-1).numpy() if full else v.to(torch.bfloat16).reshape(-1).view(torch.uint16).numpy()


def main():
    base, gguf, trained, out = sys.argv[1:]
    old, new = (load_file(f"{d}/model.safetensors") for d in (base, trained))
    assert old.keys() == new.keys(), sorted(old.keys() ^ new.keys())[:5]
    shutil.copyfile(gguf, out)
    by = {}
    for k, v in old.items():
        if v.is_floating_point():
            by.setdefault(v.numel(), []).append(k)
    used, alone, changed = set(), [], 0
    for t in GGUFReader(out, "r+").tensors:
        have = raw(t)
        full = t.tensor_type == Q.F32
        hit = (
            next((k for k in by.get(have.size, []) if k not in used and np.array_equal(bits(old[k], full), have)), None)
            if have is not None
            else None
        )
        if not hit:
            alone.append(t.name)
            continue
        used.add(hit)
        w = bits(new[hit], full)
        changed += not np.array_equal(w, have)
        have[:] = w
        t.data.flush() if hasattr(t.data, "flush") else None
    left = [k for k, v in old.items() if k not in used and not torch.equal(v, new[k])]
    print(f"{len(used)} paired, {changed} changed, not in the checkpoint: {alone}, trained but not written: {left}")
    if left:
        raise SystemExit("some trained weights have no place in the file")


if __name__ == "__main__":
    main()
