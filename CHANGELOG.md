# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and versions follow [SemVer](https://semver.org).

## Unreleased

### Added
- Training texts follow the spelling of Portugal, and the benchmarks count the forms of Brazil a model writes.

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
