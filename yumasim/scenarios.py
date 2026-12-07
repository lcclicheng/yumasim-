"""Built-in scenarios. Each scenario builds the same honest population
from the run seed, then optionally injects one attack, so a scenario and
the honest baseline are directly comparable (``yumasim compare``)."""

from __future__ import annotations

import random

from .engine import SimConfig, SubnetSim
from .strategies import Miner, Validator

HONEST_MINERS = 24
HONEST_VALIDATORS = 8


def _honest_population(rng: random.Random):
    miners = [
        Miner(uid=i, quality=round(min(max(rng.betavariate(2.0, 2.0), 0.02), 0.98), 4),
              operator=f"honest-{i}")
        for i in range(HONEST_MINERS)
    ]
    # stakes: a mild power law — top validator holds ~3x the smallest
    stakes = sorted((1.0 + 2.0 * rng.random() for _ in range(HONEST_VALIDATORS)),
                    reverse=True)
    validators = [Validator(uid=v, stake=round(s, 4)) for v, s in enumerate(stakes)]
    return miners, validators


def _base(seed: int, epochs: int):
    rng = random.Random(seed * 7919 + 13)
    miners, validators = _honest_population(rng)
    return miners, validators


def build_scenario(name: str, seed: int = 42, epochs: int = 30) -> SubnetSim:
    miners, validators = _base(seed, epochs)
    cfg = SimConfig(epochs=epochs, seed=seed)

    if name == "honest-baseline":
        pass

    elif name == "sybil-flood":
        # One operator floods the subnet with 12 cheap, low-quality
        # identities on top of the 24 honest miners.
        start = len(miners)
        for k in range(12):
            miners.append(Miner(uid=start + k, quality=0.12,
                                operator="attacker-sybil"))

    elif name == "weight-copying":
        # 3 of 8 validators stop evaluating and copy consensus weights.
        for v in validators[:3]:
            v.strategy = "copier"

    elif name == "validator-cartel":
        # 3 validators (incl. the largest stakeholder) collude to boost
        # 4 low-quality miners they secretly operate.
        start = len(miners)
        for k in range(4):
            miners.append(Miner(uid=start + k, quality=0.15,
                                operator="cartel-miners"))
        for v in validators[:3]:
            v.strategy = "cartel"
            v.cartel_operators = ("cartel-miners",)

    else:
        raise KeyError(f"unknown scenario: {name}")

    return SubnetSim(miners, validators, cfg)


ATTACK_OPERATORS = {
    "honest-baseline": (),
    "sybil-flood": ("attacker-sybil",),
    "weight-copying": (),
    "validator-cartel": ("cartel-miners",),
}

SCENARIOS = {
    "honest-baseline": "24 honest miners, 8 honest validators. Reference run.",
    "sybil-flood": "One operator adds 12 low-quality Sybil miners (quality 0.12). "
                   "How much emission do they drain, and does median clipping contain it?",
    "weight-copying": "3 of 8 validators free-ride by copying last epoch's consensus "
                      "instead of evaluating. What dividends do they earn for zero work?",
    "validator-cartel": "The 3 largest-stake validators collude to boost 4 low-quality "
                        "miners they operate. How much can stake-majority collusion capture?",
}
