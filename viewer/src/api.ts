const HTTP = (import.meta.env.VITE_BACKEND_HTTP_URL as string) || "http://localhost:8000";
const WS_BASE = (import.meta.env.VITE_BACKEND_WS_URL as string) || "ws://localhost:8000";

export async function fetchCheckpoints() {
  const r = await fetch(`${HTTP}/api/checkpoints?limit=200`);
  return await r.json();
}

export async function fetchMessages(iteration: number, limit: number = 5000) {
  const r = await fetch(`${HTTP}/api/messages?iteration=${iteration}&limit=${limit}`);
  return await r.json();
}

export function connectSession(onMsg: (data: any) => void) {
  const ws = new WebSocket(`${WS_BASE}/ws/session`);
  ws.onmessage = (ev) => onMsg(JSON.parse(ev.data));
  return ws;
}
