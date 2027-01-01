# What we claim and how to check it

A statement of ours is here with its proof, or it is marked as not proven. Found one that is missing or wrong?
[Open an issue](https://github.com/helderpgoncalves/galofone/issues).

The [register of experiments](experiments.md) has every training run, with its original log. The [protocol](protocol.md) of the final test was
published before the test.

## Proven

| Statement | Proof | Check it yourself |
|---|---|---|
| Every error rate in the READMEs and in [benchmarks](benchmarks.md) | transcripts of every model in `benchmarks/results` | `python -m galofone.report --check`; it also runs on every change |
| Galo in development makes fewer errors than Apple, Whisper large v3 turbo and Parakeet Ultra **from far away** | intervals that leave out zero in the three "far" and "table" tests, voice by voice | `galofone.score.paired` on those transcripts |
| Near the microphone it beats Apple on parliament only. With Apple on the other two tests, and with Whisper on all three, it is a **tie** | the same intervals, which hold zero | the same |
| The voices of our tests are not in our training | `galofone.select --apart` and `--aside` | `tests/`, and the utterance identifiers in `benchmarks/sets` |
| The sound does not leave the device | no network library among the dependencies, no network call in the program; it transcribes with the network blocked | `cargo tree`; on macOS `sandbox-exec -p '(version 1)(allow default)(deny network*)' galofone file.wav` |
| The program works on macOS, Linux and Windows | a real sentence and silence, on the three systems, on every change to `app/` | [the runs](https://github.com/helderpgoncalves/galofone/actions/workflows/app.yml) |
| The sizes in the tables | the size of each file, with its exact version in `benchmarks/results` | the file lists of those repositories |

## Measured by us, not yet repeatable by others

| Statement | What is missing |
|---|---|
| Delay of the live text on an Apple M1 ([architecture](architecture.md)) | the program that measures it, and our own model in place of the one it starts from |
| The library runs in the iPhone simulator and the Android emulator | an automatic test |
| Errors of the development model of Galo | its file, which is not released |

## Said by others

What we repeat from papers and model pages is linked where it is said, and is the authors' own figure: see the
[research log](research.md). We reproduced none of it unless it says so.

## Not proven, and not claimed

- That Galofone is the best model for European Portuguese. Some rivals are still to be measured, and none of these tests is a real
  meeting.
- That it does well with overlapping speakers, children, strong regional accents, or real recordings of a table.
- Its speed, memory and battery use on a real phone.
- That Pintainho beats Apple. Today it does not.
- That Common Voice was not in the training data of the models compared, ours included through the model it starts from.
