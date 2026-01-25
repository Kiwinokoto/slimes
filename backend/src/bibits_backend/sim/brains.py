from dataclasses import dataclass
import numpy as np

@dataclass
class Brain:
    """Tiny 'brain' for MVP: random linear policy + message head.
    Replace later with PyTorch/RNN and real evolution."""
    w_act: np.ndarray  # (obs_dim, n_actions)
    w_msg: np.ndarray  # (obs_dim, msg_dim)

    def act_and_msg(self, obs: np.ndarray):
        logits = obs @ self.w_act
        a = int(np.argmax(logits + 0.05*np.random.randn(*logits.shape)))
        msg = np.tanh(obs @ self.w_msg)
        emit = (obs[0] > 0.5) or (np.random.rand() < 0.02)
        return a, (msg if emit else None)

def random_brain(obs_dim: int, n_actions: int, msg_dim: int, rng: np.random.Generator) -> Brain:
    return Brain(
        w_act=rng.normal(0, 0.5, size=(obs_dim, n_actions)),
        w_msg=rng.normal(0, 0.5, size=(obs_dim, msg_dim)),
    )
