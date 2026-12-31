"""Read the corpus and make close speech sound as if heard from across a table."""

import glob

import numpy as np
import pyarrow.parquet as pq
import soundfile as sf

RATE = 16000
COLUMNS = ["ID", "speaker_id", "duration", "wrd", "transcription", "cer", "date"]


def rows(root, split):
    """Metadata of a split: every row knows its file and place, the audio stays on disk."""
    out = []
    for f in sorted(glob.glob(f"{root}/{split}-*.parquet")):
        out += [dict(r, file=f, at=i) for i, r in enumerate(pq.read_table(f, columns=COLUMNS).to_pylist())]
    return out


class Reader:
    """The audio of one utterance, straight from the files that galofone.pack wrote."""

    def __init__(self):
        self.open = {}

    def __call__(self, r):
        f = r["file"]
        if f not in self.open:
            self.open[f] = np.memmap(f + ".pcm", np.int16, "r"), np.load(f + ".npy")
        pcm, at = self.open[f]
        return pcm[at[r["at"]] : at[r["at"] + 1]].astype("float32") / 32768


def rooms(n, seed):
    """Impulse responses of n random meeting rooms, a computer on the table and people 0.6 to 4 m away."""
    import pyroomacoustics as pra

    rng, out = np.random.default_rng(seed), []
    while len(out) < n:
        size = rng.uniform([3, 3, 2.4], [9, 7, 3.4])
        try:
            e, order = pra.inverse_sabine(rng.uniform(0.2, 0.9), size)
        except ValueError:
            continue  # this room cannot be that dry
        mic = np.array([size[0] * rng.uniform(0.35, 0.65), size[1] * rng.uniform(0.35, 0.65), rng.uniform(0.72, 0.85)])
        a, d = rng.uniform(0, 2 * np.pi), rng.uniform(0.6, 4)
        at = mic + [d * np.cos(a), d * np.sin(a), rng.uniform(0.3, 0.8)]
        if not (np.all(at > 0.2) and np.all(at < size - 0.2)):
            continue
        r = pra.ShoeBox(size, fs=RATE, materials=pra.Material(e), max_order=min(order, 30))
        r.add_source(at)
        r.add_microphone(mic)
        r.compute_rir()
        h = r.rir[0][0].astype("float32")
        out.append(h[max(int(np.abs(h).argmax()) - 40, 0) :] / np.sqrt((h**2).sum()))
    return out


def noise(n, rng):
    """Steady noise of a room: anything between a fan (steep) and a hiss (flat)."""
    f = np.maximum(np.fft.rfftfreq(n, 1 / RATE), 50)
    x = np.fft.irfft(np.fft.rfft(rng.normal(size=n)) / f ** rng.uniform(0, 1), n)
    return (x / np.sqrt((x**2).mean())).astype("float32")


def far(y, room, snr, rng):
    from scipy.signal import fftconvolve

    z = fftconvolve(y, room)[: len(y)].astype("float32")
    z += noise(len(z), rng) * np.sqrt((z**2).mean() + 1e-10) * 10 ** (-snr / 20)
    return z * 10 ** rng.uniform(-1.5, 0) * 0.5 / max(np.abs(z).max(), 1e-5)


def across(y, room, sounds, rng):
    """The same speech from across a random room, mostly with something else making noise in it."""
    if sounds and rng.random() < 0.8:
        s = sf.read(sounds[rng.integers(len(sounds))], dtype="float32", always_2d=True)[0][:, 0]
        s = s / np.sqrt((s**2).mean() + 1e-9)  # as loud as it is while it sounds, however short
        if len(s) > RATE:
            s = np.resize(np.roll(s, -rng.integers(len(s))), len(y))
        else:  # a short sound happens once, somewhere
            s = np.pad(s, (rng.integers(max(len(y) - len(s), 1)), 0))[: len(y)]
            s = np.pad(s, (0, len(y) - len(s)))
        y = y + s * np.sqrt((y**2).mean()) * 10 ** (-rng.uniform(0, 25) / 20)
    return far(y, room[rng.integers(len(room))], rng.uniform(0, 25), rng)
