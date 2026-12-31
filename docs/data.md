# Data

| Source | Revision | Used for | Licence stated by its authors |
|---|---|---|---|
| [FalAR](https://huggingface.co/datasets/inesc-id/FalAR), Portuguese parliament | `2a48bad` | training, development, test | CC BY 4.0 on the dataset page |
| [Common Voice](https://commonvoice.mozilla.org), Portuguese accents of Portugal, through [this subset](https://huggingface.co/datasets/remynd/common_voice_pt_pt) | `8e34a71` | test only | CC0; the subset page states none |
| [OpenSLR 28](https://www.openslr.org/28/), rooms and noise | | noise in training, measured rooms in the tests | Apache 2.0 |

No audio is redistributed here. `benchmarks/sets` holds the reference texts and utterance identifiers of the tests, with the
speakers renumbered.

## What the text is

The parliamentary record is edited: it corrects, shortens and leaves things out. Learning from it would teach a model to rewrite
people. So:

1. The teacher listens to the clean audio and writes down what was said.
2. One of its words gives way only where the record **and** an older recogniser agree with each other against it. This turns
   *déficit* into *défice*, *controle* into *controlo* and *registro* into *registo*.
3. What is left of Brazilian spelling (*econômico*, *comitê*, *porcentagem*) becomes the spelling of Portugal, by a rule checked against
   the official record. Utterances with words that are Brazilian and not only a spelling (*equipe*, *ônibus*) are left out.
4. An utterance stays if the teacher and the older recogniser heard nearly the same thing. Loops, repeats and impossible speaking
   rates go. No voice gets more than 4 hours.

## Keeping the tests honest

- Test voices, development voices and training voices are different people. FalAR's own split does this and we checked it.
- The rooms of the parliament tests are measured ones and never appear in training, which uses simulated rooms.
- References never come from the teacher.
- No private recording and no real meeting is used for training.

## Known gaps

Parliament is formal speech, one person at a time, near a microphone. Conversation, overlapping speakers, children and many
regional accents are missing or rare. Expect worse results there.
