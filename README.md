# Galofone

**European Portuguese speech recognition that runs on your own device.**

[Português](README.pt.md) · [Benchmarks](docs/benchmarks.md) · [Architecture](docs/architecture.md) · [Data](docs/data.md) · [Licence](#licence)

> The rooster of Barcelos crowed to prove that a man was telling the truth. This one writes down what was said.
> *Galo* (rooster) + *-fone*, as in *lusófone*.

**Status: in training. No model has been released.** The code, the test sets and the starting point are public so that the
result can be checked when it comes.

## Why

[FLEURS](https://huggingface.co/datasets/google/fleurs), a usual test for speech models, has only Brazilian Portuguese, read aloud. Galofone is for
how people talk in Portugal, in a meeting, with one computer on the table, and with the audio never leaving it. That is the aim:
so far it was measured on parliament, read speech and recorded conversation, not on real meetings.

## Models

| Model | Starts from | Parameters | For | State |
|---|---|---|---|---|
| **Galo** | Cohere Transcribe 2 Nano | 456M | the text you keep | training |
| **Pintainho** (chick) | TinyASR en-es-it-pt | 62M | live text on phones and small computers | training |

Telling speakers apart does not depend on the language and is left to an existing model. See [architecture](docs/architecture.md).

## Where it stands

Word error rate on 1 January 2027, lower is better. **Galo here is a model in development, not a release**, and it trained on
parliament speech, which favours it in the three parliament rows:

<!-- benchmarks -->
| Test | Galo, in development | Apple Speech | Whisper large v3 turbo | Parakeet Ultra | Where Galo started |
|---|---|---|---|---|---|
| Size | 335 MB | part of the system | 886 MB | 740 MB | 528 MB |
| Real conversation, 1970 to 1997 | 19.8 | 27.7 | 22.6 | 22.7 | **19.6** |
| European Parliament, 2026 | **4.1** | 5.8 | 7.1 | 4.9 | 4.3 |
| Parliament, 34 new voices, close | **4.5** | 6.1 | 4.7 | 5.4 | 5.1 |
| Parliament, 34 new voices, across a room | **11.7** | 24.8 | 24.0 | 19.5 | 14.7 |
| Read sentences, close | **5.9** | 6.0 | 7.1 | 9.3 | 6.0 |
| Read sentences, simulated table | **14.4** | 24.4 | 39.2 | 26.3 | 20.8 |
| Short requests, close | **8.9** | 9.0 | 9.8 | 11.7 | 10.0 |
| Short requests, across a room | **30.4** | 36.0 | 57.1 | 47.7 | 38.9 |
<!-- /benchmarks -->

From far away, Galo's lead holds against all four. Close to the microphone it is a tie with Apple on read sentences and requests,
and with Whisper on parliament, read sentences and requests: those differences may be chance.

In real conversation it beats Apple, Whisper and both Parakeets, but that lead comes from the model it started from: **our training
has not improved conversation yet**. The level there is high for every model because the reference keeps hesitations and repeated
words. Some of the voices of the European Parliament may be in our training.

Another rival, GigaAM v2 (828 MB), makes fewer errors on read sentences up close, 4.6, a difference that may be chance. [All nine models and every interval](docs/benchmarks.md).

"Across a room" and "table" are simulated from close recordings, with the same simulator Galo trained on and other rooms, which may favour it. Apple was run on a Mac, with the `SpeechTranscriber` that
iOS 26 also has. Pintainho will be added when its training ends.

[What we claim and how to check it](docs/claims.md) lists the proof of each statement. Intervals, error types and limits are in [docs/benchmarks.md](docs/benchmarks.md). That page is computed from the transcripts
in [`benchmarks/`](benchmarks), and the tests fail if a number does not follow from them.

## Try the program

[`app/`](app/README.md) has a program for macOS, Linux and Windows, a page that runs in a browser, and a library for iPhone and Android, which so far has run only
in their simulators. Until our models are released it is built with the model Pintainho starts from.

## Use the code

```bash
git clone https://github.com/helderpgoncalves/galofone && cd galofone
pip install -e .                       # scoring and reports, no GPU needed
python -m unittest discover -s tests
python -m galofone.report --check      # recompute every published number

pip install -e ".[train]"              # Linux with an NVIDIA card
```

[docs/training.md](docs/training.md) has every step from the raw corpus to a model file.

## Licence

**Non-commercial.** Code: [PolyForm Noncommercial 1.0.0](LICENSE). Model weights, when released:
[CC BY-NC-SA 4.0](LICENSE-WEIGHTS). Study, research, teaching and personal use are welcome; commercial use needs
[written permission](https://github.com/helderpgoncalves/galofone/issues).

This makes Galofone *source-available*, not open source as the [OSI](https://opensource.org/osd) defines it. The work it builds
on keeps its own licences: see [NOTICE](NOTICE) and [compliance](docs/compliance.md).

## Contributing

What helps most is European Portuguese conversation that you have the right to share. Start with [CONTRIBUTING](CONTRIBUTING.md).
To cite, use [CITATION.cff](CITATION.cff).
