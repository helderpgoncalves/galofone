# Training

Linux with an NVIDIA card and `pip install -e ".[train]"`. Training Galo takes about 30 GB of GPU memory. Every step can be
stopped and started again. `D` is a working folder.

```bash
python -m galofone.pack     $D/falar/data                          # audio with direct access, beside each parquet file
python -m galofone.rooms    2000 $D/rooms.npy                      # simulated meeting rooms
python -m galofone.sets     --data $D/falar/data --split dev  --rooms $D/measured.txt --out $D/sets --n 200
python -m galofone.sets     --data $D/falar/data --split test --rooms $D/measured.txt --out $D/sets --n 200
python -m galofone.label    $TEACHER 'train_*' $D/labels.jsonl --data $D/falar/data
python -m galofone.select   $D/labels.jsonl --out $D/chosen.jsonl --apart $D/falar/data --aside $D/aside.json
python -m galofone.talk     $D/chosen.jsonl $D/talk.jsonl --hours 400 --gaps $D/gaps.json
python -m galofone.train    --init $NANO --train $D/chosen.jsonl --rooms $D/rooms.npy --sounds $D/sounds.txt \
                            --sets $D/sets/dev-clean.json $D/sets/dev-far.json --out $D/run --step-size 3e-4 --every 200
python -m galofone.average  $NANO_HF $D/mix $D/run/2000 $D/run/2200 $D/run/2400 --share 0.6 0.8 1
python -m galofone.evaluate $D/mix-0.8 $D/sets/test-clean.json $D/sets/test-far.json --out $D/eval
python -m galofone.compare  $D/eval-nano/test-far.json $D/eval/test-far.json $D/sets/test-far.json
python -m galofone.export   $NANO_HF nano-BF16.gguf $D/mix-0.8 galo-BF16.gguf
```

`$NANO_HF` is Nano loaded and saved once with Transformers, so that its weights carry the same names as the trained ones.
`measured.txt` and `sounds.txt` list the measured rooms and the point-source noises of OpenSLR 28, one path a line.

`aside.json` holds the voices and sittings of the tests: without it they are trained on. `gaps.json` is a list of seconds between one person and the
next. `talk` needs voices with several recordings under 6 s, which parliament hardly has: add podcasts or other speech first, and train on both files joined.

Before a long run, read twenty labels as the model gets them. One of our runs taught for an hour that a conversation ends with its first
person, and no error said so; `galofone.train` now stops if a mark is lost.

## Making it small

```bash
python -m galofone.train --squeeze 135 --init $D/mix-0.8 --train $D/chosen.jsonl --rooms $D/rooms.npy --sounds $D/sounds.txt \
                         --sets $D/sets/dev-clean.json $D/sets/dev-far.json --out $D/small --step-size 3e-4
```

This first measures what each matrix tolerates, which takes several minutes, and writes the choice to `bits.json`. The checkpoints hold
the squeezed values in ordinary files: the compact file for phones does not exist yet.

If training makes things worse, `python -m galofone.diagnose` compares step sizes on speech kept aside in a few minutes.
