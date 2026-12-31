"""python -m galofone.pack DATA_DIR: unpack the audio beside each parquet file, so that training can jump to any utterance."""

import glob
import io
import os
import sys
from multiprocessing import Pool

import numpy as np
import pyarrow.parquet as pq
import soundfile as sf


def one(f):
    if os.path.exists(f + ".npy"):
        return 0
    at = [0]
    with open(f + ".pcm", "wb") as out:
        for b in pq.ParquetFile(f).iter_batches(32, columns=["wav"]):
            for x in b.column(0):
                y, rate = sf.read(io.BytesIO(x.as_py()["bytes"]), dtype="int16", always_2d=True)
                assert rate == 16000 and y.shape[1] == 1, (f, rate, y.shape)
                out.write(y.tobytes())
                at.append(at[-1] + len(y))
    np.save(f + ".npy", np.array(at))  # last: its presence means the file is whole
    return at[-1] / 16000 / 3600


if __name__ == "__main__":
    with Pool(6) as p:
        for n, h in enumerate(p.imap_unordered(one, sorted(glob.glob(f"{sys.argv[1]}/*.parquet")))):
            print(n + 1, round(h, 1), flush=True)
    print("DONE")
