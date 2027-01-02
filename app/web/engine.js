// Pintainho in a browser: the authors' WebAssembly build of TinyASR, with the same care for volume as src/sound.rs.
const RATE = 16000, LOUD = 0.7, MOST = 30;

export class Engine {
  constructor(wasm, model, silero) {
    const now = () => performance.now() / 1000;
    this.x = new WebAssembly.Instance(new WebAssembly.Module(wasm), { env: { now } }).exports;
    this.pt = this.#put(new TextEncoder().encode("pt\0"));
    this.error = this.x.tinyasr_alloc(512);
    const m = this.#put(model), v = this.#put(silero);
    this.model = this.#got(this.x.tinyasr_load(m, model.length, v, silero.length, this.error, 512));
    this.x.tinyasr_dealloc(m, model.length);
    this.x.tinyasr_dealloc(v, silero.length);
  }

  #put(bytes) {
    const p = this.x.tinyasr_alloc(bytes.length);
    new Uint8Array(this.x.memory.buffer).set(bytes, p);
    return p;
  }

  #string(p) {
    const m = new Uint8Array(this.x.memory.buffer);
    return new TextDecoder().decode(m.slice(p, m.indexOf(0, p)));
  }

  #got(p) {
    if (!p) throw new Error(this.#string(this.error));
    return p;
  }

  #give(sound, call) {
    const p = this.x.tinyasr_alloc(sound.length * 4);
    new Float32Array(this.x.memory.buffer, p, sound.length).set(sound);
    try {
      return call(p, sound.length);
    } finally {
      this.x.tinyasr_dealloc(p, sound.length * 4);
    }
  }

  /** A whole recording, 16 kHz. `words` gets them as they are ready, `part` how much is done, from 0 to 1. */
  async file(sound, words, part = () => {}) {
    let peak = 1e-6;
    for (const v of sound) peak = Math.max(peak, Math.abs(v));
    const gain = Math.min(LOUD / peak, MOST);
    const f = this.#got(this.x.tinyasr_file_new(this.model, this.pt, 0, this.error, 512));
    const ready = () => {
      for (let p; (p = this.x.tinyasr_file_next(f)); ) words(JSON.parse(this.#string(p)));
    };
    try {
      for (let i = 0; i < sound.length; i += 30 * RATE) {
        this.#give(sound.slice(i, i + 30 * RATE).map((v) => v * gain), (p, n) => this.x.tinyasr_file_push(f, p, n));
        ready();
        part(Math.min(1, i / sound.length));
        await new Promise((next) => setTimeout(next)); // let a message in
      }
      this.x.tinyasr_file_finish(f);
      ready();
    } finally {
      this.x.tinyasr_file_free(f);
    }
  }

  /** Somebody begins to speak: gives `push(sound)` and `finish()`, which return the events of tinyasr.h. `light` spares a phone. */
  live(light = false) {
    const s = this.#got(this.x.tinyasr_session_new(this.model, this.pt, this.x.tinyasr_clock(), 0, +light, this.error, 512));
    let peak = LOUD / 4;
    const push = (sound) => {
      const y = sound.map((v) => {
        peak = Math.max(peak * 0.9999913, Math.abs(v), LOUD / MOST);
        return (v * LOUD) / peak;
      });
      return JSON.parse(this.#string(this.#give(y, (p, n) => this.x.tinyasr_session_push(s, p, n))));
    };
    const finish = () => {
      const events = JSON.parse(this.#string(this.x.tinyasr_session_finish(s)));
      this.x.tinyasr_session_free(s);
      return events;
    };
    return { push, finish };
  }
}

export const text = (words) => words.reduce((t, w) => t + (t && !w.join ? " " : "") + w.text, "");
