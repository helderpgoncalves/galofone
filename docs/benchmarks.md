# Benchmarks

Written by `python -m galofone.report` from the transcripts in `benchmarks/`; the tests fail if it is edited by hand.

Word error rate in percent, lower is better, with its 95% interval over utterances. Greedy decoding, verbatim mode.

## Parliament, close microphone

`parliament-test-clean`: 196 utterances, 14 voices.

| Model | Error | 95% interval | Swapped | Missing | Extra | Forms of Brazil | Against the starting model |
|---|---|---|---|---|---|---|---|
| nano (`CohereLabs/cohere-transcribe-2.0-nano`) | 3.71 | 3.05 to 4.46 | 161 | 48 | 115 | 17 | starting model |

## Parliament, across a measured room, 0 to 10 dB

`parliament-test-far`: 196 utterances, 14 voices.

| Model | Error | 95% interval | Swapped | Missing | Extra | Forms of Brazil | Against the starting model |
|---|---|---|---|---|---|---|---|
| nano (`CohereLabs/cohere-transcribe-2.0-nano`) | 9.23 | 7.53 to 11.27 | 518 | 109 | 178 | 22 | starting model |

## Read sentences, close microphone

`common-voice-clean`: 128 utterances, 11 voices.

| Model | Error | 95% interval | Swapped | Missing | Extra | Forms of Brazil | Against the starting model |
|---|---|---|---|---|---|---|---|
| teacher (`CohereLabs/cohere-transcribe-2.0`) | 3.22 | 1.93 to 4.72 | 22 | 5 | 6 | 5 | -3.22 [-5.41, -1.83], better on 9 of 11 voices |
| nano (`CohereLabs/cohere-transcribe-2.0-nano`) | 6.45 | 4.69 to 8.56 | 41 | 16 | 9 | 3 | starting model |

## Read sentences, simulated table

`common-voice-far`: 128 utterances, 11 voices.

| Model | Error | 95% interval | Swapped | Missing | Extra | Forms of Brazil | Against the starting model |
|---|---|---|---|---|---|---|---|
| teacher (`CohereLabs/cohere-transcribe-2.0`) | 11.52 | 8.29 to 15.36 | 73 | 32 | 13 | 3 | -9.28 [-11.18, -6.43], better on 7 of 11 voices |
| nano (`CohereLabs/cohere-transcribe-2.0-nano`) | 20.80 | 16.22 to 25.70 | 148 | 31 | 34 | 3 | starting model |

## Reading these numbers

- The last column compares the same utterances and resamples whole voices: a difference is real only if its interval leaves out zero.
- "Across a room" is close speech played through room responses by calculation. It is not a recording of a table.
- Parliament references come from the official record where it already matches an independent recogniser, which favours easy speech.
- "Forms of Brazil" counts words that Portugal spells or says in another way, from the list in `galofone.text`.
- Common Voice may have been in the training data of the models compared, ours included through the model it starts from.
- The read sentences are looked at during development, to see that a gain holds outside parliament. Only the parliament test voices are kept unseen until a model is finished.
- The development sets choose checkpoints and are not reported as results.
