# Experiments

Every training run that led to a decision, those that failed included. The output of each training is in
[`benchmarks/logs`](../benchmarks/logs), without paths and progress bars. Rows 17 to 19 are measurements, not trainings, and have no log there.

Machine: one NVIDIA GB10 with 121 GB shared by processor and graphics. PyTorch 2.14.1, torchaudio 2.11.0, Transformers 5.27.1, CUDA 13.0,
driver 580.178.04. Seed 1 from run 10 on; the earlier ones did not fix every source of chance, so they will not repeat exactly. Errors below are on the development voices, close / far, in percent.

Scoring changed on 31 December 2026 (*aspecto* = *aspeto*, and similar). The starting model went from 3.93 / 10.51 to 3.63 / 10.22 with no change
to the model. **Compare numbers only inside one row.**

| # | Question | What was done | Result | Decision |
|---|---|---|---|---|
| 01 | Does ordinary fine-tuning work? | 36.6 h, one learning rate | 3.93 / 10.51 → 4.42 / 13.36 after 150 steps: **worse** | stop, find out why |
| 02 | And if each weight moves in proportion to its size? | 78.4 h, 500 steps | 3.93 / 10.51 → 3.54 / 8.78 | keep |
| 03 | Can Galo take 135 MB? | 2 and 3 bits learned, 600 steps, from 02 | 3.54 / 8.78 → 4.21 / 11.02 | too much loss |
| 04 | And 170 MB? | the same with more 3-bit weights | 3.54 / 8.78 → 3.68 / 9.41 | close passes the 0.3 limit, far fails. Later, with far more steps |
| 05 | Which data? | first part of the corpus, filter of that day | 263.0 h, 679 voices | use |
| 06 | Does more data help? | 263.0 h, 2400 steps | 3.93 / 10.51 → 3.39 / 7.30 | keep; it stops improving near step 2000 |
| 07 | Does it hold for other people? | 06 averaged, on 34 voices of no training | 5.11 / 14.58 → 4.45 / 11.14, both intervals without zero; no text in 92 silent clips | holds |
| 08 | The whole corpus | 223,009 utterances, 1368.5 h, 1009 voices examined | 114,689 kept: 705.1 h, 916 voices | use for the release |
| 09 | Read sentences | Speech-MASSIVE, human words | 1,489 kept of 1,584: 1.62 h. The teacher misses 7.2% of its words | use, eight times over |
| 10 | Pintainho on 705.1 h | full batches | **crash**: the torchaudio loss counts places in 32 bits on the GPU | loss in parts |
| 11 | Again | the same | **invalid gradients** at step 16: torchaudio on the GPU with an empty text | silence has its own formula |
| 12 | Again, with 09 | 1000 steps | 8.34 / 27.82 → 5.40 / 16.32 in full precision | but see 13 |
| 13 | Does it survive its 4-bit file? | step 1000 of 12, rounded | 7.40 / 23.03: **most of the gain is lost**. Before training the file cost almost nothing | from step 1101 it learns with rounded weights |
| 14 | 13 to the end | 8000 steps, rounded from 1101 on | 4.49 / 13.18 in training; its real file 4.21 / 12.89 (steps 7000, 7500 and 8000 averaged) | keep. The authors' detector of the end of a sentence, which we did not train, costs up to 0.4 points: without it 4.13 / 12.45 |
| 15 | Galo on 718.1 h | twice | **out of memory**: a silence of up to 12 s among a hundred short sentences stretches all of them | a silence lasts no longer than the speech it replaces |
| 16 | Again | planned for 8000 steps | 3.63 / 10.22 → 2.97 / 7.22 after 1000 steps | stopped on purpose, to go on with conversation |
| 17 | Real talk, where people overlap | Galo of 06, Pintainho of 14 and Apple on 10 interviews | error 22.1, 38.7 and 29.1%; in turns that overlap, 44, 64 and 53% of the words swapped or missing. Measured later, the model Galo starts from: 22.4%, no clear difference (+0.30 [-0.42, +0.99]) | learn from talk. Most of the missing words, 62%, are **outside** overlap |
| 18 | Podcasts of Portugal | TAGARELA: 4,256 shows, chosen whole, by the variety marked and by how people speak (*estou a fazer*, not *estou fazendo*) | 235 shows, 365.7 h. The teacher heard 187 h of them, in an order drawn by lot: 102.5 h kept, from 224 shows; 58 h go because the two texts disagree | use |
| 19 | Why does the same Pintainho make fewer errors in a browser? | same file, same sound | program 4.59 / 13.84, browser 4.23 / 12.74: **our program asked for a beam of 0, which the browser takes as 4 and the program as 1** | program corrected: 4.21 / 12.89. Row 14 and 17 were measured again |
| 20 | Galo learns from talk | from step 1200 of 16: 300 h of parliament, the podcasts twice and 500 h of made conversations | after 1000 steps, of the second voice in made conversations 36.5% of the words lost, against 22.2% before: **worse**. The program that prepares the text asked for no mark between people, so the model learned to stop at the first | stopped; the mark is asked for, and all labels of 3,000 lines checked |
| 21 | Again | the same, with the mark | after 1000 steps, in the real 4-bit file, on the 10 interviews: 22.0% against 22.4% for the starting model, no clear difference (-0.43 [-2.12, +1.15]). In turns that overlap, missing words 28.6 → 17.2%, but swapped 15.1 → 24.0% | paused at 1000: in its made conversations nobody speaks twice and there are 1.7 changes of person in each, against 93% of windows and 5.3 changes in 28 s of real talk |
| 22 | Does talk where people come back teach more? | same start, same seed, same speech of one person; 400 h of conversations of short turns where people return (95%, 8.0 changes in 28 s) | after 1000 steps, in the real 4-bit file, on the 10 interviews: 21.8%, against 22.0% for 21 (-0.22 [-1.31, +0.96]) and 22.4% for the starting model (-0.66 [-1.60, +0.25]): **no clear difference yet**. In turns that overlap, 16.0% missing and 24.4% swapped. After 3000 steps: 20.9%, the first clear difference from the starting model (-1.49 [-2.51, -0.51]), with 15.3% missing and 25.3% swapped; it is the third look of this row at the same interviews, and the interval is not corrected for that | goes on to 8000, by the rule written before the result: the lower error at step 1000, and a tie to 22. Rule for the end, written at step 1000: average the last three checkpoints, mix them with the starting model at 0.6, 0.8 and 1, and take the lowest error on the interviews among those no more than 0.3 points worse than the starting model on close development speech |
| 23 | Which weights of 22 become Galo 1? | mean of steps 7000, 7500 and 8000, mixed with the starting model at 0.6, 0.8 and 1, by the rule written in row 22. Real 4-bit files | 10 interviews: 20.8, 21.4 and 21.0%; starting model 22.4. Close parliament 3.05, 3.04 and 3.14; starting model 3.45 | **0.6**: -1.63 [-2.59, -0.62] against the starting model on the interviews. In turns that overlap, 25.6% missing and 15.7% swapped (28.6 and 15.1 before). On 30 other conversations, not used to choose, it is again the best: 19.43 against 20.19, -0.76 [-1.08, -0.46], where the training alone (share 1) gains nothing, +0.27 [-0.38, +0.91]. Against the starting model in 8 bits, 528 MB, the gain holds on the interviews (22.3%, -1.52 [-2.56, -0.48]) and is a tie on the 30 conversations (19.56%, -0.13 [-0.67, +0.37]). The price: read sentences 6.2% close and 21.6% far, where 0.8 has 4.5 and 19.4 and the starting model 10.0 and 38.7 |
| 24 | Pintainho learns from talk | from 14, 518 h of one person and 202 h of conversations in which people come back and hardly overlap, 6000 steps. Real files of 32 MB: mean of steps 5000, 5500 and 6000, mixed with 14 at 0.6, 0.8 and 1 | 10 interviews 33.6, 33.0 and 31.7%; 14 has 38.8. Close parliament 4.33, 4.46 and 4.45%; 14 has 4.21. The rule written at step 1500 (lowest error on the interviews, among those no more than 0.3 points worse than 14 up close) takes the training alone, share 1. But far its file had 14.2%, where the same rounded network in PyTorch has 13.3: more than the 0.3 points we allow. The cause was the authors' detector of the end of a sentence, which reads the encoder and was not trained with it. Without it, in the order above: interviews 31.7, 31.2 and 30.1%, close 4.29, 4.39 and 4.48%, far 12.8, 12.9 and 13.0% (14 without it: 37.6, 4.13 and 12.5%) | **share 1, without the detector** (`galofone.tzf --no-end`): on the interviews -8.73 [-11.24, -6.08] against 14 as it was. The same share wins with and without the detector. On 30 other conversations, not used to choose and measured with the detector, 29.3 against 33.4%: -4.03 [-5.23, -2.87]. Parliament may be slightly worse: +0.26 [-0.17, +0.75] close, +0.10 [-1.25, +2.67] far. The price of taking the detector out: live, a sentence closes after 1.6 s of silence and not about 0.5 s. The training began again several times to leave memory to others on the machine, with smaller batches from steps 201 and 3651 on and the same speech per update |

Two changes that are not training, on the program with the model Pintainho starts from, development voices, far: bringing the sound to a normal
level takes the error from 33.0 to 30.3, and a speech detector that needs less certainty (0.15 to start, 0.08 to go on) to 28.1. Close, nothing changes
(8.46 and 8.47).

## For who writes about this

- Choices were made on the development sets, so results there are optimistic. The evidence is the [final test](protocol.md).
- Each row is one run with one seed. None was repeated, so none of them proves a method: 21 and 22 also differ in overlap and number of changes.
- `talk30`, in the logs from 20 on, is the 10 development interviews cut in 90 pieces. It is not a separate test.
- The overlaps of those interviews are marked by hand in whole stretches: all 304 overlapping turns start and end exactly with the other person's.
- 01 to 06 came before the rule that keeps parliament sittings of the tests out of training; no voice was shared.
- Rows 07 and 13 were measured apart from training. The transcripts of 07 are not in the repository; those of its compressed file are, as
  `galo-development`.

**Files that go to the final test**, chosen before it (SHA-256): Galo 1, Q4_K_M, `8ae86a24ec0d4ece4e470e17ff2a3b25b169305f1d0e6ca50b9beac2c43c0907`;
Pintainho 1, .tzf.gz, `910301072325afe7d0926b30db85493910860374d8d429db164a94401c6e04fa`. The program that runs both has that Pintainho inside.
