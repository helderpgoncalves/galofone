# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and versions follow [SemVer](https://semver.org).

## Unreleased

### Added
- Training texts follow the spelling of Portugal, and the benchmarks count the forms of Brazil a model writes.
- A training text now needs a second source for nearly every word, and for its first and last one.
- Network and trainer of Pintainho, the small model for live text (`galofone.train_small`), experimental.

### Changed
- Scoring treats "aspecto" and "aspeto" as the same word, for every model. Parliament errors of the starting model go from 4.1 to
  3.7 (close) and from 9.7 to 9.2 (across a room); part of the old figure was the spelling of older records.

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
