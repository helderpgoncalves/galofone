# How the other models were run

Every model got the same 16 kHz files, one at a time and whole, and every transcript goes through the same scoring.

```sh
cargo build --release                                             # needs CMake and a C++ compiler
target/release/run MODEL.gguf pt *.wav                            # Whisper, Galo and its starting model; "-" for Parakeet
xcrun swiftc -O -swift-version 5 apple.swift -o apple && ./apple speech *.wav     # macOS 26; `./apple list` shows its languages
```

Each prints a path and, on the next line, what the model wrote. Those lines are the `hyps` of the files in `../results`, which also
name the exact model. Machine: Apple M1, 16 GB, macOS 26.6.2.

`open_sets.py` makes the two tests of real speech from their public sources. TranscribePsy2 250M and 0.6B did not load in this version of
the engine ("unsupported architecture"), so they were not measured.

**What you can repeat.** From the transcripts here, every number: `python -m galofone.report --check`. From the audio, the parliament
sets: their `id` is the utterance in FalAR, and `galofone.sets` adds the rooms to the development and test ones. The audio with
rooms added to the 34 other voices and to the short requests was made once and is not published, so those two cannot be repeated
exactly.
