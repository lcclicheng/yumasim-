"""Command line interface.

  yumasim list                          list built-in scenarios
  yumasim run <scenario> [--epochs N] [--seed S] [--json FILE]
  yumasim compare <scenario>            attack scenario vs honest baseline
"""

from __future__ import annotations

import argparse
import json
import sys

from .metrics import summarise
from .scenarios import ATTACK_OPERATORS, SCENARIOS, build_scenario


def _fmt_pct(x: float) -> str:
    return f"{x * 100:5.1f}%"


def _print_summary(name: str, metrics: dict) -> None:
    print(f"Scenario: {name}")
    print(f"  epochs={metrics['epochs']}  miners={metrics['miners']}  "
          f"validators={metrics['validators']}")
    print(f"  quality<->emission correlation : {metrics['quality_correlation']:+.3f}"
          "   (1.0 = pay tracks quality perfectly)")
    print(f"  emissions to top-quality quartile: {_fmt_pct(metrics['top_quartile_quality_share'])}")
    print(f"  miner emission Gini              : {metrics['miner_emission_gini']:.3f}")
    if metrics["attacker_miner_share"] > 0:
        print(f"  attacker miner emission share    : {_fmt_pct(metrics['attacker_miner_share'])}"
              "   <-- extracted by gaming")
    if metrics["copier_dividend_share"] > 0:
        print(f"  copier validator dividend share  : {_fmt_pct(metrics['copier_dividend_share'])}"
              f"   (evaluations performed: {metrics['copier_evaluations']},"
              f" honest validators: {metrics['honest_evaluations']})")


def _run_one(name: str, seed: int, epochs: int) -> dict:
    sim = build_scenario(name, seed=seed, epochs=epochs)
    result = sim.run()
    return summarise(result, ATTACK_OPERATORS.get(name, ()))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="yumasim",
                                     description="Bittensor subnet incentive simulator")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="list built-in scenarios")

    p_run = sub.add_parser("run", help="run one scenario")
    p_run.add_argument("scenario", choices=sorted(SCENARIOS))
    p_run.add_argument("--epochs", type=int, default=30)
    p_run.add_argument("--seed", type=int, default=42)
    p_run.add_argument("--json", metavar="FILE", help="write metrics JSON to FILE")

    p_cmp = sub.add_parser("compare", help="attack scenario vs honest baseline")
    p_cmp.add_argument("scenario", choices=sorted(SCENARIOS))
    p_cmp.add_argument("--epochs", type=int, default=30)
    p_cmp.add_argument("--seed", type=int, default=42)
    p_cmp.add_argument("--json", metavar="FILE", help="write metrics JSON to FILE")

    args = parser.parse_args(argv)

    if args.command == "list":
        for name, desc in SCENARIOS.items():
            print(f"{name:18s} {desc}")
        return 0

    if args.command == "run":
        metrics = _run_one(args.scenario, args.seed, args.epochs)
        _print_summary(args.scenario, metrics)
        payload = {"scenario": args.scenario, "seed": args.seed, "metrics": metrics}
    else:  # compare
        baseline = _run_one("honest-baseline", args.seed, args.epochs)
        attack = _run_one(args.scenario, args.seed, args.epochs)
        _print_summary("honest-baseline", baseline)
        print()
        _print_summary(args.scenario, attack)
        print()
        print("Delta (attack - baseline):")
        print(f"  quality correlation : {attack['quality_correlation'] - baseline['quality_correlation']:+.3f}")
        print(f"  top-quartile share  : {_fmt_pct(attack['top_quartile_quality_share'] - baseline['top_quartile_quality_share'])}")
        print(f"  emission Gini       : {attack['miner_emission_gini'] - baseline['miner_emission_gini']:+.3f}")
        payload = {"scenario": args.scenario, "seed": args.seed,
                   "baseline": baseline, "attack": attack}

    if getattr(args, "json", None):
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2)
        print(f"\nmetrics written to {args.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
