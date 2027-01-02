const $ = (id) => document.getElementById(id);
const worker = new Worker("worker.js", { type: "module" });
let microphone = null;

const state = (text) => ($("state").textContent = text);
function free(yes) {
  $("talk").disabled = $("file").disabled = !yes;
  $("copy").disabled = !$("done").children.length;
}
function clear() {
  $("done").replaceChildren();
  $("open").textContent = "";
}

worker.onerror = () => state("Este navegador não consegue correr o modelo. Experimente uma versão mais recente.");
worker.onmessage = ({ data: m }) => {
  if (m.type === "loading") state(`A descarregar o modelo: ${Math.round(100 * m.part)}%`);
  if (m.type === "ready") {
    state("Pronto.");
    free(true);
  }
  if (m.type === "final") {
    const p = document.createElement("p");
    p.textContent = m.text;
    $("done").append(p);
    $("open").textContent = "";
  }
  if (m.type === "open") $("open").textContent = m.text;
  if (m.type === "part") state(`A escrever: ${Math.round(100 * m.part)}%`);
  if (m.type === "done") {
    $("open").textContent = "";
    state(m.took ? `${Math.round(m.seconds)} s de som escritos em ${m.took.toLocaleString("pt-PT", { maximumFractionDigits: 1 })} s.` : "Pronto.");
    if (!$("done").children.length) state("Não ouvi ninguém a falar.");
    free(true);
  }
  if (m.type === "error") {
    state(`Não foi possível: ${m.text}`);
    free(true);
  }
};
worker.postMessage({ type: "load" });

$("talk").onclick = async () => {
  if (microphone) {
    microphone.stream.getTracks().forEach((t) => t.stop());
    await microphone.context.close();
    microphone = null;
    $("talk").textContent = "Falar";
    free(false);
    worker.postMessage({ type: "stop" });
    return;
  }
  free(false);
  try {
    // the people across the table matter as much as the nearest one: nothing that silences them
    const stream = await navigator.mediaDevices.getUserMedia({
      audio: { channelCount: 1, echoCancellation: false, noiseSuppression: false, autoGainControl: false },
    });
    const context = new AudioContext({ sampleRate: 16000 });
    microphone = { stream, context };
    await context.audioWorklet.addModule("microphone.js");
    const node = new AudioWorkletNode(context, "microphone");
    node.port.onmessage = ({ data }) => worker.postMessage({ type: "sound", sound: data }, [data.buffer]);
    clear();
    worker.postMessage({ type: "start", light: /Mobi|Android/.test(navigator.userAgent) });
    context.createMediaStreamSource(stream).connect(node);
    $("talk").textContent = "Parar";
    $("talk").disabled = false;
    state("A ouvir…");
  } catch (e) {
    microphone?.stream.getTracks().forEach((t) => t.stop());
    microphone = null;
    state(`Sem microfone: ${e.message}`);
    free(true);
  }
};

$("file").onchange = async ({ target }) => {
  const [file] = target.files;
  if (!file) return;
  free(false);
  clear();
  state("A ler a gravação…");
  try {
    const sound = await new OfflineAudioContext(1, 1, 16000).decodeAudioData(await file.arrayBuffer());
    const one = new Float32Array(sound.length);
    for (let c = 0; c < sound.numberOfChannels; c++) sound.getChannelData(c).forEach((v, i) => (one[i] += v / sound.numberOfChannels));
    worker.postMessage({ type: "file", sound: one }, [one.buffer]);
  } catch {
    state("Não consegui ler esse ficheiro.");
    free(true);
  }
  target.value = "";
};

$("copy").onclick = async () => {
  await navigator.clipboard.writeText([...$("done").children].map((p) => p.textContent).join("\n"));
  state("Texto copiado.");
};
