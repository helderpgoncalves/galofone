---
name: run-experiment
description: Plan, run and judge a Galofone training experiment. Use when changing data, step size, augmentation, architecture or compression, or when a training run gets worse.
---

# Run an experiment

1. Write down one question, the one thing that changes, and the result that would answer it.
2. If the change touches the optimiser or the loss, run `python -m galofone.diagnose` first. It shows damage in minutes: the loss
   on speech kept aside must fall for close **and** far audio.
3. Before training, read 20 labels as the model receives them, and compare the made data with real speech on what you want to teach: turns,
   overlap, length. Print the number the run is meant to move; an average can hide that it got worse.
4. Train on a sample before the whole. Write the rule that will decide **before** the result, with a margin of at least twice the noise. A bad
   result without an error message: stop tuning and read labels, outputs and lengths.
5. Give every run its own `--out`. A run that finds a `state.pt` there goes on from it.
6. Judge on the development sets with `python -m galofone.compare OLD NEW SET`, and talk with `python -m galofone.together`, in the real compressed file. Check common speech too: a gain only in
   parliament is a narrower model, not a better one.
7. One run may reject a change. To claim a method, three seeds. After three tries without a gain, list other causes and run the test that
   separates them.
8. Report the change, the numbers with their intervals, what got worse, and what was not tested. Keep failures: they are worth
   a line in `docs/training.md` when they would surprise the next person.

On a shared machine, use the lowest priority, set a memory limit, and give way to others.
