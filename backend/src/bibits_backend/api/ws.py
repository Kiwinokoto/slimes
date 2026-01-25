import asyncio, json
import numpy as np
from fastapi import WebSocket
from ..config import settings
from ..sim.world import spawn_world, step_world, obs_for_agent
from ..sim.brains import random_brain

N_ACTIONS = 6
MSG_DIM = 8
OBS_DIM = 7

async def stream_session(ws: WebSocket, world_w: int, world_h: int, pop_size: int, seed: int):
    rng = np.random.default_rng(seed)
    brains = [random_brain(OBS_DIM, N_ACTIONS, MSG_DIM, rng) for _ in range(pop_size)]
    state = spawn_world(world_w, world_h, n_agents=pop_size, rng=rng)

    dt = 1.0 / max(1, settings.stream_hz)

    while True:
        if not state.agents:
            state = spawn_world(world_w, world_h, n_agents=pop_size, rng=rng)

        actions = []
        msg_events = []
        for ag in state.agents:
            obs = obs_for_agent(state, ag)
            a, msg = brains[ag.brain_id].act_and_msg(obs)
            actions.append(a)
            if msg is not None:
                msg_events.append({"agent_id": ag.brain_id, "x": ag.x, "y": ag.y, "m": [float(x) for x in msg]})

        step_world(state, actions, rng)

        await ws.send_text(json.dumps({
            "w": state.w, "h": state.h,
            "agents": [{"id": a.brain_id, "x": a.x, "y": a.y, "e": a.energy, "hp": a.health} for a in state.agents],
            "msg": msg_events,
        }))
        await asyncio.sleep(dt)
