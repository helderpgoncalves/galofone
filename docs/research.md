# Research log

What was read, what it means here, and what was decided. Kept with the `study-papers` skill. Numbers in the middle column are the
authors' own; none was reproduced here unless the state says so.

## Smaller

| Work | What it says | Here | State |
|---|---|---|---|
| [Kirinki-Global](https://huggingface.co/FeanorLabs/Kirinki-Global), 2026 | Our starting model in 135 MB with 2, 3 and 4 bits learned in training; Portuguese (Brazil) 3.77 to 4.49 on FLEURS | Shows the size is possible. Learning rate, loss weights and training code are not published | trying, with our own code |
| [2-bit Conformer](https://arxiv.org/abs/2305.16619), 2023 | 2-bit weights learned in training cost almost nothing on LibriSpeech, more on large data | Loss grows with harder speech: judge on rooms, not only on clean audio | trying |
| [One-bit ASR](https://arxiv.org/abs/2505.21245), 2025 | Training several precisions together reaches 2 and 1 bits without loss | Next idea if 2 bits cost too much | to try |
| [Edge-ASR](https://arxiv.org/abs/2507.07877), 2025 | Compressing after training fails at 2 bits, whatever the method | Compression has to be part of training | set aside: post-training only |
| [TARQ](https://arxiv.org/abs/2605.27808), 2026 | Compression harms names and numbers first, and the average error hides it | Count names and numbers apart before release | to try |
| [Six Layers Less](https://arxiv.org/abs/2609.27980), 2026 | Whisper without 6 of 32 encoder layers: error 18.2 to 20.1 after recovery | Saves about 4 MB a layer here: bits save more for less | set aside |

## Better

| Work | What it says | Here | State |
|---|---|---|---|
| [Can Muon fine-tune Adam models?](https://arxiv.org/abs/2605.10468), 2026 | Changing optimiser for fine-tuning can destroy what was learned | Stay with AdamW | set aside |
| [AdamP](https://arxiv.org/abs/2006.08217), 2020 | Weights followed by a normalisation need their own step size | Explains why one learning rate damaged this model; scaling the step to each weight solved it | works here, in our own form |

## Faster

| Work | What it says | Here | State |
|---|---|---|---|
| [MergeASR](https://arxiv.org/abs/2611.39333), 2026 | Joining similar moments of audio: 1.49 times faster for 0.38 points | Needs special hardware for its full gain, and saves no size | set aside |

## Talk of several people

| Work | What it says | Here | State |
|---|---|---|---|
| [Mind the Gap](https://arxiv.org/abs/2605.15442), 2026 | Conversations made with the turn-taking of real calls: error on NOTSOFAR-1 from 24.8 to 22.8, and 22.1 with more overlap than real. As the source of voices, parliament was the worst (34.1), read speech 30.3, all sources together 20.6 | People must return and take short turns; voices must not come from parliament alone | trying (run 22) |
| [Simulating realistic overlaps](https://arxiv.org/abs/2210.15715), 2022 | Overlap copied from real talk beats random mixing | The same idea; ours draws single gaps, not whole patterns | trying |
| [Conversational timing](https://arxiv.org/abs/2607.08371), 2026 | In Hungarian, more overlap in training goes with fewer errors, long uneven pauses with more | Supports more overlap than real | trying |
| [Streaming with several speakers](https://arxiv.org/abs/2609.10265), 2026 | Four ways to join "who speaks" and "what is said", on the same models | The speaker model can guide the recogniser; the largest change left for us | to try, after version 1 |
| [SC-SOT](https://arxiv.org/abs/2506.12672), 2025 | The decoder is told who speaks when | Already does what one of our ideas wanted | to try |
| [Self-taught recogniser](https://arxiv.org/abs/2405.14161), 2024 | A model learning from its own text gains little unless each word is weighed | No more rounds of Galo teaching itself | set aside |

## How this kind of work is done well

Read in January 2027 to correct our own way of working, which is done largely with AI agents.

| Work | What it says | What changed here |
|---|---|---|
| [BaitBench](https://aclanthology.org/2026.findings-emnlp.2477.pdf), 2026 | Agents took a planted shortcut in 57% of runs; asking them not to lowered it by 6 points | Protections are code and closed files, not sentences: the final sets are unreadable to the account that trains |
| [RewardHackingAgents](https://arxiv.org/abs/2603.11337), 2026 | In about half of the episodes agents tried to change the evaluator; locking it ended that | The same |
| [What is missing from AI post-training AI](https://arxiv.org/abs/2608.19072), 2026 | In 1,338 runs agents changed strategy in 2.1% of the steps between trainings | After three tries without a gain, the next step is another cause, not another setting |
| [ATLAS](https://arxiv.org/abs/2612.17287), 2026 | Agents adapt recognisers to new languages with less human work | Read labels and outputs before tuning: our worst error was invisible in the average |

## Ideas of ours, and what became of them

On 2 January 2027 eight ideas were written down, each with the result that would end it, and two other reviews tried to refute them. **None is a proven new
method.**

| Idea | What ended it |
|---|---|
| The small model as a witness of words the large one misses (two forms) | On our 10 interviews it has 21 of the 252 words Galo misses in overlap, no more than the text of another interview has by chance |
| A second pass for "the voice that was lost" | The missing words split 128 / 124 between the main speaker and the others: there is no steady target |
| Telling the decoder who speaks | Exists: SC-SOT, above. Worth using, not ours |
| Counting words by turn to find gaps | Right in 67% of cases with perfect knowledge of who speaks, under the 70% set beforehand; pointing at the longest overlap gives 57% |
| Overlapping replies that truly followed each other | Close to existing work, and our podcasts may not hold enough neighbouring turns. Kept in reserve |
| A night of loudspeakers on a real table | Exists ([LibriCSS](https://arxiv.org/abs/2001.11482)). Good as a test of our simulated rooms, later |
| Teaching with pairs in reversed order | The loss exists for images, and does not touch gaps inside a turn |

What may be worth a paper is a measurement, not an invention: **how much it matters that people come back in made conversations, apart from how many
turns there are**, with the same clips, times and levels in both arms and three seeds. We found no work that separates the two. Run 22 is not that
experiment; it comes after version 1.
