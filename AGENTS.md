# Galofone

Speech recognition for European Portuguese (pt-PT), on the device. Non-commercial. Read `docs/architecture.md` before changing
training, `docs/research.md` before proposing an idea, `docs/data.md` before touching data, `docs/compliance.md` before adding a source.

## Commands

```bash
pip install -e ".[dev]"                 # no GPU needed for these three
ruff check . && ruff format --check .
python -m unittest discover -s tests
python -m galofone.report               # rewrites docs/benchmarks.md; --check only compares
```

Training needs Linux, an NVIDIA card and `pip install -e ".[train]"`: `docs/training.md`.

## Rules that are never broken

1. **No number is typed by hand.** Results go into `benchmarks/results` as transcripts; `galofone.report` does the arithmetic.
2. **The final sets are for finished models.** Choose everything on the development sets. The final sets run once, from a clean copy at a tagged commit.
3. **Test voices, rooms and references never reach training.** References never come from the teacher.
4. **Say what is not known.** "Better" needs a paired interval that leaves out zero. Otherwise write "no clear difference".
5. **No private audio.** No client, meeting or user recording in training, tests, issues or examples.
6. **Every source has a licence and a revision** in `docs/data.md` and `NOTICE` before its first use.
7. **Do not publish** weights, releases or datasets, and do not change visibility or licence, without the maintainer saying so.

## What surprises people

- Nano keeps some weights near 0.002 and others near 0.15. One learning rate for all of them ruins it: keep `train.groups`.
- Data loader workers must be spawned. Forked after the GPU is in use, they hang without an error.
- The processor splits audio longer than 30 s, even by one sample, and then refuses labels.
- Transformers renames weights when saving. Compare a trained model with Nano loaded and saved once, not with the original file.
- The teacher writes Brazilian forms. `select.repair` brings them back; look at its list of swaps after every labelling.

## Style

Code, comments, commits and docs in English; `README.pt.md` in European Portuguese and in step with `README.md`. The smallest
solution that works. Comments say why. [Conventional Commits](https://www.conventionalcommits.org), one change each.
