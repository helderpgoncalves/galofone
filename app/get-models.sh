#!/bin/sh
# The files that go inside the program. `start` takes the model Pintainho was trained from, to work on the code without ours.
set -eu
cd "$(dirname "$0")"
mkdir -p models
theirs=https://raw.githubusercontent.com/dkaraush/tinyasr/388ffb2eb7d3ba39d9c6b39272f2d6a47b1dc454/models
get() {
    [ -f "models/$1" ] || curl -fL --retry 3 -o "models/$1" "$2"
    python3 - "models/$1" "$3" <<'P'
import hashlib, sys
path, want = sys.argv[1:]
got = hashlib.sha256(open(path, "rb").read()).hexdigest()
sys.exit(None if got == want else f"{path}: {got} is not the file expected. Delete it and try again.")
P
}
get silero_vad.onnx.gz $theirs/silero_vad.onnx.gz 4f4fd094f7d05a852d037c5c190c91fd2c0b87047f4f788da63ad7322e7fbc13
web=${theirs%models}web
get tinyasr.wasm $web/tinyasr.wasm feaf674f85b66ff80243397f3c10f103d5eef92ffae277490601ea45af2eb0e7
get tinyasr-relaxed.wasm $web/tinyasr-relaxed.wasm 02f5b68c069a71596817992adfdfeb1657e979b39fdb9463c48ecbef7acf1e1d
if [ "${1:-}" = start ]; then
    get pintainho.tzf.gz $theirs/en-es-it-pt.tzf.gz 7f2dcfcf16abd076769291aff538afa48ae08697c1ec69b90c7b9896f28b2e20
else
    echo "Pintainho is not released yet: use ./get-models.sh start" >&2
    exit 1
fi
