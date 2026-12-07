"""Outcome metrics: did the mechanism pay for quality, and what did
attackers manage to extract?"""

from __future__ import annotations

from .engine import SimResult


def pearson(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    if n == 0:
        return 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    vx = sum((x - mx) ** 2 for x in xs)
    vy = sum((y - my) ** 2 for y in ys)
    if vx <= 0 or vy <= 0:
        return 0.0
    return cov / (vx ** 0.5 * vy ** 0.5)


def gini(values: list[float]) -> float:
    """Gini coefficient in [0, 1]; 0 = perfectly equal."""
    vals = sorted(values)
    n = len(vals)
    total = sum(vals)
    if n == 0 or total <= 0:
        return 0.0
    weighted = sum((i + 1) * v for i, v in enumerate(vals))
    return (2 * weighted) / (n * total) - (n + 1) / n


def summarise(result: SimResult, attacker_operators: tuple = ()) -> dict:
    """Compute the headline metrics for one finished run."""
    miner_emissions = result.cumulative_miner_emissions()
    validator_emissions = result.cumulative_validator_emissions()
    qualities = [m.quality for m in result.miners]
    total_miner = sum(miner_emissions) or 1.0
    total_val = sum(validator_emissions) or 1.0

    # emissions captured by the top-quality quartile of miners
    ranked = sorted(range(len(qualities)), key=lambda i: qualities[i], reverse=True)
    top_k = max(1, len(ranked) // 4)
    top_share = sum(miner_emissions[i] for i in ranked[:top_k]) / total_miner

    attacker_share = 0.0
    if attacker_operators:
        attacker_share = sum(
            miner_emissions[i]
            for i, m in enumerate(result.miners)
            if m.operator in attacker_operators
        ) / total_miner

    copier_share = 0.0
    copier_evals = 0
    honest_evals = 0
    for v, val in enumerate(result.validators):
        if val.strategy == "copier":
            copier_share += validator_emissions[v] / total_val
            copier_evals += val.evaluations
        if val.strategy == "honest":
            honest_evals += val.evaluations

    return {
        "epochs": result.config.epochs,
        "miners": len(result.miners),
        "validators": len(result.validators),
        "quality_correlation": pearson(qualities, miner_emissions),
        "top_quartile_quality_share": top_share,
        "miner_emission_gini": gini(miner_emissions),
        "attacker_miner_share": attacker_share,
        "copier_dividend_share": copier_share,
        "copier_evaluations": copier_evals,
        "honest_evaluations": honest_evals,
    }
