# Protocol of the final test

Written and published on 1 January 2027, **before** any model of ours was run on these sets. Extended the same day, still before any of
them was run, with talk of several people. On 2 January 2027, again before any of them was run, after an audit of ours: the talk measure was
renamed for what it counts, one release condition was added, and more weaknesses were written down. The history of this file shows when it
changed. After the test it may only gain a section that lists what was done differently, and why.

## Question

Does Galofone write European Portuguese with fewer errors than the models it starts from, close to the microphone and across a room,
on people it has never heard? And when two people talk at the same time, does it write more of what both said?

## Test sets

| Set | Utterances | Voices | Fingerprint of the audio |
|---|---|---|---|
| `parliament-test-clean` | 196 | 14 | `99660ec54ddfc6f7eb843af24d569190a6082968843b030cc5d4c02e1b0d5d2c` |
| `parliament-test-far` | 196 | 14 | `d1d7358f68d0a20e94c8dc642ce812213a8c218b73d60fef29052a52cec3ff40` |
| `parliament-final-clean` | 97 | 26 | `d8e2d81806b7fd9224d638d43d7dde20ec78e201bab296ddb4af94ad1dd64815` |
| `parliament-final-far` | 97 | 26 | `0b4ca34ca61b4c4b8f85401bfdfc3dbb5cbf8165396e45deaa05531b5643b2ad` |
| `parliament-final-verbs-clean` | 22 | 17 | `fe195dbe952027234d35e67a8b52ec6b6fc071c9a146e894d0333f47ee5548bb` |
| `parliament-final-verbs-far` | 22 | 17 | `7a61a368b8a99501d9d2dce0799ffe26b328db68a7915dee8e4dc116466ee868` |

| `talk-final` | 8 pieces of 4 minutes | 8 interviews, 2 to 4 people each | `ee1c54ba941c638b499cfd1e9cdc6e4f0f169e055fd96435cced4bb0ec133bdd` |

`talk-final` comes from [Fala Bracarense](https://sites.google.com/site/projectofalabracarense/corpus) (University of Minho), sociolinguistic
interviews in Braga with human transcripts that say who spoke and when. Of 80 interviews, 10 were drawn by lot for development and 8 for
this test; from each, the 4 minutes with most overlap. Its licence does not allow changed copies, so only counts of errors are published.

The fingerprint is the SHA-256 of the SHA-256 of each WAV file, in hexadecimal, one after the other in the order of the set. The references are in
`benchmarks/sets`. The starting model of Galo has been run on the first two; no model has been run on the others.

Development used other sets: `parliament-dev-*`, `parliament-new-voices-*`, `short-requests-*` and `common-voice-*`. They were looked at many
times, so a result on them is not evidence of the same strength, and the paper or model card must say so.

## What is compared

The files that people will download, run by the program they will run:

1. **Main:** Galo (Q4_K_M) against its starting model in the same format, and Pintainho (`.tzf`) against TinyASR en-es-it-pt in the same engine.
2. **Secondary:** both against Apple `SpeechTranscriber`, Whisper large v3 turbo, Parakeet v3 and Parakeet Ultra, as in `benchmarks/run`.

## Measure

- Talk: `galofone.together`, which accepts any order between people who talk at once. Error over all words, and, in turns that overlap another
  person's, the share of words swapped and the share missing. The references say when a turn starts and ends, not each word. Difference by swapping models in whole interviews; with 8 interviews there are
  256 ways, so only a large and steady difference can be shown. Main comparison: Galo against its starting model, with its own p-value, not
  joined with the four below.

- Word error rate over all words of a set, with `galofone.score` as it is at the commit of the release. The same rules for all models.
- Difference between two models by swapping them in whole voices, 4096 times at random; 95% interval as in `galofone.score.paired`.
- The main question has four comparisons (two models, close and far) on `parliament-test` and `parliament-final` joined. Their p-values are
  corrected by Holm's method (`galofone.score.holm`). The secondary comparisons are reported with intervals and called exploratory.
- Forms of Brazil and text written in silence are counted for every model.
- The `verbs` sets hold sentences with a verb and a pronoun (*trata-se*), chosen for that. They are reported apart and never joined.

The program that does all of it is `benchmarks/run/final.py`. It was tried on development sets on 2 January 2027, and refuses sound whose
fingerprint is not the one above.

## Rules

1. One run. If a program fails, the cause is fixed and written here, and every model is run again.
2. No choice of model, threshold or rule is made after seeing these sets.
3. Every result is published, also if Galofone loses.
4. The eight conditions in [architecture](architecture.md) decide the release. For Pintainho, which learns with its weights already rounded,
   condition 4 compares the file in the engine with the same rounded network in PyTorch.

## Known weaknesses

- One training run per model: the interval covers who speaks, not the luck of a training run.
- All of it is parliament, the kind of speech we train on, and rooms are simulated by calculation from measured responses.
- References are the official record where it agrees with an independent recogniser, which favours easy speech.
- 40 voices. Small differences cannot be shown.
- The far sets use the same simulator as our training, with other rooms: that favours our models over those of others.
- The people of `parliament-final` are new, but 12 of its 13 sittings are also in `parliament-new-voices`, a development set: same hall, same
  microphones, same subjects.
- With 8 interviews, only differences in talk of about 2 to 3 points can be shown.
- No voice of a parliament test is in the parliament training. The podcasts give no names, so there a member of parliament may be heard.
  Of the 196 utterances of `parliament-test`, 6 come from sittings whose other speakers were in the
  training of the *development* model of 263 h. Those sittings are out of the training of the models to be released.
