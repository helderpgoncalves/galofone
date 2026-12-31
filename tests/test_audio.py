import tempfile
import unittest

try:
    import numpy as np
    import soundfile as sf

    from galofone.audio import RATE, across
except ImportError:
    np = None


@unittest.skipUnless(np, "needs numpy, scipy and soundfile")
class Across(unittest.TestCase):
    def test_a_short_noise_is_never_louder_than_the_speech(self):
        n, rng = 10 * RATE, np.random.default_rng(0)
        speech = np.sin(np.arange(n) * 0.05).astype("float32")
        with tempfile.NamedTemporaryFile(suffix=".wav") as f:
            sf.write(f.name, rng.normal(0, 0.1, RATE // 10), RATE)
            for _ in range(30):
                y = across(speech, [np.ones(1, "float32")], [f.name], rng)
                loud = np.sqrt((y.reshape(-1, RATE // 10) ** 2).mean(1))
                self.assertLess(loud.max(), 1.6 * np.median(loud))  # as loud as the speech at most: 1.41 times both


if __name__ == "__main__":
    unittest.main()
