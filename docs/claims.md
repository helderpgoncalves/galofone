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
| In real conversation it makes fewer errors than Apple, Whisper, both Parakeets and Nemotron 3.5 | intervals without zero, 30 recordings, each a different voice. Each rival compared by itself, with no correction for asking several times | `galofone.score.paired` on the counts kept in `benchmarks/results`; `benchmarks/run/open_sets.py` makes the test again |
| Our training did **not** improve conversation | against the starting model +0.25 [-0.18, +0.68] | [benchmarks](benchmarks.md), last column |
| With GigaAM v2 it is a **tie** on read sentences, close and at the simulated table, and on close requests | the intervals hold zero; GigaAM has the lower error on close read sentences | the same |
| In the three close tests of parliament, read sentences and requests, it beats Apple on parliament only. With Apple on the other two, and with Whisper on all three, it is a **tie** | the same intervals, which hold zero | the same |
| The voices of our parliament tests are not in our parliament training. Some voices of the European Parliament may be, and podcasts, which give no names, may hold any of them | `galofone.select --apart` and `--aside` | `tests/`, and the utterance identifiers in `benchmarks/sets` |
| The sound does not leave the device | no network library among the dependencies, no network call in the program; it transcribes with the network blocked | `cargo tree`; on macOS `sandbox-exec -p '(version 1)(allow default)(deny network*)' galofone file.wav` |
| The program works on macOS, Linux and Windows | a real sentence and silence, on the three systems, on every change to `app/` | [the runs](https://github.com/helderpgoncalves/galofone/actions/workflows/app.yml) |
| The sizes in the tables | the size of each file, with its exact version in `benchmarks/results` | the file lists of those repositories |

## Measured by us, not yet repeatable by others

| Statement | What is missing |
|---|---|
| In turns that overlap another person's, in 10 interviews: 29.9% of the words missing and 14.2% swapped (Galo in development), 28.6 and 15.1 (the model it starts from), 41.2 and 12.2 (Apple), 49.6 and 14.4 (Pintainho) | the recordings, which we may not pass on. `galofone.together` is the measure |
| Delay of the live text on an Apple M1 ([architecture](architecture.md)) | the program that measures it, and our own model in place of the one it starts from |
| The library runs in the iPhone simulator and the Android emulator | an automatic test |
| Errors of the development model of Galo | its file, which is not released |

## Said by others

What we repeat from papers and model pages is linked where it is said, and is the authors' own figure: see the
[research log](research.md). We reproduced none of it unless it says so.

## Not proven, and not claimed

- That the development Galo is better than GigaAM v2 in conversation. Our figures say so, but that model returned nothing for 24 of 126 clips of another
  test in the program we used, and we have not run it in its authors' own.
- That anything here is a new method. What we do is known from papers; see [what we looked for and refused](research.md#ideas-of-ours-and-what-became-of-them).
- That Galofone is the best model for European Portuguese. GigaAM v2 ties with it on read sentences, two rivals did not load in our program
  (TranscribePsy2 250M and 0.6B), and none of these tests is a real meeting.
- That it does well with overlapping speakers, children, strong regional accents, or real recordings of a table.
- Its speed, memory and battery use on a real phone.
- That Pintainho beats Apple. In development it makes fewer errors across a room in parliament and in read requests, and more in conversation and
  on Common Voice.
- That Common Voice was not in the training data of the models compared, ours included through the model it starts from.
