# Data

| Source | Revision | Used for | Licence stated by its authors |
|---|---|---|---|
| [FalAR](https://huggingface.co/datasets/inesc-id/FalAR), Portuguese parliament | `2a48bad` | training, development, test | CC BY 4.0 on the dataset page |
| [Common Voice](https://commonvoice.mozilla.org), Portuguese accents of Portugal, through [this subset](https://huggingface.co/datasets/remynd/common_voice_pt_pt) | `8e34a71` | test only | CC0; the subset page states none |
| [Speech-MASSIVE](https://huggingface.co/datasets/FBK-MT/Speech-MASSIVE) pt-PT, short requests read aloud: its training and validation parts | `ff792fe` | training, and 30 voices apart as a test | CC BY-NC-SA 4.0 |
| [Português Falado](https://www.clul.ulisboa.pt/en/recurso/spoken-portuguese-geographical-and-social-varieties), CLUL and Instituto Camões, the 30 recordings of Portugal, through [this copy](https://huggingface.co/datasets/Jarbas/SpokenPortugueseGeographicalSocialVarieties) | `656c57e` | test only | **unclear**: the copy says MIT, the ELRA catalogue has its own terms. We publish only counts of errors, no text and no sound |
| [European Parliament floor audio](https://huggingface.co/datasets/beshkenadze/europarl-floor-asr), Portuguese. © European Union, 2026 – Source: European Parliament | `7ece831` | test only | reuse with the source named; preparation by Aleksandr Beshkenadze, CC BY 4.0 |
| [TAGARELA](https://huggingface.co/datasets/freds0/TAGARELA), podcasts | `a66648f` | training, only whole shows from Portugal | CC BY-NC-SA 4.0 |
| [Fala Bracarense](https://sites.google.com/site/projectofalabracarense/corpus), interviews in Braga, through [this copy](https://huggingface.co/datasets/Jarbas/FalaBracarense_splits) | `61c2adf` | tests, and the timing between people (a list of pauses and overlaps in seconds), **not** in the training of a released model | CC BY-NC-ND on the copy: only counts of errors are published |
| [OpenSLR 28](https://www.openslr.org/28/), rooms and noise | | noise in training, measured rooms in the tests | Apache 2.0 |

No audio is redistributed here. `benchmarks/sets` holds the reference texts and utterance identifiers of the tests, with the
speakers renumbered. For Português Falado it holds only the title and the number of words of each recording.

## What the text is

The parliamentary record is edited: it corrects, shortens and leaves things out. Learning from it would teach a model to rewrite
people. So:

1. The teacher listens to the clean audio and writes down what was said.
2. One of its words gives way only where the record **and** an older recogniser agree with each other against it. This turns
   *déficit* into *défice*, *controle* into *controlo* and *registro* into *registo*.
3. What is left of Brazilian spelling (*econômico*, *comitê*, *porcentagem*) becomes the spelling of Portugal, by a rule checked against
   the official record. Utterances with words that are Brazilian and not only a spelling (*equipe*, *ônibus*) are left out.
4. Spelling follows the agreement in force (*aspeto*, *respetivo*), and the "eh" of somebody looking for a word goes.
5. Every word needs a second source. An utterance goes if more than 3% of its words were written by the teacher alone, or were
   written by both others and missed by the teacher, or if this happens to its first or last word, which may be cut in half.
   That recogniser loses the verb of forms such as *trata-se* and keeps only *se*, in 85% of the cases we counted. Such a verb is
   not a doubt: otherwise the filter would drop the sentences that sound most like Portugal.
6. Loops, repeats and impossible speaking rates go. No voice gets more than 4 hours.

The sentences of Speech-MASSIVE were written before they were read, so there the words are those of the corpus. The teacher gives
only the marks and the capitals, and sentences where it heard something very different (34% of the words) go. It is 1.6 h, used
eight times over, to balance 705 h of parliament.

## Podcasts of Portugal

TAGARELA marks the variety of each line by machine, and is often wrong: in shows from Brazil about 2 to 20% of the lines are marked as
Portugal. Whole shows tell the two apart. Where at least 90% of the lines are marked as Portugal, people say *estou a fazer* in 93% of the
cases and *estou fazendo* in 7%; where fewer than 60% are, it is 1 to 6%. A show is used only with at least 70% of lines marked and 90% of
*estar a*: 235 shows of 4,256. In those, lines marked as Brazil or with a word of Brazil go too (33,514 lines), and no show gives more than
6 hours. The teacher then listens again, and only what both wrote alike is kept.

## Keeping the tests honest

- Test voices, development voices and training voices are different people. `galofone.select --apart` leaves out of training
  every voice, and every parliament sitting, found in the development or test splits.
- Those splits have few voices. `--aside` keeps 84 more voices and 19 sittings of the training split out of training, chosen
  before any model heard them: 50 voices to compare models during development and 34 for the final
  test. Of these, 34 and 26 have sentences whose record matches what was said closely enough to serve as reference.
- The rooms of the parliament tests are measured ones and never appear in training, which uses simulated rooms.
- References never come from the teacher.
- Thirty voices of Speech-MASSIVE, chosen by lot, are never in training. Common Voice is never in training at all.
- No private recording and no real meeting is used for training.

## Known gaps

A strict choice also favours easy speech, which every source writes alike. Whether it gives a better model is measured, not assumed.

The pauses and overlaps used to make conversations come from 62 interviews; the 18 drawn for the tests were left out. Most short turns come from
podcasts, where the mark of a voice is that of its show, so a person who "comes back" may be somebody else of the same show. We have not
counted how many podcast clips hold a second voice that the text leaves out.

Overlapping voices are made by adding recordings, without people reacting to each other. Podcasts were cleaned by
their authors with a program that remakes the sound, and are not meetings. Children and many regional accents are missing or rare. Expect worse results there.
