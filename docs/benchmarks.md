# Benchmarks

Written by `python -m galofone.report` from the transcripts in `benchmarks/`; the tests fail if it is edited by hand.

Word error rate in percent, lower is better, with its 95% interval over utterances. Each result file says the exact model and how it was run.

## Parliament, close microphone

`parliament-test-clean`: 196 utterances, 14 voices.

| Model | MB | Error | 95% interval | Swapped | Missing | Extra | Forms of Brazil | Against the starting model |
|---|---|---|---|---|---|---|---|---|
| nano (`CohereLabs/cohere-transcribe-2.0-nano`) |  | 3.65 | 2.99 to 4.40 | 155 | 48 | 115 | 17 | starting model |

## Parliament, across a measured room, 0 to 10 dB

`parliament-test-far`: 196 utterances, 14 voices.

| Model | MB | Error | 95% interval | Swapped | Missing | Extra | Forms of Brazil | Against the starting model |
|---|---|---|---|---|---|---|---|---|
| nano (`CohereLabs/cohere-transcribe-2.0-nano`) |  | 9.16 | 7.47 to 11.24 | 512 | 109 | 178 | 22 | starting model |

## Parliament, 34 other voices, close microphone

`parliament-new-voices-clean`: 126 utterances, 34 voices.

| Model | MB | Error | 95% interval | Swapped | Missing | Extra | Forms of Brazil | Against the starting model |
|---|---|---|---|---|---|---|---|---|
| galo-development (`Galo in development, 263 h of training`) | 335 | 4.52 | 3.92 to 5.13 | 110 | 43 | 99 | 0 | -0.63 [-1.03, -0.22], better on 14 of 34 voices |
| whisper-turbo-q8 (`handy-computer/whisper-large-v3-turbo-gguf`) | 886 | 4.73 | 4.07 to 5.39 | 124 | 57 | 83 | 1 | -0.41 [-1.09, +0.25], better on 11 of 34 voices |
| nano-q8 (`handy-computer/cohere-transcribe-2.0-nano-gguf`) | 528 | 5.15 | 4.40 to 5.88 | 132 | 50 | 105 | 1 | starting model |
| parakeet-ultra-q8 (`handy-computer/parakeet-ultra-gguf`) | 740 | 5.42 | 4.76 to 6.12 | 155 | 64 | 83 | 1 | +0.27 [-0.27, +0.81], better on 11 of 34 voices |
| parakeet-v3-q8 (`handy-computer/parakeet-tdt-0.6b-v3-gguf`) | 740 | 5.77 | 5.03 to 6.59 | 162 | 76 | 84 | 1 | +0.63 [-0.15, +1.29], better on 9 of 34 voices |
| apple-speech (`Apple SpeechTranscriber pt-PT`) |  | 6.13 | 5.41 to 7.00 | 177 | 69 | 96 | 5 | +0.99 [+0.35, +1.68], better on 5 of 34 voices |

## Parliament, 34 other voices, across a measured room, 0 to 10 dB

`parliament-new-voices-far`: 126 utterances, 34 voices.

| Model | MB | Error | 95% interval | Swapped | Missing | Extra | Forms of Brazil | Against the starting model |
|---|---|---|---|---|---|---|---|---|
| galo-development (`Galo in development, 263 h of training`) | 335 | 11.71 | 9.58 to 14.35 | 407 | 96 | 150 | 1 | -2.94 [-4.27, -1.67], better on 24 of 34 voices |
| nano-q8 (`handy-computer/cohere-transcribe-2.0-nano-gguf`) | 528 | 14.65 | 11.81 to 17.89 | 557 | 107 | 153 | 2 | starting model |
| parakeet-ultra-q8 (`handy-computer/parakeet-ultra-gguf`) | 740 | 19.48 | 16.00 to 23.53 | 766 | 192 | 128 | 2 | +4.82 [+3.27, +6.54], better on 4 of 34 voices |
| whisper-turbo-q8 (`handy-computer/whisper-large-v3-turbo-gguf`) | 886 | 23.96 | 19.61 to 28.72 | 916 | 224 | 196 | 1 | +9.31 [+6.22, +12.33], better on 5 of 34 voices |
| apple-speech (`Apple SpeechTranscriber pt-PT`) |  | 24.82 | 21.07 to 29.00 | 804 | 473 | 107 | 5 | +10.17 [+7.84, +12.49], better on 0 of 34 voices |
| parakeet-v3-q8 (`handy-computer/parakeet-tdt-0.6b-v3-gguf`) | 740 | 25.25 | 20.27 to 30.44 | 987 | 287 | 134 | 2 | +10.60 [+7.09, +14.43], better on 3 of 34 voices |

## Short requests read aloud, close microphone

`short-requests-clean`: 357 utterances, 30 voices.

| Model | MB | Error | 95% interval | Swapped | Missing | Extra | Forms of Brazil | Against the starting model |
|---|---|---|---|---|---|---|---|---|
| galo-development (`Galo in development, 263 h of training`) | 335 | 8.86 | 7.33 to 10.39 | 152 | 32 | 52 | 0 | -1.13 [-2.23, +0.06], better on 16 of 30 voices |
| apple-speech (`Apple SpeechTranscriber pt-PT`) |  | 9.01 | 7.43 to 10.61 | 154 | 44 | 42 | 0 | -0.98 [-2.63, +0.79], better on 12 of 30 voices |
| whisper-turbo-q8 (`handy-computer/whisper-large-v3-turbo-gguf`) | 886 | 9.80 | 8.25 to 11.49 | 174 | 37 | 50 | 0 | -0.19 [-2.13, +1.73], better on 13 of 30 voices |
| nano-q8 (`handy-computer/cohere-transcribe-2.0-nano-gguf`) | 528 | 9.98 | 8.23 to 11.86 | 163 | 61 | 42 | 0 | starting model |
| parakeet-ultra-q8 (`handy-computer/parakeet-ultra-gguf`) | 740 | 11.67 | 9.83 to 13.51 | 213 | 49 | 49 | 0 | +1.69 [+0.35, +3.07], better on 5 of 30 voices |
| parakeet-v3-q8 (`handy-computer/parakeet-tdt-0.6b-v3-gguf`) | 740 | 13.36 | 11.30 to 15.49 | 237 | 74 | 45 | 0 | +3.38 [+2.00, +4.77], better on 2 of 30 voices |

## Short requests read aloud, across a measured room, 0 to 10 dB

`short-requests-far`: 357 utterances, 30 voices.

| Model | MB | Error | 95% interval | Swapped | Missing | Extra | Forms of Brazil | Against the starting model |
|---|---|---|---|---|---|---|---|---|
| galo-development (`Galo in development, 263 h of training`) | 335 | 30.37 | 26.79 to 34.03 | 565 | 113 | 131 | 0 | -8.48 [-11.22, -5.69], better on 24 of 30 voices |
| apple-speech (`Apple SpeechTranscriber pt-PT`) |  | 36.00 | 32.39 to 39.97 | 481 | 420 | 58 | 1 | -2.85 [-5.80, +0.13], better on 15 of 30 voices |
| nano-q8 (`handy-computer/cohere-transcribe-2.0-nano-gguf`) | 528 | 38.85 | 34.57 to 43.18 | 686 | 239 | 110 | 4 | starting model |
| parakeet-ultra-q8 (`handy-computer/parakeet-ultra-gguf`) | 740 | 47.67 | 43.28 to 52.07 | 846 | 344 | 80 | 0 | +8.82 [+5.69, +12.15], better on 5 of 30 voices |
| parakeet-v3-q8 (`handy-computer/parakeet-tdt-0.6b-v3-gguf`) | 740 | 52.70 | 48.41 to 57.35 | 900 | 393 | 111 | 2 | +13.85 [+10.85, +17.04], better on 1 of 30 voices |
| whisper-turbo-q8 (`handy-computer/whisper-large-v3-turbo-gguf`) | 886 | 57.06 | 52.42 to 61.99 | 1042 | 270 | 208 | 2 | +18.21 [+13.33, +22.98], better on 2 of 30 voices |

## Read sentences, close microphone

`common-voice-clean`: 128 utterances, 11 voices.

| Model | MB | Error | 95% interval | Swapped | Missing | Extra | Forms of Brazil | Against the starting model |
|---|---|---|---|---|---|---|---|---|
| teacher (`CohereLabs/cohere-transcribe-2.0`) |  | 3.52 | 2.18 to 5.10 | 25 | 5 | 6 | 5 | -2.83 [-6.38, -1.39], better on 8 of 11 voices |
| galo-development (`Galo in development, 263 h of training`) | 335 | 5.86 | 4.02 to 8.07 | 37 | 14 | 9 | 1 | -0.49 [-1.82, +0.66], better on 2 of 11 voices |
| apple-speech (`Apple SpeechTranscriber pt-PT`) |  | 5.96 | 4.20 to 8.15 | 43 | 7 | 11 | 2 | -0.39 [-2.09, +1.52], better on 4 of 11 voices |
| nano-q8 (`handy-computer/cohere-transcribe-2.0-nano-gguf`) | 528 | 5.96 | 4.19 to 7.92 | 38 | 16 | 7 | 3 | -0.39 [-1.30, +0.00], better on 4 of 11 voices |
| nano (`CohereLabs/cohere-transcribe-2.0-nano`) |  | 6.35 | 4.48 to 8.49 | 40 | 16 | 9 | 3 | starting model |
| whisper-turbo-q8 (`handy-computer/whisper-large-v3-turbo-gguf`) | 886 | 7.13 | 5.11 to 9.40 | 53 | 11 | 9 | 2 | +0.78 [-3.33, +1.62], better on 2 of 11 voices |
| parakeet-ultra-q8 (`handy-computer/parakeet-ultra-gguf`) | 740 | 9.28 | 6.46 to 13.00 | 66 | 21 | 8 | 2 | +2.93 [+0.22, +8.55], better on 0 of 11 voices |
| parakeet-v3-q8 (`handy-computer/parakeet-tdt-0.6b-v3-gguf`) | 740 | 10.64 | 7.70 to 14.21 | 80 | 21 | 8 | 3 | +4.30 [+1.19, +9.65], better on 0 of 11 voices |

## Read sentences, simulated table

`common-voice-far`: 128 utterances, 11 voices.

| Model | MB | Error | 95% interval | Swapped | Missing | Extra | Forms of Brazil | Against the starting model |
|---|---|---|---|---|---|---|---|---|
| teacher (`CohereLabs/cohere-transcribe-2.0`) |  | 11.52 | 8.36 to 15.32 | 73 | 32 | 13 | 3 | -9.18 [-11.58, -4.40], better on 7 of 11 voices |
| galo-development (`Galo in development, 263 h of training`) | 335 | 14.36 | 11.16 to 17.93 | 106 | 19 | 22 | 2 | -6.35 [-9.89, -0.74], better on 6 of 11 voices |
| nano (`CohereLabs/cohere-transcribe-2.0-nano`) |  | 20.70 | 16.16 to 25.67 | 147 | 31 | 34 | 3 | starting model |
| nano-q8 (`handy-computer/cohere-transcribe-2.0-nano-gguf`) | 528 | 20.80 | 16.34 to 25.68 | 152 | 30 | 31 | 3 | +0.10 [+0.00, +0.22], better on 0 of 11 voices |
| apple-speech (`Apple SpeechTranscriber pt-PT`) |  | 24.41 | 20.13 to 28.81 | 163 | 58 | 29 | 2 | +3.71 [+0.00, +8.00], better on 1 of 11 voices |
| parakeet-ultra-q8 (`handy-computer/parakeet-ultra-gguf`) | 740 | 26.27 | 21.39 to 31.49 | 185 | 57 | 27 | 1 | +5.57 [-2.13, +9.33], better on 3 of 11 voices |
| parakeet-v3-q8 (`handy-computer/parakeet-tdt-0.6b-v3-gguf`) | 740 | 30.66 | 24.86 to 36.69 | 222 | 51 | 41 | 1 | +9.96 [+0.99, +13.72], better on 1 of 11 voices |
| whisper-turbo-q8 (`handy-computer/whisper-large-v3-turbo-gguf`) | 886 | 39.16 | 32.50 to 46.57 | 287 | 38 | 76 | 2 | +18.46 [+8.76, +26.17], better on 0 of 11 voices |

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
- `galo-development` is a model in training, not a release. Its training speech is parliament, like the parliament tests: there it plays at home. The read sentences and the requests are the fairer comparison with the others.
- The 34 other voices and the requests are in no training of ours, but we look at them while we work. They are not the final test.
- Recordings whose reference did not match what an independent recogniser heard were left out of the 34 other voices. Those where our teacher missed more than 70% of the words were left out of the requests. Both make the tests somewhat easier, for every model.
- Apple is the `SpeechTranscriber` of macOS 26, which iOS 26 also has. It was run on a Mac, not on an iPhone.
- The development sets choose checkpoints and are not reported as results.
