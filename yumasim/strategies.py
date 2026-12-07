"""Participant strategies: honest behaviour and gaming strategies.

Miner side: a miner is characterised by a latent *true quality* and an
operator id. Honest miners are independent operators; attack miners share
one operator id (a Sybil cluster or a cartel's miner fleet).

Validator side: a validator turns its (possibly strategic) view of miner
quality into a weight vector each epoch.

Strategies implemented
----------------------
honest       -- scores miners by noisy observation of true quality.
copier       -- free-rides: copies last epoch's consensus incentive as its
                weights instead of evaluating anyone (weight copying).
cartel       -- colludes: concentrates weight on cartel-owned miners,
                regardless of their quality.
lazy         -- sets near-uniform random weights (a validator that does
                the minimum to stay registered).
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field


@dataclass
class Miner:
    uid: int
    quality: float          # latent true quality in [0, 1]
    operator: str = "honest"  # operator id; shared id == same real owner


@dataclass
class Validator:
    uid: int
    stake: float
    strategy: str = "honest"          # honest | copier | cartel | lazy
    cartel_operators: tuple = ()      # operator ids boosted when strategy == "cartel"
    evaluations: int = 0              # how many miner evaluations it has performed
    last_weights: list = field(default_factory=list)


def honest_weights(validator: Validator, miners: list[Miner],
                   rng: random.Random, noise: float) -> list[float]:
    """Score each miner by noisy quality observation; normalise to sum 1."""
    scores = []
    for m in miners:
        observed = m.quality + rng.gauss(0.0, noise)
        scores.append(max(observed, 0.0))
        validator.evaluations += 1
    total = sum(scores)
    if total <= 0:
        return [1.0 / len(miners)] * len(miners)
    return [s / total for s in scores]


def copier_weights(validator: Validator, miners: list[Miner],
                   consensus: list[float] | None) -> list[float]:
    """Copy last epoch's consensus incentive; uniform on the first epoch."""
    if not consensus:
        return [1.0 / len(miners)] * len(miners)
    total = sum(consensus)
    if total <= 0:
        return [1.0 / len(miners)] * len(miners)
    return [c / total for c in consensus]


def cartel_weights(validator: Validator, miners: list[Miner],
                   rng: random.Random, noise: float,
                   boost: float = 0.85) -> list[float]:
    """Put `boost` of the weight mass on cartel miners, rest honest-style."""
    base = honest_weights(validator, miners, rng, noise)
    cartel_idx = [m.uid for m in miners if m.operator in validator.cartel_operators]
    if not cartel_idx:
        return base
    weights = [(1.0 - boost) * w for w in base]
    share = boost / len(cartel_idx)
    for i in cartel_idx:
        weights[i] += share
    total = sum(weights)
    return [w / total for w in weights]


def lazy_weights(validator: Validator, miners: list[Miner],
                 rng: random.Random) -> list[float]:
    raw = [rng.random() + 0.01 for _ in miners]
    total = sum(raw)
    return [r / total for r in raw]


def validator_weights(validator: Validator, miners: list[Miner],
                      rng: random.Random, noise: float,
                      consensus: list[float] | None) -> list[float]:
    if validator.strategy == "copier":
        return copier_weights(validator, miners, consensus)
    if validator.strategy == "cartel":
        return cartel_weights(validator, miners, rng, noise)
    if validator.strategy == "lazy":
        return lazy_weights(validator, miners, rng)
    return honest_weights(validator, miners, rng, noise)
