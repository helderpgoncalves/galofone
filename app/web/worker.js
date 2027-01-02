import { Engine, text } from "./engine.js";

let engine, session;

async function get(url, share) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${url}: ${r.status}`);
  const total = +r.headers.get("content-length"), parts = [];
  let got = 0;
  for (const reader = r.body.getReader(); ; ) {
    const { done, value } = await reader.read();
    if (done) break;
    parts.push(value);
    got += value.length;
    if (total) share?.(Math.min(1, got / total));
  }
  let blob = new Blob(parts);
  // some servers undo the compression on the way, others do not
  const [a, b] = new Uint8Array(await blob.slice(0, 2).arrayBuffer());
  if (a === 0x1f && b === 0x8b) blob = await new Response(blob.stream().pipeThrough(new DecompressionStream("gzip"))).blob();
  return new Uint8Array(await blob.arrayBuffer());
}

function show(events) {
  for (const e of events) {
    if (e.type === "commit" && e.words.length) postMessage({ type: "final", text: text(e.words), at: e.words[0].start });
    if (e.type === "partial") postMessage({ type: "open", text: [text(e.open), text(e.tail)].join(" ").trim() });
  }
}

const jobs = {
  async load() {
    const [fast, plain] = ["tinyasr-relaxed.wasm", "tinyasr.wasm"];
    let wasm = await get(fast);
    if (!WebAssembly.validate(wasm)) wasm = await get(plain);
    const [model, silero] = await Promise.all([get("pintainho.tzf.gz", (part) => postMessage({ type: "loading", part })), get("silero_vad.onnx.gz")]);
    engine = new Engine(wasm, model, silero);
    postMessage({ type: "ready" });
  },
  async file({ sound }) {
    const t = performance.now();
    let line = [];
    const say = () => line.length && postMessage({ type: "final", text: text(line), at: line[0].start });
    await engine.file(
      sound,
      (words) => {
        for (const w of words) {
          line.push(w);
          if (/[.?!]$/.test(w.text)) {
            say();
            line = [];
          }
        }
      },
      (part) => postMessage({ type: "part", part }),
    );
    say();
    postMessage({ type: "done", seconds: sound.length / 16000, took: (performance.now() - t) / 1000 });
  },
  start({ light }) {
    session = engine.live(light);
  },
  sound({ sound }) {
    if (session) show(session.push(sound));
  },
  stop() {
    if (session) show(session.finish());
    session = null;
    postMessage({ type: "done" });
  },
};

let last = Promise.resolve(); // one thing at a time, in the order asked
onmessage = ({ data }) => {
  last = last.then(() => jobs[data.type](data)).catch((e) => postMessage({ type: "error", text: e.message }));
};
