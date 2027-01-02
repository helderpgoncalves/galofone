"""Put trained weights in the file TinyASR's engine reads: the authors' file with new numbers in it.

python -m galofone.tzf AUTHORS.tzf.gz TRAINED_DIR OUT.tzf.gz [--ear ON OFF] [--no-end]

Every setting, the tokens and the detector of the end of a turn stay as they are. That detector reads the encoder, so it no longer
fits one that has learned more: `--no-end` takes it out, and the engine then ends a sentence by the silence alone. A weight is stored as the authors stored it:
4 bits with a scale for every 64 weights in the encoder, 8 bits with a scale a row elsewhere. A trained weight with no place in
the file stops the export. The layout is the one of TinyASR's `export_tzf2.py` (Apache License 2.0).
"""

import argparse
import gzip
import struct
from pathlib import Path

import numpy as np


class File:
    """A .tzf file: what comes before the weights, the weights, and what comes after."""

    def __init__(self, path):
        raw = Path(path).read_bytes()
        self.raw = raw = gzip.decompress(raw) if raw[:2] == b"\x1f\x8b" else raw
        at = 4

        def take(form):
            nonlocal at
            x = struct.unpack_from("<" + form, raw, at)
            at += struct.calcsize("<" + form)
            return x if len(x) > 1 else x[0]

        def text():
            nonlocal at
            n = take("H")
            at += n
            return raw[at - n : at].decode()

        if raw[:3] != b"TZF" or raw[3:4] not in b"34567":
            raise ValueError(f"{path} is not a model this knows")
        self.settings = {text(): take("i") for _ in range(take("I"))}
        self.words_at = at
        self.words = {text(): text() for _ in range(take("I"))}
        self.weights = {}  # name: (shape, bits, weights a scale, scale type, where the numbers start)
        for _ in range(take("I")):
            name, (kind, dims) = text(), take("BB")
            shape = struct.unpack_from(f"<{dims}I", raw, at)
            at += 4 * dims
            bits, group, half = take("BIB") if kind else (32, 0, 0)
            at += -at % 4
            self.weights[name] = shape, bits, group, half, at
            if not kind:
                at += 4 * int(np.prod(shape))
                continue
            rows, row = self.size(shape, group)
            at += rows * row * bits // 8
            at += -at % 4
            at += rows * (row // group) * (2 if half else 4)

    @staticmethod
    def size(shape, group):
        row = int(np.prod(shape[1:]))
        return shape[0], row + -row % group

    def load(self, name):
        shape, bits, group, half, at = self.weights[name]
        if bits == 32:
            return np.frombuffer(self.raw, "<f4", int(np.prod(shape)), at).reshape(shape)
        rows, row = self.size(shape, group)
        n = rows * row
        if bits == 4:
            two = np.frombuffer(self.raw, np.uint8, n // 2, at)
            codes = np.stack([two & 15, two >> 4], 1).reshape(-1).astype("f4") - 8
        else:
            codes = np.frombuffer(self.raw, np.int8, n, at).astype("f4")
        at += n * bits // 8
        at += -at % 4
        scales = np.frombuffer(self.raw, "<f2" if half else "<f4", rows * (row // group), at).astype("f4")
        x = (codes.reshape(-1, group) * scales[:, None]).reshape(rows, row)
        return x[:, : int(np.prod(shape[1:]))].reshape(shape)

    def store(self, name, x):
        """The bytes of one weight, as `load` reads them."""
        shape, bits, group, half, _ = self.weights[name]
        x = np.asarray(x, "f4")
        if x.shape != tuple(shape):
            raise ValueError(f"{name} is {x.shape}, the file holds {shape}")
        if not np.isfinite(x).all():
            raise ValueError(f"{name} holds a number that is not finite")
        if bits == 32:
            return x.tobytes()
        rows, row = self.size(shape, group)
        x = np.pad(x.reshape(rows, -1), ((0, 0), (0, row - int(np.prod(shape[1:]))))).reshape(-1, group)
        top = 2 ** (bits - 1) - 1
        scales = np.maximum(np.abs(x).max(1) / top, np.float32(1e-12)).astype("<f2" if half else "<f4")
        used = scales.astype("f4")[:, None]
        codes = np.divide(x, used, out=np.zeros_like(x), where=used > 0)
        codes = np.clip(np.rint(codes), -top, top).astype(np.int8).reshape(-1)
        if bits == 4:
            u = (codes + 8).astype(np.uint8)
            codes = u[0::2] | (u[1::2] << 4)
        return codes.tobytes() + b"\0" * (-codes.size % 4) + scales.tobytes()

    def save(self, path, new, ear=None, end=True):
        """`ear`: how sure the speech detector must be to start and to go on listening. Far voices need less than the usual."""
        out = bytearray(self.raw)
        for name, x in new.items():
            data, at = self.store(name, x), self.weights[name][-1]
            out[at : at + len(data)] = data
        if not end:  # under a name the engine does not look for, and blank, so that nothing else in the file moves
            for name in [n for n in self.weights if n.startswith("eou_head.")]:
                data, at = self.store(name, np.zeros(self.weights[name][0])), self.weights[name][-1]
                out[at : at + len(data)] = data
                at = self.raw.index(struct.pack("<H", len(name)) + name.encode(), self.words_at) + 2
                out[at : at + 3] = b"off"
        if ear:
            if "vad_on" in self.words:
                raise ValueError("the file already says how to listen")
            more = [["vad_on", str(ear[0])], ["vad_off", str(ear[1])]]
            size = sum(4 + len(k) + len(v) for k, v in more)
            more[1][1] += "0" * (-size % 4)  # weights start at multiples of 4: what goes in before them must keep that
            for k, v in more:
                word = struct.pack("<H", len(k)) + k.encode() + struct.pack("<H", len(v)) + v.encode()
                out[self.words_at + 4 : self.words_at + 4] = word
            out[self.words_at : self.words_at + 4] = struct.pack("<I", len(self.words) + 2)
            out[:4] = b"TZF7"
        Path(path).write_bytes(gzip.compress(bytes(out), 9, mtime=0) if str(path).endswith(".gz") else out)


class Rounded:
    """The network as the file will hold it, while the full weights keep learning (straight-through)."""

    def __init__(self, model, file):
        self.weights = [(w, *file.weights[n][1:3]) for n, w in model.named_parameters() if file.weights[n][1] < 32]
        self.full = [w.detach().clone() for w, _, _ in self.weights]

    def press(self):
        import torch

        with torch.no_grad():
            for full, (w, bits, group) in zip(self.full, self.weights):
                full.copy_(w)
                x, top = w.reshape(len(w), -1).float(), 2 ** (bits - 1) - 1
                n = x.shape[1]
                x = torch.nn.functional.pad(x, (0, -n % group)).reshape(-1, group)
                s = (x.abs().amax(1, keepdim=True) / top).clamp_min(1e-12)
                s = s.half().float() if bits == 4 else s
                y = (x / s).nan_to_num(0, 0, 0).round().clamp(-top, top) * s
                w.copy_(y.reshape(len(w), -1)[:, :n].reshape(w.shape))

    def release(self):
        import torch

        with torch.no_grad():
            for full, (w, _, _) in zip(self.full, self.weights):
                w.copy_(full)


def main():
    from safetensors.numpy import load_file

    p = argparse.ArgumentParser()
    p.add_argument("authors")
    p.add_argument("trained")
    p.add_argument("out")
    p.add_argument("--ear", type=float, nargs=2)
    p.add_argument("--no-end", action="store_true")
    a = p.parse_args()
    authors, trained, out = a.authors, a.trained, a.out
    file, new = File(authors), load_file(f"{trained}/model.safetensors")
    lost = sorted(set(new) - set(file.weights))
    if lost:
        raise SystemExit(f"trained, but with no place in the file: {lost}")
    file.save(out, new, a.ear, not a.no_end)
    kept = sorted(set(file.weights) - set(new))
    print(f"{len(new)} weights written, {len(kept)} left as they were: {kept}")


if __name__ == "__main__":
    main()
