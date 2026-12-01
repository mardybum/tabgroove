// Plays stereo frames that LMMS's AudioWeb thread writes into a ring buffer in shared wasm memory.
class LmmsOut extends AudioWorkletProcessor {
  constructor(o) {
    super();
    const p = o.processorOptions;
    this.ring = new Float32Array(p.sab, p.ringPtr, p.len * 2);
    this.idx = new Uint32Array(p.sab, p.idxPtr, 2);
    this.len = p.len; this.frames = 0; this.sumsq = 0; this.under = 0; this.n = 0; this.stopped = false;
    // after 'stop' the ring belongs to the next device instance: never touch the read index again
    this.port.onmessage = (e) => { if (e.data === 'stop') this.stopped = true; };
  }
  process(_in, outs) {
    if (this.stopped) return false;
    const L = outs[0][0], R = outs[0][1] || outs[0][0];
    const w = Atomics.load(this.idx, 0); let r = Atomics.load(this.idx, 1);
    if (((w - r) >>> 0) > this.len) r = w;   // indices from different device instances: resync
    for (let i = 0; i < L.length; i++) {
      if (r !== w) {
        const j = (r % this.len) * 2, a = this.ring[j], b = this.ring[j + 1];
        L[i] = a; R[i] = b; this.sumsq += a * a + b * b; this.frames++; r = (r + 1) >>> 0;
      } else { L[i] = 0; R[i] = 0; this.under++; }
    }
    Atomics.store(this.idx, 1, r);
    if (++this.n % 50 === 0)
      this.port.postMessage({ frames: this.frames, rms: Math.sqrt(this.sumsq / Math.max(1, 2 * this.frames)), underruns: this.under });
    return true;
  }
}
registerProcessor('lmms-out', LmmsOut);
