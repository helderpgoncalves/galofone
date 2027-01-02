import struct
import tempfile
import unittest
from pathlib import Path

try:
    import numpy as np

    from galofone.tzf import File
except ImportError:
    np = None


def small(path):
    """A file with one weight of each kind."""
    word = lambda s: struct.pack("<H", len(s)) + s.encode()
    f = (
        b"TZF3"
        + struct.pack("<I", 1)
        + word("vocab")
        + struct.pack("<i", 7)
        + struct.pack("<I", 1)
        + word("lang.0")
        + word("pt")
    )
    f += struct.pack("<I", 4)
    for name, shape, kind in (
        ("plain", (3,), None),
        ("eou_head.pos", (2, 6), (4, 6, 1)),
        ("four", (2, 70), (4, 64, 1)),
        ("eight", (3, 5), (8, 5, 0)),
    ):
        f += word(name) + struct.pack("<BB", kind is not None, len(shape)) + struct.pack(f"<{len(shape)}I", *shape)
        f += struct.pack("<BIB", *kind) if kind else b""
        f += b"\0" * (-len(f) % 4)
        if not kind:
            f += b"\0" * 12
            continue
        rows, row = shape[0], shape[1] + -shape[1] % kind[1]
        f += b"\0" * (rows * row * kind[0] // 8)
        f += b"\0" * (-len(f) % 4 + rows * (row // kind[1]) * (2 if kind[2] else 4))
    path.write_bytes(f + b"tokens")


@unittest.skipUnless(np, "needs numpy")
class Tzf(unittest.TestCase):
    def test_what_goes_in_comes_out_as_near_as_the_bits_allow(self):
        rng = np.random.default_rng(0)
        with tempfile.TemporaryDirectory() as d:
            a, b, c = (Path(d) / x for x in ("a.tzf", "b.tzf.gz", "c.tzf"))
            small(a)
            f = File(a)
            new = {n: rng.normal(size=w[0]).astype("f4") for n, w in f.weights.items()}
            f.save(str(b), new)
            g = File(b)
            self.assertTrue(np.array_equal(g.load("plain"), new["plain"]))
            for name, top in (("four", 7), ("eight", 127)):
                gap = np.abs(g.load(name) - new[name]).max()
                self.assertLess(gap, 0.51 * np.abs(new[name]).max() / top)
            self.assertEqual((g.settings, g.words, g.raw[-6:]), ({"vocab": 7}, {"lang.0": "pt"}, b"tokens"))
            g.save(str(c), {n: g.load(n) for n in g.weights})  # nothing new: the same file
            self.assertEqual(c.read_bytes(), g.raw)
            g.save(str(c), {}, (0.1, 0.06))
            h = File(c)
            self.assertEqual((float(h.words["vad_on"]), float(h.words["vad_off"]), h.words["lang.0"]), (0.1, 0.06, "pt"))
            self.assertTrue(all(np.array_equal(h.load(n), g.load(n)) for n in g.weights))

    def test_the_detector_of_the_end_can_be_taken_out(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / "a.tzf", Path(d) / "b.tzf"
            small(a)
            f = File(a)
            new = {n: np.ones(w[0], "f4") for n, w in f.weights.items()}
            f.save(a, new)
            File(a).save(b, {}, end=False)
            g = File(b)
            self.assertEqual(list(g.weights), ["plain", "off_head.pos", "four", "eight"])
            self.assertEqual((g.load("off_head.pos").any(), g.load("four").all(), len(g.raw)), (False, True, len(f.raw)))

    def test_a_weight_of_another_shape_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            small(Path(d) / "a.tzf")
            f = File(Path(d) / "a.tzf")
            with self.assertRaises(ValueError):
                f.store("plain", np.zeros(4))


if __name__ == "__main__":
    unittest.main()
