from dataclasses import dataclass
import numpy as np

A_UP, A_DOWN, A_LEFT, A_RIGHT, A_EAT, A_HIDE = range(6)

@dataclass
class Agent:
    x: int
    y: int
    energy: float
    health: float
    hidden: float
    brain_id: int

@dataclass
class WorldState:
    w: int
    h: int
    food: np.ndarray
    danger: np.ndarray
    agents: list

def spawn_world(w: int, h: int, n_agents: int, rng: np.random.Generator) -> WorldState:
    food = rng.random((h, w)) * 0.6
    danger = rng.random((h, w)) * 0.4

    danger[:, w//2:] += 0.3
    food[:, w//3:2*w//3] += 0.4
    food = np.clip(food, 0, 1)
    danger = np.clip(danger, 0, 1)

    agents = []
    for i in range(n_agents):
        x = int(rng.integers(0, w))
        y = int(rng.integers(0, h))
        agents.append(Agent(x=x, y=y, energy=1.0, health=1.0, hidden=0.0, brain_id=i))
    return WorldState(w=w, h=h, food=food, danger=danger, agents=agents)

def step_world(ws: WorldState, actions: list, rng: np.random.Generator):
    ws.food = np.clip(ws.food + 0.002, 0, 1)

    for agent, a in zip(ws.agents, actions):
        agent.energy -= 0.004
        agent.hidden = max(0.0, agent.hidden - 0.02)

        if a == A_UP: agent.y = (agent.y - 1) % ws.h
        elif a == A_DOWN: agent.y = (agent.y + 1) % ws.h
        elif a == A_LEFT: agent.x = (agent.x - 1) % ws.w
        elif a == A_RIGHT: agent.x = (agent.x + 1) % ws.w
        elif a == A_EAT:
            amt = min(0.25, ws.food[agent.y, agent.x])
            ws.food[agent.y, agent.x] -= amt
            agent.energy = min(1.5, agent.energy + amt * 1.2)
        elif a == A_HIDE:
            agent.hidden = min(1.0, agent.hidden + 0.35)

        d = ws.danger[agent.y, agent.x]
        effective = d * (1.0 - 0.7*agent.hidden)
        if rng.random() < effective * 0.08:
            agent.health -= 0.15

        if agent.energy <= 0:
            agent.health -= 0.05

    ws.agents = [a for a in ws.agents if a.health > 0]

def obs_for_agent(ws: WorldState, agent: Agent) -> np.ndarray:
    d = ws.danger[agent.y, agent.x]
    f = ws.food[agent.y, agent.x]
    return np.array([d, f, agent.energy/1.5, agent.health, agent.hidden, agent.x/ws.w, agent.y/ws.h], dtype=np.float32)
