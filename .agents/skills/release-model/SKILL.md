---
name: release-model
description: Prepare a Galofone model for release, from the final test to the model card. Use when a trained or compressed model is a candidate to be published.
disable-model-invocation: true
---

# Release a model

1. Freeze it: training finished, mix and compression chosen on the development sets, commit clean.
2. Run the final sets once, from a clean copy at the tagged commit. Check the eight conditions in `docs/architecture.md`. If one fails, it is not released; write that down.
3. Test the file people will download, not the one it was made from: same audio, on a computer and on a phone, with time and memory. Run one
   conversation too: no mark visible, no words joined.
4. Go through the open boxes in `docs/compliance.md`. An open box stops the release.
5. Write the model card: what it is for, what it is bad at, data, results copied from `docs/benchmarks.md`, licence CC BY-NC-SA 4.0, the
   notices, a citation and the checksum of each file.
6. Show it to the maintainer and wait for a clear yes before uploading anything.

Follow `docs/protocol.md` for the final test and never edit what it says above its list of deviations. Every public statement needs a row in
`docs/claims.md`, and every training run a row in `docs/experiments.md` with its log.
