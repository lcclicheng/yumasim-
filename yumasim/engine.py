"""Simulation engine: a simplified but faithful Yuma Consensus model.

Per epoch:
  1. Every validator sets a weight vector over miners (see strategies.py).
  2. Yuma clipping: for each miner, validator weights above the
     stake-weighted median are clipped down to that median. This is the
     core anti-gaming device of Yuma Consensus — a minority of stake
     cannot push a miner's consensus weight above what the median
     staked validator is willing to give it.
  3. Consensus incentive = stake-weighted sum of clipped weights,
     normalised, then smoothed with an exponential moving average
     (as on-chain, where incentive is an EMA over tempos).
  4. Bonds: each validator's bond to a miner grows in proportion to
     (its weight for that miner) x (that miner's incentive); rows are
     renormalised. Dividends pay validators in proportion to how well
     their bonds align with realised incentive.
  5. Emissions split (Bittensor mainnet proportions): 41% to miners by
     incentive, 41% to validators by dividends, 18% to the subnet owner.

Everything is driven by one seeded ``random.Random`` so runs are fully
reproducible.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field

from .strategies import Miner, Validator, validator_weights

MINER_EMISSION_SHARE = 0.41
VALIDATOR_EMISSION_SHARE = 0.41
OWNER_EMISSION_SHARE = 0.18


def stake_weighted_median(values: list[float], stakes: list[float]) -> float:
    """Smallest value v such that cumulative stake of entries <= v
    reaches at least half of the total stake."""
    pairs = sorted(zip(values, stakes))
    half = sum(stakes) / 2.0
    cumulative = 0.0
    for value, stake in pairs:
        cumulative += stake
        if cumulative >= half:
            return value
    return pairs[-1][0]


@dataclass
class SimConfig:
    epochs: int = 30
    seed: int = 42
    noise: float = 0.08        # validator observation noise (std-dev)
    ema_alpha: float = 0.3     # incentive EMA smoothing factor
    emission_per_epoch: float = 1.0  # abstract tau units per epoch


@dataclass
class EpochRecord:
    epoch: int
    incentive: list[float]
    dividends: list[float]
    miner_emissions: list[float]
    validator_emissions: list[float]


@dataclass
class SimResult:
    config: SimConfig
    miners: list[Miner]
    validators: list[Validator]
    history: list[EpochRecord] = field(default_factory=list)

    @property
    def final_incentive(self) -> list[float]:
        return self.history[-1].incentive if self.history else []

    def cumulative_miner_emissions(self) -> list[float]:
        totals = [0.0] * len(self.miners)
        for rec in self.history:
            for i, e in enumerate(rec.miner_emissions):
                totals[i] += e
        return totals

    def cumulative_validator_emissions(self) -> list[float]:
        totals = [0.0] * len(self.validators)
        for rec in self.history:
            for v, e in enumerate(rec.validator_emissions):
                totals[v] += e
        return totals


class SubnetSim:
    def __init__(self, miners: list[Miner], validators: list[Validator],
                 config: SimConfig | None = None):
        self.miners = miners
        self.validators = validators
        self.config = config or SimConfig()
        self.rng = random.Random(self.config.seed)
        n, m = len(miners), len(validators)
        self._bonds = [[0.0] * n for _ in range(m)]
        self._incentive_ema = [0.0] * n
        self._last_consensus: list[float] | None = None

    # -- one epoch ------------------------------------------------------
    def step(self, epoch: int) -> EpochRecord:
        cfg = self.config
        n, m = len(self.miners), len(self.validators)
        stakes = [v.stake for v in self.validators]

        # 1. weight setting
        weights = [
            validator_weights(v, self.miners, self.rng, cfg.noise,
                              self._last_consensus)
            for v in self.validators
        ]

        # 2. Yuma clipping + consensus incentive
        raw = [0.0] * n
        for i in range(n):
            column = [weights[v][i] for v in range(m)]
            median = stake_weighted_median(column, stakes)
            for v in range(m):
                raw[i] += stakes[v] * min(column[v], median)
        total_raw = sum(raw)
        consensus = [r / total_raw for r in raw] if total_raw > 0 else [1.0 / n] * n

        # 3. incentive EMA
        a = cfg.ema_alpha
        self._incentive_ema = [
            a * c + (1 - a) * e for c, e in zip(consensus, self._incentive_ema)
        ]
        incentive_total = sum(self._incentive_ema)
        incentive = [x / incentive_total for x in self._incentive_ema]
        self._last_consensus = incentive

        # 4. bonds + dividends
        for v in range(m):
            row = self._bonds[v]
            for i in range(n):
                row[i] += weights[v][i] * incentive[i]
            row_total = sum(row)
            if row_total > 0:
                self._bonds[v] = [b / row_total for b in row]
        dividends_raw = [
            sum(self._bonds[v][i] * incentive[i] for i in range(n))
            for v in range(m)
        ]
        div_total = sum(dividends_raw)
        dividends = ([d / div_total for d in dividends_raw]
                     if div_total > 0 else [1.0 / m] * m)

        # 5. emissions
        e = cfg.emission_per_epoch
        record = EpochRecord(
            epoch=epoch,
            incentive=incentive,
            dividends=dividends,
            miner_emissions=[e * MINER_EMISSION_SHARE * x for x in incentive],
            validator_emissions=[e * VALIDATOR_EMISSION_SHARE * d for d in dividends],
        )
        return record

    def run(self) -> SimResult:
        result = SimResult(config=self.config, miners=self.miners,
                           validators=self.validators)
        for epoch in range(self.config.epochs):
            result.history.append(self.step(epoch))
        return result
