---
name: publish-benchmark
description: Add or refresh a measured result in Galofone's benchmarks. Use when a model, ours or a competitor's, has been evaluated and its numbers should appear in the docs or README.
---

# Publish a benchmark

1. Evaluate with `galofone.evaluate`, greedy, verbatim, on the whole set. Competitors get their own best documented settings; note them.
   Check 20 clips of each in its authors' own program: until then, empty or odd output is unexplained and supports no claim. Say when a test
   shares its simulator with our training.
2. Save `benchmarks/results/NAME--SET.json` with `model`, `revision` (the 40 characters of the commit), `set`, `mode`, `precision`,
   `decoding`, `date` and `hyps`, one transcript per utterance in the order of `benchmarks/sets/SET.json`. No totals.
3. Run `python -m galofone.report`, then the tests. If a README table changed, copy the numbers from `docs/benchmarks.md`.
4. Read twenty of the worst transcripts. If the errors are spelling, numbers or the reference itself, fix `text.spoken` or say so;
   never drop an utterance because a model fails it.
5. Do not write "best", "first" or "state of the art" unless every model named was run here on the same audio.
