import asyncio
import numpy as np
from ..config import settings
from ..sim.world import spawn_world, step_world, obs_for_agent
from ..sim.brains import random_brain
from .checkpointing import save_checkpoint

N_ACTIONS = 6
MSG_DIM = 8
OBS_DIM = 7

async def run_experiment_forever():
    rng = np.random.default_rng(1234)
    brains = [random_brain(OBS_DIM, N_ACTIONS, MSG_DIM, rng) for _ in range(settings.population_size)]

    iteration = 0
    msg_samples: list[dict] = []

    TRAIN_SLEEP = 0.002  # seconds; keeps CPU cool on dev machines

    while True:
        ws = spawn_world(settings.world_w, settings.world_h, n_agents=settings.population_size, rng=rng)
        for t in range(settings.max_steps_per_episode):
            if not ws.agents:
                break
            actions = []
            for ag in ws.agents:
                obs = obs_for_agent(ws, ag)
                a, msg = brains[ag.brain_id].act_and_msg(obs)
                actions.append(a)
                if msg is not None:
                    msg_samples.append({
                        "iteration": iteration,
                        "t": t,
                        "agent_id": ag.brain_id,
                        "x": ag.x, "y": ag.y,
                        **{f"m{i}": float(msg[i]) for i in range(MSG_DIM)},
                        "danger": float(obs[0]),
                        "food": float(obs[1]),
                        "energy": float(obs[2]),
                    })
            step_world(ws, actions, rng)
            iteration += 1

            if iteration % settings.checkpoint_every_steps == 0:
                keep = msg_samples[-5000:]
                await save_checkpoint(iteration, settings.world_w, settings.world_h, settings.population_size, keep)

        # Placeholder mutation (swap some brains)
        for i in range(len(brains)):
            if rng.random() < 0.05:
                brains[i] = random_brain(OBS_DIM, N_ACTIONS, MSG_DIM, rng)

        await asyncio.sleep(TRAIN_SLEEP)
