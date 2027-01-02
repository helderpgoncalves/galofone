# Architecture

```
microphone ─┬─ Pintainho   live text while people talk     small devices
            ├─ Galo        the text that is kept           computers, recent phones
            └─ voices      who is speaking                 an existing model, not trained here
```

| Part | Starts from | Why this one |
|---|---|---|
| Galo | [Cohere Transcribe 2 Nano](https://huggingface.co/CohereLabs/cohere-transcribe-2.0-nano), Apache 2.0 | lowest Portuguese error we found at its size, by the figures each author publishes; shares its vocabulary with the teacher |
| Teacher | [Cohere Transcribe 2](https://huggingface.co/CohereLabs/cohere-transcribe-2.0), 2.1B, Apache 2.0 | about half the error of Nano on our read sentences |
| Pintainho | [TinyASR](https://huggingface.co/TelegramMessenger/TinyASR), Apache 2.0 | streams, and publishes training code and full-precision weights |
| Voices | [Nemotron 3 Diarization](https://huggingface.co/nvidia/Nemotron-3-Diarization), OpenMDW 1.1 | up to 8 people, by its authors' account; not tested here yet |

## Live text

The live model listens again to the open sentence every 0.32 s and at each pause; the final model then replaces a finished
sentence. Before any training of ours, with the original TinyASR engine and weights on one core of an Apple M1 (20 read sentences
in Portuguese, 155 words, beam 4), a word of the final text first shows 0.3 s after it was said (median; 90% within 0.7 s) and
the sentence is fixed after 1.9 s, using 11% of that core. Phones have not been measured.
This is one measurement of ours, and its program is not published yet.

A whole meeting of 40 minutes given to the phone library 0.1 s at a time, on an Apple M1 with Pintainho of run 14: 42% of one core, at most
539 MB of memory, of which about 130 MB are the model, and 99% of the pieces answered within 0.1 s (the slowest 0.3 s). It is the library that phones
use, but not a phone.

The network also learns with plain PyTorch and the transducer loss of torchaudio, through the port in
[tinyasr.blood](https://github.com/mahimairaja/tinyasr.blood) (Apache 2.0), so its training needs neither k2 nor icefall. `galofone.zipformer` is that network for whole batches; on 12 clips of
different lengths it writes the same text as the port it comes from.

## Decisions

**Talk comes first.** The aim is a meeting. Training on parliament alone did not improve conversation ([benchmarks](benchmarks.md)). So the models
also learn from podcasts of Portugal, and from small conversations made by `galofone.talk`: recordings of two or three people who take short
turns and **come back**, with pauses and overlaps drawn from real interviews. In 93% of the 28 s windows of those interviews somebody speaks
again after another person; in our first made conversations nobody ever did ([experiments](experiments.md), 21 and 22). The text holds everybody, in the
order they began, with the mark `<|spkchange|>` that the starting model already has in its vocabulary. Who each person is stays with the voices
model. Still unlike a meeting: all voices of a conversation go through the same room response, as if they sat in one place, and a reply
does not answer what was said before it.

**The student hears a worse copy than the teacher.** The teacher writes down clean audio. The student gets half of it clean and
half with the echo and noise of a room, and must produce the same text.

**Each weight moves in proportion to its own size.** Nano keeps some weights near 0.002 and others near 0.15. AdamW with one
learning rate of 2e-5 made the far-field error on the development voices worse within 150 steps. With the step scaled
to each weight, the same data lowers it.

**Averaging with the original.** Mixing trained and original weights protects what the model already knew. How much to mix is
chosen on the development voices.

**Compression is learned, not applied at the end.** Sixteen rows of a matrix share a table of 4 or 8 values, and each weight becomes
2 or 3 bits. Training runs on the squeezed weights, with the full model as a second teacher. Which matrices get 2 bits is measured:
each is squeezed alone, and those that change the output least for the space they save go first, until the file fits the target
size. The first target is 135 MB. This is an experiment: no result is claimed yet. See [research](research.md).

**The published file is the authors' file with new numbers in it.** `galofone.export` pairs every tensor by value and replaces
it. With the original weights the output is byte for byte the published file, and it refuses to finish if a trained weight has
no place.

## A model is released only if

1. the error across the room falls on the test voices, and the 95% interval of the difference, voice by voice, leaves out zero;
2. the error close to the microphone does not rise by more than 0.3 points;
3. it writes nothing when nobody speaks;
4. the compressed file loses at most 0.3 points against the full one;
5. it writes the Portuguese of Portugal: no more forms of Brazil than the starting model on any set, and none that is only a
   spelling on the development voices;
6. in real talk of several people, Galo does not lose more of the words in turns that overlap than its starting model;
7. in the same talk, over all words, the upper end of the 95% interval of Galo minus its starting model is below +1.5 points. We write
   "better in conversation" only if that interval leaves out zero;
8. it is measured on the test voices once, after every choice has been made on the development voices.
