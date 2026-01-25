let ctx: AudioContext | null = null;

export function beepFromVector(v: number[]) {
  if (!ctx) ctx = new AudioContext();
  const t = ctx.currentTime;

  const osc = ctx.createOscillator();
  const gain = ctx.createGain();

  const base = 220;
  const p = v[0] ?? 0;
  osc.frequency.value = base * Math.pow(2, p);

  gain.gain.setValueAtTime(0.0001, t);
  gain.gain.exponentialRampToValueAtTime(0.12, t + 0.01);
  gain.gain.exponentialRampToValueAtTime(0.0001, t + 0.15);

  osc.connect(gain).connect(ctx.destination);
  osc.start(t);
  osc.stop(t + 0.16);
}
