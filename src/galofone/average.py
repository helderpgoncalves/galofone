"""Mix trained weights with the original ones: keeps old knowledge, smooths the end of training.

python -m galofone.average BASE OUT_PREFIX --share 0.5 0.7 1.0 -- STEP_DIR [STEP_DIR ...]
"""

import argparse
import os
import shutil

import torch
from safetensors.torch import load_file, save_file


def main():
    p = argparse.ArgumentParser()
    p.add_argument("base")
    p.add_argument("out")
    p.add_argument("steps", nargs="+")
    p.add_argument("--share", type=float, nargs="+", default=[1.0], help="weight of the training against the original")
    a = p.parse_args()
    base = load_file(f"{a.base}/model.safetensors")
    mean = {k: v.double() if v.is_floating_point() else v for k, v in load_file(f"{a.steps[0]}/model.safetensors").items()}
    for d in a.steps[1:]:
        for k, v in load_file(f"{d}/model.safetensors").items():
            if v.is_floating_point():
                mean[k] += v.double()
    for s in a.share:
        out = f"{a.out}-{s:g}"
        shutil.copytree(a.steps[0], out, ignore=shutil.ignore_patterns("model.safetensors"), dirs_exist_ok=True)
        w = {
            k: ((1 - s) * v.double() + s * mean[k] / len(a.steps)).to(torch.bfloat16) if v.is_floating_point() else v
            for k, v in base.items()
        }
        save_file(w, f"{out}/model.safetensors", metadata={"format": "pt"})
        print(out, os.path.getsize(f"{out}/model.safetensors"))


if __name__ == "__main__":
    main()
