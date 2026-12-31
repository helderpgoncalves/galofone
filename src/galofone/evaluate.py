"""Word error rate of a checkpoint on fixed sets. The sets never enter training.

python -m galofone.evaluate MODEL SET.json [SET.json ...] --out DIR
A set is a list of {"wav", "ref", "voice"}.
"""

import argparse
import json
import os
import time

import soundfile as sf
import torch
from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor

from .score import score


@torch.inference_mode()
def transcribe(model, processor, wavs, batch=24, mode="verbatim"):
    order, out = sorted(range(len(wavs)), key=lambda i: len(wavs[i])), [None] * len(wavs)
    for a in range(0, len(order), batch):
        ix = order[a : a + batch]
        x = processor.apply_transcription_request([wavs[i] for i in ix], language="pt", transcript_mode=mode).to(
            model.device, dtype=model.dtype
        )
        y = model.generate(**x, max_new_tokens=440)
        for i, t in zip(ix, processor.decode(y, skip_special_tokens=True, audio_chunk_index=x["audio_chunk_index"])):
            out[i] = t
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("model")
    p.add_argument("sets", nargs="+")
    p.add_argument("--out", required=True)
    p.add_argument("--mode", default="verbatim")
    a = p.parse_args()
    processor = AutoProcessor.from_pretrained(a.model)
    model = AutoModelForSpeechSeq2Seq.from_pretrained(a.model, dtype=torch.bfloat16).to("cuda").eval()
    os.makedirs(a.out, exist_ok=True)
    for s in a.sets:
        items = json.load(open(s))
        wavs = [sf.read(x["wav"], dtype="float32")[0] for x in items]
        t = time.time()
        hyps = transcribe(model, processor, wavs, mode=a.mode)
        name = os.path.basename(s)[:-5]
        r = dict(
            set=name,
            model=a.model,
            mode=a.mode,
            speed=round(sum(map(len, wavs)) / 16000 / (time.time() - t)),
            **score(items, hyps),
        )
        json.dump(dict(r, hyps=hyps), open(f"{a.out}/{name}.json", "w"), ensure_ascii=False)
        print(json.dumps(r), flush=True)


if __name__ == "__main__":
    main()
