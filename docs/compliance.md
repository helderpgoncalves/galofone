# Compliance

What was checked, what it rests on, and what is still open. This is not legal advice.

| Topic | State |
|---|---|
| Starting models and teacher | Apache 2.0. Changes are stated and notices kept, as section 4 asks. Their licence is not withdrawn: ours covers our own work |
| Licence of our weights | CC BY-NC-SA 4.0: it meets the strictest reading of every source below |
| Speech-MASSIVE | CC BY-NC-SA 4.0. Its details about each speaker are not used |
| FalAR | The [dataset page](https://huggingface.co/datasets/inesc-id/FalAR) says CC BY 4.0; the [paper](https://arxiv.org/abs/2605.27062) is under CC BY-NC-SA 4.0. Our weights follow the stricter of the two. **Open:** confirmation from its authors that the dataset licence is the one on its page |
| OpenSLR 28 | Apache 2.0 |
| Common Voice | CC0. Its terms ask not to identify speakers: only sentences and renumbered voices are kept here |
| Português Falado | Its sources disagree on the licence, so it is a test only, and neither its texts nor what the models wrote are kept here |
| European Parliament | Reuse is allowed with the source named, as in [data](data.md). Each utterance identifier leads to the public sitting |
| TAGARELA | CC BY-NC-SA 4.0, as our weights. Podcasts are published by their authors, but the people in them did not choose to be here: no sound or text of theirs is kept in this repository |
| Fala Bracarense | The copy says no derivatives. Used to measure, and for the length of pauses between people. Not in the training of a released model |
| Personal data | FalAR is speech by members of parliament in public sittings, published by others. Speaker numbers serve to separate tests and limit hours. They are left out here, but the utterance identifiers lead back to the public corpus |
| Audio of users | None. Nothing here sends or collects audio |

## Not allowed, whatever the licence

Recording people without the consent the law requires, identifying someone from their voice, or presenting a transcript as an
official record without a person checking it.

## Before the weights are released

- [x] A licence for the weights that holds under both licences FalAR shows
- [ ] Model card with data, limits and results of the final test
- [ ] Checksums of every file
- [ ] The seven release conditions in [architecture](architecture.md) met, with the transcripts in `benchmarks/`
