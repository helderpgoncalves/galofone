# Benchmarks

Written by `python -m galofone.report` from the transcripts in `benchmarks/`; the tests fail if it is edited by hand.

Word error rate in percent, lower is better, with its 95% interval over utterances. Greedy decoding, verbatim mode.

## Parliament, close microphone

`parliament-test-clean`: 196 utterances, 14 voices.

| Model | Error | 95% interval | Swapped | Missing | Extra | Forms of Brazil | Against the starting model |
|---|---|---|---|---|---|---|---|
| nano (`CohereLabs/cohere-transcribe-2.0-nano`) | 3.65 | 2.99 to 4.40 | 155 | 48 | 115 | 17 | starting model |

## Parliament, across a measured room, 0 to 10 dB

`parliament-test-far`: 196 utterances, 14 voices.

| Model | Error | 95% interval | Swapped | Missing | Extra | Forms of Brazil | Against the starting model |
|---|---|---|---|---|---|---|---|
| nano (`CohereLabs/cohere-transcribe-2.0-nano`) | 9.16 | 7.47 to 11.24 | 512 | 109 | 178 | 22 | starting model |

## Read sentences, close microphone

`common-voice-clean`: 128 utterances, 11 voices.

| Model | Error | 95% interval | Swapped | Missing | Extra | Forms of Brazil | Against the starting model |
|---|---|---|---|---|---|---|---|
| teacher (`CohereLabs/cohere-transcribe-2.0`) | 3.52 | 2.18 to 5.10 | 25 | 5 | 6 | 5 | -2.83 [-6.38, -1.39], better on 8 of 11 voices |
| nano (`CohereLabs/cohere-transcribe-2.0-nano`) | 6.35 | 4.48 to 8.49 | 40 | 16 | 9 | 3 | starting model |

## Read sentences, simulated table

`common-voice-far`: 128 utterances, 11 voices.

| Model | Error | 95% interval | Swapped | Missing | Extra | Forms of Brazil | Against the starting model |
|---|---|---|---|---|---|---|---|
| teacher (`CohereLabs/cohere-transcribe-2.0`) | 11.52 | 8.36 to 15.32 | 73 | 32 | 13 | 3 | -9.18 [-11.58, -4.40], better on 7 of 11 voices |
| nano (`CohereLabs/cohere-transcribe-2.0-nano`) | 20.70 | 16.16 to 25.67 | 147 | 31 | 34 | 3 | starting model |

## Reading these numbers

- The last column compares the same utterances, voice by voice: a difference is real only if its interval leaves out zero.
- "Across a room" is close speech played through room responses by calculation. It is not a recording of a table.
- Parliament references come from the official record where it already matches an independent recogniser, which favours easy speech.
- "Forms of Brazil" counts words that Portugal spells or says in another way, from the list in `galofone.text`.
- Those references hold few verbs with a pronoun after them (*trata-se*): the recogniser they were matched with loses the verb.
- The development and the test voices are heard through the same measured rooms, which training never uses.
- Common Voice sentences written as in Brazil (*econômico*) were put in the spelling of Portugal, in the references only.
- Common Voice may have been in the training data of the models compared, ours included through the model it starts from.
- The read sentences are looked at during development, to see that a gain holds outside parliament. Only the parliament test voices are kept unseen until a model is finished.
- The development sets choose checkpoints and are not reported as results.
