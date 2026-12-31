---
name: run-experiment
description: Plan, run and judge a Galofone training experiment. Use when changing data, step size, augmentation, architecture or compression, or when a training run gets worse.
---

# Run an experiment

1. Write down one question, the one thing that changes, and the result that would answer it.
2. If the change touches the optimiser or the loss, run `python -m galofone.diagnose` first. It shows damage in minutes: the loss
   on speech kept aside must fall for close **and** far audio.
3. Train on a sample before the whole. Stop at the first test that is worse than step 0 on both development sets.
4. Give every run its own `--out`. A run that finds a `state.pt` there goes on from it.
5. Judge on the development sets with `python -m galofone.compare OLD NEW SET`. Check common speech too: a gain only in
   parliament is a narrower model, not a better one.
6. Report the change, the numbers with their intervals, what got worse, and what was not tested. Keep failures: they are worth
   a line in `docs/training.md` when they would surprise the next person.

On a shared machine, use the lowest priority, set a memory limit, and give way to others.
