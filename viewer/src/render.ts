export type Agent = { id:number; x:number; y:number; e:number; hp:number };
export type MsgEvent = { agent_id:number; x:number; y:number; m:number[] };

function clamp(x:number){ return Math.max(0, Math.min(255, x)); }

export function msgToRGB(m: number[]) {
  const r = Math.floor((m[0] ?? 0) * 127 + 128);
  const g = Math.floor((m[1] ?? 0) * 127 + 128);
  const b = Math.floor((m[2] ?? 0) * 127 + 128);
  return `rgb(${clamp(r)},${clamp(g)},${clamp(b)})`;
}

function pastelFromId(id:number){
  const r = (id * 97) % 255;
  const g = (id * 57) % 255;
  const b = (id * 23) % 255;
  const pr = Math.floor((r + 255) / 2);
  const pg = Math.floor((g + 255) / 2);
  const pb = Math.floor((b + 255) / 2);
  return `rgb(${pr},${pg},${pb})`;
}

function drawGrid(ctx: CanvasRenderingContext2D, w:number, h:number, cell:number, ox:number, oy:number) {
  ctx.save();
  ctx.strokeStyle = "rgba(255,255,255,0.06)";
  ctx.lineWidth = 1;
  for (let x=0; x<=w; x++){
    ctx.beginPath();
    ctx.moveTo(ox + x*cell, oy);
    ctx.lineTo(ox + x*cell, oy + h*cell);
    ctx.stroke();
  }
  for (let y=0; y<=h; y++){
    ctx.beginPath();
    ctx.moveTo(ox, oy + y*cell);
    ctx.lineTo(ox + w*cell, oy + y*cell);
    ctx.stroke();
  }
  ctx.restore();
}

export function draw(

  ctx: CanvasRenderingContext2D,
  w:number, h:number,
  agents: Agent[],
  msg: MsgEvent[],
  followId: number | null
) {
  const cw = ctx.canvas.width;
  const ch = ctx.canvas.height;
  ctx.clearRect(0,0,cw,ch);

  let camX = 0, camY = 0;
  const fa = followId == null ? null : agents.find(a=>a.id===followId);
  if (fa) { camX = fa.x - w/2; camY = fa.y - h/2; }

  const cell = Math.floor(Math.min(cw / w, ch / h));
  const ox = (cw - w*cell)/2;
  const oy = (ch - h*cell)/2;

  drawGrid(ctx, w, h, cell, ox, oy);

  if (!agents.length) {
  ctx.fillStyle = "rgba(255,255,255,0.65)";
  ctx.font = "14px system-ui, sans-serif";
  ctx.fillText("No agents yet. Click Connect (top-left).", 20, 70);
}

  for (const a of agents) {
    const x = (a.x - camX) * cell + ox;
    const y = (a.y - camY) * cell + oy;

    ctx.beginPath();
    ctx.arc(x+cell/2, y+cell/2, cell*0.35, 0, Math.PI*2);
    ctx.fillStyle = pastelFromId(a.id);
    ctx.fill();

    ctx.fillStyle = "rgba(0,0,0,0.25)";
    ctx.fillRect(x, y-6, cell, 4);
    ctx.fillStyle = "rgba(255,255,255,0.8)";
    ctx.fillRect(x, y-6, cell * Math.max(0, Math.min(1, a.hp)), 4);

    if (followId === a.id) {
      ctx.strokeStyle = "rgba(255,255,255,0.9)";
      ctx.lineWidth = 2;
      ctx.stroke();
    }
  }

  for (const e of msg) {
    const x = (e.x - camX) * cell + ox;
    const y = (e.y - camY) * cell + oy;
    ctx.beginPath();
    ctx.arc(x+cell/2, y+cell/2 - cell*0.55, cell*0.20, 0, Math.PI*2);
    ctx.fillStyle = msgToRGB(e.m);
    ctx.fill();
  }
}
