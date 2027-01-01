# The Galofone program and library

European Portuguese speech to text on a computer or a phone. The sound never leaves the device: the program has no network code.

No model of ours is released yet. Until then, `./get-models.sh start` builds the program with the model Pintainho is trained from.

## Computer

You need [Rust](https://rustup.rs) and Python 3; on Linux also `libasound2-dev`.

```sh
./get-models.sh start
cargo build --release
target/release/galofone meeting.wav --tempos      # a file, with the time of each sentence
target/release/galofone --vivo                    # the microphone, as people speak; Enter to stop
```

Files must be WAV, from 8 kHz up. For others: `ffmpeg -i meeting.m4a meeting.wav`.

With `--features galo` (needs CMake and a C++ compiler) the program can also use Galo, the large model, for the final text:
`galofone meeting.wav --galo galo.gguf`. Pintainho finds the pauses, and Galo writes each stretch of up to 30 s.

## iPhone

```sh
CARGO_PROFILE_RELEASE_LTO=off \
  cargo rustc --release --lib --no-default-features --target aarch64-apple-ios --crate-type staticlib
```

Add `libgalofone.a`, the folder `include` and `ios/Galofone.swift` to the app. Then, with the samples of the microphone:

```swift
let listener = Galofone(rate: format.sampleRate)!
listener.push(samples)      // on your own queue, not in the audio callback
print(listener.text, listener.pending)
```

## Android

With the NDK's `aarch64-linux-android26-clang` as the linker:

```sh
RUSTFLAGS="-C link-arg=-Wl,-z,max-page-size=16384" \
  cargo build --release --lib --no-default-features --target aarch64-linux-android
```

Put `libgalofone.so` in `jniLibs/arm64-v8a` and `android/Galofone.kt` in the sources. It has the same `push`, `finish`, `text` and
`pending`.

## What was tested

The library runs, through its Swift and Kotlin wrappers, in the iPhone simulator (iOS 27.2) and the Android emulator (16 KB
pages). **It was not yet tested on a real phone**, and the speed of a simulator says nothing about one.

The program reads a real sentence, and writes nothing in silence, in the automatic tests on macOS, Linux and Windows. **The live mode was
not yet tried with a real microphone**: its engine was, with files fed in pieces of 0.1 s.
