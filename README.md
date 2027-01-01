# Galofone

**European Portuguese speech recognition that runs on your own device.**

[Português](README.pt.md) · [Benchmarks](docs/benchmarks.md) · [Architecture](docs/architecture.md) · [Data](docs/data.md) · [Licence](#licence)

> The rooster of Barcelos crowed to prove that a man was telling the truth. This one writes down what was said.
> *Galo* (rooster) + *-fone*, as in *lusófone*.

**Status: in training. No model has been released.** The code, the test sets and the starting point are public so that the
result can be checked when it comes.

## Why

Most Portuguese speech models are tested on Brazilian Portuguese and on people speaking into a microphone. Galofone is for
how people talk in Portugal, in a meeting, with one computer on the table, and with the audio never leaving it.

## Models

| Model | Starts from | Parameters | For | State |
|---|---|---|---|---|
| **Galo** | Cohere Transcribe 2 Nano | 456M | the text you keep | training |
| **Pintainho** (chick) | TinyASR en-es-it-pt | 62M | live text on small devices | planned |

Telling speakers apart does not depend on the language and is left to an existing model. See [architecture](docs/architecture.md).

## Where it starts

Word error rate, lower is better, before any training of ours:

<!-- benchmarks -->
| Test | Galo's starting model | Its teacher |
|---|---|---|
| Parliament, close microphone | 3.6 | |
| Parliament, across a measured room | 9.2 | |
| Read sentences, close microphone | 6.3 | 3.5 |
| Read sentences, simulated table | 20.7 | 11.5 |
<!-- /benchmarks -->

Intervals, error types and limits are in [docs/benchmarks.md](docs/benchmarks.md). That page is computed from the transcripts
in [`benchmarks/`](benchmarks), and the tests fail if a number does not follow from them.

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
