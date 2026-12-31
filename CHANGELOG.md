# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and versions follow [SemVer](https://semver.org).

## Unreleased

### Added
- Pipeline from the raw corpus to a model file: relabelling, choice of data, room simulation, training, averaging and export.
- Test sets with voices and rooms kept out of training, and benchmarks computed from published transcripts.
- Measured starting point: Cohere Transcribe 2 Nano, and its teacher on read sentences.

### Fixed
- Training moves each weight in proportion to its size. A single learning rate made the model worse.
