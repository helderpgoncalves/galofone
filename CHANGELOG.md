# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and versions follow [SemVer](https://semver.org).

## Unreleased

### Added
- A page that runs Pintainho in a browser, from a file or the microphone (`app/web`).
- `galofone.score` gives the p-value of a comparison, and corrects several of them by Holm's method, as the protocol asks.
- Talk of several people: `galofone.talk` makes it for training and `galofone.together` measures it. The protocol now has a test of it.
- `docs/protocol.md`: how the final test will be done, published before it. `docs/experiments.md`: every training run, failures included, with
  its log in `benchmarks/logs`.
- `docs/claims.md`: the proof of each public statement. The programs that ran the other models are in `benchmarks/run`.
- Two tests of real speech, conversation and the European Parliament, and three more rivals: Whisper small, Nemotron 3.5 and GigaAM v2.
- Benchmarks against Apple Speech, Whisper large v3 turbo and two Parakeet models, and two new pairs of test sets.
- Speech-MASSIVE pt-PT in training, for short sentences read aloud, and 30 of its voices as a test.
- `galofone.select --aside`: voices and sittings of the training split kept for tests. 84 voices are set apart.
- Training texts follow the spelling of Portugal, and the benchmarks count the forms of Brazil a model writes.
- A training text now needs a second source for nearly every word, and for its first and last one.
- Network and trainer of Pintainho, the small model for live text (`galofone.train_small`), experimental.
- `app`: a program for macOS, Linux and Windows that writes what a file or the microphone says, and a library for iPhone and
  Android. The sound stays on the device.
- `galofone.tzf` writes trained weights into the file the engine reads, and `train_small --file` learns with that rounding.
- Distant voices are brought to a normal level, and the speech detector can be told to listen more closely.

### Fixed
- Pintainho no longer carries the detector of the end of a sentence, which did not fit it any more: 14.2 to 13.0% far (`galofone.tzf --no-end`).
- The program no longer stops, losing the rest of the file, when Galo repeats itself without end: that part is written by Pintainho.
- Made conversations: people take short turns and come back, as in real interviews. Before, nobody spoke twice.
- The measure of overlap is called what it is, and says swapped and missing words apart. It is not MIMO-WER, as we had written.
- The interval beside each error rate draws whole voices, not sentences: wider where there are few voices.
- Training stops if a mark between two people is missing from what it asks for.
- Training asks for the mark between two people. Without it Galo learned to stop after the first voice.
- The program reads files with a beam of 4, as the engine recommends, and not 1. Pintainho in development: 13.8 to 12.9% far, 4.6 to 4.2% near.
- Training Pintainho with full batches no longer breaks the GPU's memory: the loss is worked out in parts.
- Silence, which teaches Pintainho to write nothing, no longer gives invalid gradients on the GPU.
- The filter no longer drops sentences for verbs such as "trata-se", which the older recogniser cuts to "se".
- Parliament sittings heard in the tests can no longer be in training (`galofone.select --apart`).
- The interval of a comparison was too narrow for few voices. It now swaps the models in whole voices.
- Common Voice references written as in Brazil follow Portugal. The hypotheses are not touched.
- Short noises in training were louder than intended, and "2,05" counted as "2,5".

### Changed
- The weights will be under CC BY-NC-SA 4.0, no longer CC BY-NC 4.0, to meet the strictest licence among the data.
- Scoring treats "aspecto" and "aspeto" as the same word, for every model. Parliament errors of the starting model go from 4.1 to
  3.6 (close) and from 9.7 to 9.2 (across a room); part of the old figure was the spelling of older records.

## 0.1.0 - 2026-12-31

Code, test sets and starting point. No model weights.

### Added
- Pipeline from the raw corpus to a model file: relabelling, choice of data, room simulation, training, averaging and export.
- Test sets with voices and rooms kept out of training, and benchmarks computed from published transcripts.
- Learned compression to 2 and 3 bits (`galofone.train --squeeze`), experimental.
- Research log, with a skill and a reviewer to keep it.
- Measured starting point: Cohere Transcribe 2 Nano, and its teacher on read sentences.

### Fixed
- Training moves each weight in proportion to its size. A single learning rate made the model worse.
