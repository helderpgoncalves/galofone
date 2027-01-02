registerProcessor(
  "microphone",
  class extends AudioWorkletProcessor {
    kept = new Float32Array(1600); // 0.1 s
    n = 0;
    process([[x]]) {
      for (const v of x ?? []) {
        this.kept[this.n++] = v;
        if (this.n === this.kept.length) {
          this.port.postMessage(this.kept.slice());
          this.n = 0;
        }
      }
      return true;
    }
  },
);
