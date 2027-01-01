# Benchmarks

Written by `python -m galofone.report` from the transcripts in `benchmarks/`; the tests fail if it is edited by hand.

Word error rate in percent, lower is better, with its 95% interval over utterances. Each result file says the exact model and how it was run.

## Real conversation, 30 recordings from all over Portugal, 1970 to 1997

`conversation`: 30 utterances, 30 voices.

| Model | MB | Error | 95% interval | Swapped | Missing | Extra | Forms of Brazil | Against the starting model |
|---|---|---|---|---|---|---|---|---|
| nano-q8 (`handy-computer/cohere-transcribe-2.0-nano-gguf`) | 528 | 19.56 | 16.39 to 22.65 | 2386 | 3239 | 366 |  | starting model |
| galo-development (`Galo in development, 263 h of training`) | 335 | 19.81 | 16.56 to 23.02 | 2463 | 3217 | 389 |  | +0.25 [-0.18, +0.68], better on 12 of 30 voices |
| whisper-turbo-q8 (`handy-computer/whisper-large-v3-turbo-gguf`) | 886 | 22.62 | 19.26 to 25.76 | 2607 | 3915 | 408 |  | +3.07 [+2.45, +3.65], better on 0 of 30 voices |
| parakeet-ultra-q8 (`handy-computer/parakeet-ultra-gguf`) | 740 | 22.68 | 19.57 to 25.74 | 2741 | 3905 | 300 |  | +3.12 [+2.46, +3.79], better on 1 of 30 voices |
| apple-speech (`Apple SpeechTranscriber pt-PT`) |  | 27.69 | 22.79 to 32.71 | 3055 | 5153 | 274 |  | +8.13 [+5.97, +10.33], better on 0 of 30 voices |
| gigaam-v2-q8 (`handy-computer/gigaam-multilingual-v2-e2e-rnnt-gguf`) | 828 | 31.35 | 27.10 to 36.16 | 2239 | 7208 | 157 |  | +11.80 [+8.73, +14.90], better on 0 of 30 voices |
| parakeet-v3-q8 (`handy-computer/parakeet-tdt-0.6b-v3-gguf`) | 740 | 35.11 | 29.26 to 41.92 | 3806 | 6678 | 271 |  | +15.55 [+8.11, +22.59], better on 2 of 30 voices |
| nemotron-3.5-q8 (`handy-computer/nemotron-3.5-asr-streaming-0.6b-gguf`) | 751 | 35.20 | 30.40 to 39.98 | 4423 | 6039 | 320 |  | +15.64 [+13.42, +18.02], better on 0 of 30 voices |
| whisper-small-q8 (`handy-computer/whisper-small-gguf`) | 270 | 36.69 | 32.57 to 40.69 | 6096 | 4293 | 850 |  | +17.13 [+15.74, +18.53], better on 0 of 30 voices |

## European Parliament, January 2026

`european-parliament`: 27 utterances, 14 voices.

| Model | MB | Error | 95% interval | Swapped | Missing | Extra | Forms of Brazil | Against the starting model |
|---|---|---|---|---|---|---|---|---|
| galo-development (`Galo in development, 263 h of training`) | 335 | 4.12 | 3.33 to 4.93 | 105 | 58 | 39 | 0 | -0.22 [-0.49, +0.00], better on 7 of 14 voices |
| nano-q8 (`handy-computer/cohere-transcribe-2.0-nano-gguf`) | 528 | 4.34 | 3.50 to 5.19 | 107 | 65 | 41 | 2 | starting model |
| parakeet-ultra-q8 (`handy-computer/parakeet-ultra-gguf`) | 740 | 4.93 | 3.96 to 5.92 | 115 | 90 | 37 | 1 | +0.59 [+0.04, +1.12], better on 2 of 14 voices |
| parakeet-v3-q8 (`handy-computer/parakeet-tdt-0.6b-v3-gguf`) | 740 | 5.04 | 4.04 to 5.97 | 136 | 68 | 43 | 1 | +0.69 [+0.20, +1.12], better on 1 of 14 voices |
| apple-speech (`Apple SpeechTranscriber pt-PT`) |  | 5.79 | 4.73 to 6.91 | 150 | 77 | 57 | 4 | +1.45 [+0.98, +1.96], better on 0 of 14 voices |
| whisper-turbo-q8 (`handy-computer/whisper-large-v3-turbo-gguf`) | 886 | 7.12 | 4.32 to 10.53 | 130 | 185 | 34 | 3 | +2.77 [+0.27, +7.37], better on 0 of 14 voices |
| nemotron-3.5-q8 (`handy-computer/nemotron-3.5-asr-streaming-0.6b-gguf`) | 751 | 7.93 | 6.93 to 9.01 | 239 | 111 | 39 | 13 | +3.59 [+2.57, +4.24], better on 1 of 14 voices |
| whisper-small-q8 (`handy-computer/whisper-small-gguf`) | 270 | 12.76 | 10.07 to 16.41 | 356 | 177 | 93 | 4 | +8.42 [+5.90, +12.47], better on 0 of 14 voices |
| gigaam-v2-q8 (`handy-computer/gigaam-multilingual-v2-e2e-rnnt-gguf`) | 828 | 23.02 | 11.61 to 36.86 | 113 | 989 | 27 | 7 | +18.67 [+3.61, +38.84], better on 1 of 14 voices |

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
| nemotron-3.5-q8 (`handy-computer/nemotron-3.5-asr-streaming-0.6b-gguf`) | 751 | 9.65 | 8.46 to 10.82 | 292 | 135 | 111 | 16 | +4.50 [+3.27, +5.90], better on 1 of 34 voices |
| whisper-small-q8 (`handy-computer/whisper-small-gguf`) | 270 | 12.95 | 9.98 to 17.93 | 356 | 106 | 260 | 4 | +7.80 [+4.93, +12.22], better on 0 of 34 voices |
| gigaam-v2-q8 (`handy-computer/gigaam-multilingual-v2-e2e-rnnt-gguf`) | 828 | 25.75 | 19.17 to 33.22 | 127 | 1235 | 74 | 10 | +20.61 [+6.16, +36.46], better on 5 of 34 voices |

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
| gigaam-v2-q8 (`handy-computer/gigaam-multilingual-v2-e2e-rnnt-gguf`) | 828 | 31.65 | 25.58 to 38.11 | 425 | 1267 | 73 | 11 | +17.00 [+9.52, +26.12], better on 4 of 34 voices |
| nemotron-3.5-q8 (`handy-computer/nemotron-3.5-asr-streaming-0.6b-gguf`) | 751 | 38.06 | 32.60 to 43.70 | 981 | 1027 | 114 | 10 | +23.40 [+18.60, +28.54], better on 0 of 34 voices |
| whisper-small-q8 (`handy-computer/whisper-small-gguf`) | 270 | 54.82 | 46.45 to 64.01 | 1650 | 578 | 829 | 6 | +40.17 [+30.80, +50.17], better on 0 of 34 voices |

## Short requests read aloud, close microphone

`short-requests-clean`: 357 utterances, 30 voices.

| Model | MB | Error | 95% interval | Swapped | Missing | Extra | Forms of Brazil | Against the starting model |
|---|---|---|---|---|---|---|---|---|
| galo-development (`Galo in development, 263 h of training`) | 335 | 8.86 | 7.33 to 10.39 | 152 | 32 | 52 | 0 | -1.13 [-2.23, +0.06], better on 16 of 30 voices |
| apple-speech (`Apple SpeechTranscriber pt-PT`) |  | 9.01 | 7.43 to 10.61 | 154 | 44 | 42 | 0 | -0.98 [-2.63, +0.79], better on 12 of 30 voices |
| whisper-turbo-q8 (`handy-computer/whisper-large-v3-turbo-gguf`) | 886 | 9.80 | 8.25 to 11.49 | 174 | 37 | 50 | 0 | -0.19 [-2.13, +1.73], better on 13 of 30 voices |
| nano-q8 (`handy-computer/cohere-transcribe-2.0-nano-gguf`) | 528 | 9.98 | 8.23 to 11.86 | 163 | 61 | 42 | 0 | starting model |
| gigaam-v2-q8 (`handy-computer/gigaam-multilingual-v2-e2e-rnnt-gguf`) | 828 | 10.36 | 8.59 to 12.14 | 183 | 65 | 28 | 0 | +0.38 [-1.85, +2.57], better on 12 of 30 voices |
| parakeet-ultra-q8 (`handy-computer/parakeet-ultra-gguf`) | 740 | 11.67 | 9.83 to 13.51 | 213 | 49 | 49 | 0 | +1.69 [+0.35, +3.07], better on 5 of 30 voices |
| parakeet-v3-q8 (`handy-computer/parakeet-tdt-0.6b-v3-gguf`) | 740 | 13.36 | 11.30 to 15.49 | 237 | 74 | 45 | 0 | +3.38 [+2.00, +4.77], better on 2 of 30 voices |
| nemotron-3.5-q8 (`handy-computer/nemotron-3.5-asr-streaming-0.6b-gguf`) | 751 | 17.83 | 15.56 to 20.14 | 304 | 125 | 46 | 2 | +7.85 [+5.65, +10.14], better on 2 of 30 voices |
| whisper-small-q8 (`handy-computer/whisper-small-gguf`) | 270 | 24.44 | 21.37 to 27.53 | 447 | 109 | 95 | 1 | +14.45 [+11.23, +17.83], better on 0 of 30 voices |

## Short requests read aloud, across a measured room, 0 to 10 dB

`short-requests-far`: 357 utterances, 30 voices.

| Model | MB | Error | 95% interval | Swapped | Missing | Extra | Forms of Brazil | Against the starting model |
|---|---|---|---|---|---|---|---|---|
| galo-development (`Galo in development, 263 h of training`) | 335 | 30.37 | 26.79 to 34.03 | 565 | 113 | 131 | 0 | -8.48 [-11.22, -5.69], better on 24 of 30 voices |
| apple-speech (`Apple SpeechTranscriber pt-PT`) |  | 36.00 | 32.39 to 39.97 | 481 | 420 | 58 | 1 | -2.85 [-5.80, +0.13], better on 15 of 30 voices |
| gigaam-v2-q8 (`handy-computer/gigaam-multilingual-v2-e2e-rnnt-gguf`) | 828 | 36.56 | 32.62 to 40.76 | 430 | 503 | 41 | 1 | -2.29 [-4.87, +0.30], better on 17 of 30 voices |
| nano-q8 (`handy-computer/cohere-transcribe-2.0-nano-gguf`) | 528 | 38.85 | 34.57 to 43.18 | 686 | 239 | 110 | 4 | starting model |
| parakeet-ultra-q8 (`handy-computer/parakeet-ultra-gguf`) | 740 | 47.67 | 43.28 to 52.07 | 846 | 344 | 80 | 0 | +8.82 [+5.69, +12.15], better on 5 of 30 voices |
| parakeet-v3-q8 (`handy-computer/parakeet-tdt-0.6b-v3-gguf`) | 740 | 52.70 | 48.41 to 57.35 | 900 | 393 | 111 | 2 | +13.85 [+10.85, +17.04], better on 1 of 30 voices |
| whisper-turbo-q8 (`handy-computer/whisper-large-v3-turbo-gguf`) | 886 | 57.06 | 52.42 to 61.99 | 1042 | 270 | 208 | 2 | +18.21 [+13.33, +22.98], better on 2 of 30 voices |
| nemotron-3.5-q8 (`handy-computer/nemotron-3.5-asr-streaming-0.6b-gguf`) | 751 | 59.46 | 55.45 to 63.37 | 534 | 1012 | 38 | 1 | +20.61 [+17.29, +23.92], better on 0 of 30 voices |
| whisper-small-q8 (`handy-computer/whisper-small-gguf`) | 270 | 77.33 | 70.90 to 85.32 | 1138 | 602 | 320 | 1 | +38.48 [+32.45, +44.64], better on 0 of 30 voices |

## Read sentences, close microphone

`common-voice-clean`: 128 utterances, 11 voices.

| Model | MB | Error | 95% interval | Swapped | Missing | Extra | Forms of Brazil | Against the starting model |
|---|---|---|---|---|---|---|---|---|
| teacher (`CohereLabs/cohere-transcribe-2.0`) |  | 3.52 | 2.18 to 5.10 | 25 | 5 | 6 | 5 | -2.83 [-6.38, -1.39], better on 8 of 11 voices |
| gigaam-v2-q8 (`handy-computer/gigaam-multilingual-v2-e2e-rnnt-gguf`) | 828 | 4.59 | 3.06 to 6.29 | 35 | 8 | 4 | 6 | -1.76 [-5.56, +0.00], better on 7 of 11 voices |
| galo-development (`Galo in development, 263 h of training`) | 335 | 5.86 | 4.02 to 8.07 | 37 | 14 | 9 | 1 | -0.49 [-1.82, +0.66], better on 2 of 11 voices |
| apple-speech (`Apple SpeechTranscriber pt-PT`) |  | 5.96 | 4.20 to 8.15 | 43 | 7 | 11 | 2 | -0.39 [-2.09, +1.52], better on 4 of 11 voices |
| nano-q8 (`handy-computer/cohere-transcribe-2.0-nano-gguf`) | 528 | 5.96 | 4.19 to 7.92 | 38 | 16 | 7 | 3 | -0.39 [-1.30, +0.00], better on 4 of 11 voices |
| nano (`CohereLabs/cohere-transcribe-2.0-nano`) |  | 6.35 | 4.48 to 8.49 | 40 | 16 | 9 | 3 | starting model |
| whisper-turbo-q8 (`handy-computer/whisper-large-v3-turbo-gguf`) | 886 | 7.13 | 5.11 to 9.40 | 53 | 11 | 9 | 2 | +0.78 [-3.33, +1.62], better on 2 of 11 voices |
| parakeet-ultra-q8 (`handy-computer/parakeet-ultra-gguf`) | 740 | 9.28 | 6.46 to 13.00 | 66 | 21 | 8 | 2 | +2.93 [+0.22, +8.55], better on 0 of 11 voices |
| parakeet-v3-q8 (`handy-computer/parakeet-tdt-0.6b-v3-gguf`) | 740 | 10.64 | 7.70 to 14.21 | 80 | 21 | 8 | 3 | +4.30 [+1.19, +9.65], better on 0 of 11 voices |
| nemotron-3.5-q8 (`handy-computer/nemotron-3.5-asr-streaming-0.6b-gguf`) | 751 | 14.06 | 10.60 to 17.78 | 92 | 44 | 8 | 7 | +7.71 [+4.12, +16.00], better on 1 of 11 voices |
| whisper-small-q8 (`handy-computer/whisper-small-gguf`) | 270 | 22.07 | 18.01 to 26.51 | 165 | 29 | 32 | 2 | +15.72 [+6.30, +18.24], better on 1 of 11 voices |

## Read sentences, simulated table

`common-voice-far`: 128 utterances, 11 voices.

| Model | MB | Error | 95% interval | Swapped | Missing | Extra | Forms of Brazil | Against the starting model |
|---|---|---|---|---|---|---|---|---|
| teacher (`CohereLabs/cohere-transcribe-2.0`) |  | 11.52 | 8.36 to 15.32 | 73 | 32 | 13 | 3 | -9.18 [-11.58, -4.40], better on 7 of 11 voices |
| galo-development (`Galo in development, 263 h of training`) | 335 | 14.36 | 11.16 to 17.93 | 106 | 19 | 22 | 2 | -6.35 [-9.89, -0.74], better on 6 of 11 voices |
| gigaam-v2-q8 (`handy-computer/gigaam-multilingual-v2-e2e-rnnt-gguf`) | 828 | 16.89 | 13.24 to 21.38 | 100 | 63 | 10 | 5 | -3.81 [-7.35, +5.00], better on 5 of 11 voices |
| nano (`CohereLabs/cohere-transcribe-2.0-nano`) |  | 20.70 | 16.16 to 25.67 | 147 | 31 | 34 | 3 | starting model |
| nano-q8 (`handy-computer/cohere-transcribe-2.0-nano-gguf`) | 528 | 20.80 | 16.34 to 25.68 | 152 | 30 | 31 | 3 | +0.10 [+0.00, +0.22], better on 0 of 11 voices |
| apple-speech (`Apple SpeechTranscriber pt-PT`) |  | 24.41 | 20.13 to 28.81 | 163 | 58 | 29 | 2 | +3.71 [+0.00, +8.00], better on 1 of 11 voices |
| parakeet-ultra-q8 (`handy-computer/parakeet-ultra-gguf`) | 740 | 26.27 | 21.39 to 31.49 | 185 | 57 | 27 | 1 | +5.57 [-2.13, +9.33], better on 3 of 11 voices |
| parakeet-v3-q8 (`handy-computer/parakeet-tdt-0.6b-v3-gguf`) | 740 | 30.66 | 24.86 to 36.69 | 222 | 51 | 41 | 1 | +9.96 [+0.99, +13.72], better on 1 of 11 voices |
| whisper-turbo-q8 (`handy-computer/whisper-large-v3-turbo-gguf`) | 886 | 39.16 | 32.50 to 46.57 | 287 | 38 | 76 | 2 | +18.46 [+8.76, +26.17], better on 0 of 11 voices |
| nemotron-3.5-q8 (`handy-computer/nemotron-3.5-asr-streaming-0.6b-gguf`) | 751 | 55.57 | 49.50 to 62.31 | 271 | 276 | 22 | 3 | +34.86 [+24.63, +43.75], better on 0 of 11 voices |
| whisper-small-q8 (`handy-computer/whisper-small-gguf`) | 270 | 78.12 | 63.60 to 97.60 | 442 | 117 | 241 | 3 | +57.42 [+29.58, +79.39], better on 0 of 11 voices |

## Reading these numbers

- The last column compares the same utterances, voice by voice: a difference is real only if its interval leaves out zero.
- "Across a room" is close speech played through room responses by calculation. It is not a recording of a table.
- Conversation: interviews and talk recorded where people were, from the north to the Algarve, Madeira and the Azores. References are the words written by linguists, hesitations and repeated words included. A model that tidies speech up pays for it, so read the order of the models and not the level. Parts cut short (*q[...]*) are left out of the references. Its texts are not copied here: `benchmarks/results` has the words, swapped, missing and extra of each recording, and `benchmarks/run/open_sets.py` makes the test again from its source.
- European Parliament: the official report corrects what was said. Several of these members sat in the Portuguese parliament before, so **their voices may be in the training of Galo**, though not these speeches. It does not count as a test of new voices.
- GigaAM v2 gave back nothing for 24 of the 126 close parliament recordings, and for some of the others, in the program we ran it with. Each counts as all words missing. We did not find out whether the model or the program is the cause.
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
