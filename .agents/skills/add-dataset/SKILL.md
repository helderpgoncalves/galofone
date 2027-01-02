---
name: add-dataset
description: Assess and add a speech source to Galofone. Use when someone proposes a corpus, recordings, noise or rooms for training or testing.
---

# Add a dataset

1. Read the licence where the authors state it, not on a mirror. Record the exact name, the page and the revision. If the page and
   the paper disagree, or none is stated, stop and ask the maintainer.
2. Confirm it is Portuguese of Portugal: listen to a sample or check where the speakers are from. A `pt` tag usually means Brazil.
3. Find out how the text was made. Edited text is not a target: relabel it with `galofone.label`.
4. Look for people: names, health, children, private talk. Without consent that covers this use, it does not enter.
5. Split by speaker before anything else, and look for overlap with the test sets by voice, recording and text:
   the name of a split proves nothing. Count clips with a second voice that the text leaves out.
6. Add it to `docs/data.md`, `NOTICE` and `docs/compliance.md` in the same change.
