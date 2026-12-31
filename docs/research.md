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
