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

## Browser

`web/` is a page that does the same in a browser, on a computer or a phone, with nothing to install. The sound stays in the page.

```sh
./get-models.sh start
mkdir -p dist && cp web/*.js web/index.html models/*.wasm models/*.gz dist
python3 -m http.server -d dist        # then open http://localhost:8000
```

The engine is the WebAssembly build that the authors of TinyASR publish. Its error is within 0.2 points of the program's (see
[experiments](../docs/experiments.md), 19).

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

The page was tried in Chromium and WebKit, also at the size of a phone, with a file and, in Chromium, with a recording in the place of the
microphone. On one core of an Apple M1 a file takes about a twelfth of its length, and live text about half of the core.

The library runs, through its Swift and Kotlin wrappers, in the iPhone simulator (iOS 27.2) and the Android emulator (16 KB
pages). **It was not yet tested on a real phone**, and the speed of a simulator says nothing about one.

The program reads a real sentence, and writes nothing in silence, in the automatic tests on macOS, Linux and Windows. **The live mode was
not yet tried with a real microphone**: its engine was, with files fed in pieces of 0.1 s.
