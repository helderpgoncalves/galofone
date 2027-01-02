// node --test web/test.mjs, after ./get-models.sh: a real sentence becomes text, whole or as it arrives, and silence stays silent.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { gunzipSync } from "node:zlib";
import { Engine, text } from "./engine.js";

const read = (f) => readFileSync(new URL(f, import.meta.url));
const engine = new Engine(
  read("../models/tinyasr.wasm"),
  gunzipSync(read("../models/pintainho.tzf.gz")),
  gunzipSync(read("../models/silero_vad.onnx.gz")),
);

function wav(bytes) {
  let at = 12;
  while (bytes.toString("latin1", at, at + 4) !== "data") at += 8 + bytes.readUInt32LE(at + 4);
  return Float32Array.from({ length: bytes.readUInt32LE(at + 4) / 2 }, (_, i) => bytes.readInt16LE(at + 8 + 2 * i) / 32768);
}

async function whole(sound) {
  const words = [];
  await engine.file(sound, (w) => words.push(...w));
  return text(words);
}

function arriving(sound) {
  const live = engine.live(), events = [];
  for (let i = 0; i < sound.length; i += 1600) events.push(...live.push(sound.slice(i, i + 1600)));
  events.push(...live.finish());
  return events.flatMap((e) => (e.type === "commit" ? [text(e.words)] : [])).join(" ");
}

const speech = wav(read("../tests/fala.wav")), silence = new Float32Array(48000);

test("speech", async () => {
  for (const line of [await whole(speech), arriving(speech)]) assert.ok(line.split(" ").length >= 3, line);
});
test("silence", async () => {
  for (const line of [await whole(silence), arriving(silence)]) assert.equal(line, "");
});
