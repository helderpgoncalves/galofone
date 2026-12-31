"""python -m galofone.rooms N OUT.npy: simulated meeting rooms for training."""

import sys
from multiprocessing import Pool

import numpy as np

from .audio import rooms


def some(seed):
    return rooms(50, seed)


if __name__ == "__main__":
    with Pool(6) as p:
        r = sum(p.map(some, range(100, 100 + int(sys.argv[1]) // 50)), [])
    x = np.empty(len(r), object)
    x[:] = r
    np.save(sys.argv[2], x)
    print(len(r), "rooms, median", np.median([len(h) for h in r]) / 16000, "s")
