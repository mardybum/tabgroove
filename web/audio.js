// Glue between LMMS's AudioWeb device (C++) and the AudioWorklet. Exposes stats on globalThis.lmmsAudio.
// start() is async and may be overtaken by stop()/start() (LMMS swaps devices around an export):
// every start gets a generation number and gives up if a newer start or a stop came in meanwhile.
globalThis.lmmsAudio = { frames: 0, rms: 0, underruns: 0, state: 'idle', starts: 0, t: {} };
const lmmsT = (k) => { globalThis.lmmsAudio.t[k] = Math.round(performance.now()); };  // diagnostics for the known issue "Firefox sometimes without sound" (README)
globalThis.lmmsWebAudio = {
  ctx: null, node: null, gen: 0, listening: false,
  resume() {
    const ctx = this.ctx;
    if (ctx) ctx.resume().then(() => { globalThis.lmmsAudio.state = ctx.state; }).catch(() => {});
  },
  async start(sab, ringPtr, idxPtr, len, rate) {
    const a = globalThis.lmmsAudio, gen = ++this.gen;
    a.starts++; lmmsT('start'); a.state = 'starting';
    this.teardown();
    if (!this.listening) {   // one listener for the page's lifetime, it resumes whatever context is current
      ['pointerdown', 'keydown'].forEach(ev => document.addEventListener(ev, () => this.resume(), { capture: true }));
      this.listening = true;
    }
    try {
      const ctx = new AudioContext({ sampleRate: rate, latencyHint: 'playback' });
      lmmsT('ctx'); a.ctxState = ctx.state;
      await ctx.audioWorklet.addModule('lmms-audio-worklet.js');
      lmmsT('module');
      if (gen !== this.gen) { ctx.close(); return; }
      const node = new AudioWorkletNode(ctx, 'lmms-out', { outputChannelCount: [2],
        processorOptions: { sab, ringPtr, idxPtr, len } });
      node.port.onmessage = (e) => Object.assign(a, e.data);
      node.connect(ctx.destination);
      this.ctx = ctx; this.node = node; delete a.error; lmmsT('node'); a.state = ctx.state;
      this.resume();
    } catch (e) { if (gen === this.gen) { a.error = String(e); a.state = 'error'; } console.error('lmms audio', e); }
  },
  teardown() {
    if (this.node) { this.node.port.postMessage('stop'); this.node.disconnect(); this.node = null; }
    if (this.ctx) { this.ctx.close().catch(() => {}); this.ctx = null; }
  },
  stop() { ++this.gen; this.teardown(); globalThis.lmmsAudio.state = 'stopped'; },
};
