import "./style.css";
import { fetchCheckpoints, fetchMessages } from "./api";
import { draw } from "./render";
import { beepFromVector } from "./audio";

const canvas = document.getElementById("c") as HTMLCanvasElement;
const ctx = canvas.getContext("2d")!;

function resize() {
  canvas.width = window.innerWidth;
  canvas.height = window.innerHeight;
}
window.addEventListener("resize", resize);
resize();

const latestEl = document.getElementById("latest") as HTMLDivElement;
const statusEl = document.getElementById("status") as HTMLDivElement;
const genInput = document.getElementById("gen") as HTMLInputElement;
const genLabel = document.getElementById("genLabel") as HTMLDivElement;
const speedInput = document.getElementById("speed") as HTMLInputElement;
const playBtn = document.getElementById("play") as HTMLButtonElement;

let speed = 1.0;
speedInput.oninput = () => { speed = Number(speedInput.value || "1"); };

let checkpoints: {iteration:number; created_at:string}[] = [];
let selectedIdx = 0; // 0 = oldest (gen 1)
let replayTimer: number | null = null;

let last: any = { w: 64, h: 40, agents: [], msg: [] };

function setStatus(s: string) { statusEl.textContent = s; }

function stopReplay() {
  if (replayTimer != null) { window.clearInterval(replayTimer); replayTimer = null; }
}

function syncGenUI() {
  const total = Math.max(1, checkpoints.length);
  genInput.min = "1";
  genInput.max = String(total);
  const gen = Math.min(total, Math.max(1, Number(genInput.value || "1")));
  genInput.value = String(gen);
  selectedIdx = gen - 1;
  genLabel.textContent = `#${gen}`;
}

async function refreshCheckpoints() {
  // backend returns newest first; we want oldest->newest for "generation" slider
  const cps = await fetchCheckpoints();
  checkpoints = (cps || []).slice().reverse();
  const total = checkpoints.length;
  if (total) {
    const newest = checkpoints[total-1];
    latestEl.textContent = `Latest: iter ${newest.iteration} (${total} generations)`;
    // default to generation 1 unless user already moved it
    if (!genInput.dataset.touched) {
      genInput.value = "1";
    } else {
      // keep within bounds
      genInput.value = String(Math.min(total, Math.max(1, Number(genInput.value||"1"))));
    }
  } else {
    latestEl.textContent = "Latest: (no checkpoints yet)";
    genInput.value = "1";
  }
  syncGenUI();
}

genInput.oninput = () => {
  genInput.dataset.touched = "1";
  syncGenUI();
};

async function startReplay() {
  stopReplay();

  if (!checkpoints.length) {
    setStatus("No checkpoints yet (trainer still warming up).");
    return;
  }

  const cp = checkpoints[selectedIdx];
  setStatus(`Loading gen #${selectedIdx+1} (iter ${cp.iteration})…`);
  const payload = await fetchMessages(cp.iteration, 6000);
  const events = payload.events || [];

  if (!events.length) {
    setStatus("This checkpoint has no events yet. Pick a later generation.");
    last = { ...last, agents: [], msg: [] };
    return;
  }

  // Group by t
  const byT = new Map<number, any[]>();
  let maxT = 0;
  for (const e of events) {
    const t = Number(e.t ?? 0);
    if (!byT.has(t)) byT.set(t, []);
    byT.get(t)!.push(e);
    if (t > maxT) maxT = t;
  }

  const agentPos = new Map<number, {x:number,y:number}>();
  let t = 0;

  const tickMs = () => Math.max(18, 110 / Math.max(0.2, speed));
  setStatus(`Playing gen #${selectedIdx+1} (speed x${speed.toFixed(2)})`);

  replayTimer = window.setInterval(() => {
    const evs = byT.get(t) || [];
    const msg = [];
    for (const e of evs) {
      const id = Number(e.agent_id ?? e.id ?? 0);
      const x = Number(e.x ?? 0);
      const y = Number(e.y ?? 0);
      agentPos.set(id, {x,y});

      const m = Array.isArray(e.m) ? e.m.map((v:any)=>Number(v ?? 0))
        : [e.m0,e.m1,e.m2,e.m3,e.m4,e.m5,e.m6,e.m7].map((v:any)=>Number(v ?? 0));

      msg.push({ agent_id: id, x, y, m });
      beepFromVector(m);
    }

    const agents = [];
    for (const [id, pos] of agentPos.entries()) {
      agents.push({ id, x: pos.x, y: pos.y, e: 1.0, hp: 1.0 });
    }

    last = { w: last.w, h: last.h, agents, msg };
    t = (t + 1) % (maxT + 1);
  }, tickMs());
}

playBtn.onclick = () => {
  startReplay().catch((e) => {
    console.error(e);
    setStatus(`Play failed: ${String(e)}`);
  });
};

// poll to update "Latest" + total generations
setInterval(() => { refreshCheckpoints().catch(()=>{}); }, 1500);

refreshCheckpoints()
  .then(() => setStatus("Ready"))
  .catch((e) => { console.warn(e); setStatus("Backend not reachable"); latestEl.textContent = "Backend not reachable"; });

function loop() {
  draw(ctx, last.w, last.h, last.agents, last.msg, null);
  requestAnimationFrame(loop);
}
loop();
