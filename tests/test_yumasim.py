"""Test suite for YumaSim (stdlib unittest — no external deps).

Run:  python3 -m unittest discover -s tests -v
"""

import unittest

from yumasim.engine import (MINER_EMISSION_SHARE, OWNER_EMISSION_SHARE,
                            VALIDATOR_EMISSION_SHARE, SubnetSim, SimConfig,
                            stake_weighted_median)
from yumasim.metrics import gini, pearson, summarise
from yumasim.scenarios import ATTACK_OPERATORS, SCENARIOS, build_scenario
from yumasim.strategies import Miner, Validator


class TestWeightedMedian(unittest.TestCase):
    def test_even_stakes(self):
        self.assertEqual(stake_weighted_median([0.1, 0.5, 0.9], [1, 1, 1]), 0.5)

    def test_heavy_stake_dominates(self):
        # the 10-stake validator's value is the median by weight
        self.assertEqual(stake_weighted_median([0.1, 0.9], [10, 1]), 0.1)

    def test_single(self):
        self.assertEqual(stake_weighted_median([0.3], [5]), 0.3)


class TestMetricsHelpers(unittest.TestCase):
    def test_pearson_perfect(self):
        self.assertAlmostEqual(pearson([1, 2, 3], [2, 4, 6]), 1.0)

    def test_gini_bounds(self):
        self.assertAlmostEqual(gini([1, 1, 1, 1]), 0.0)
        self.assertGreater(gini([0, 0, 0, 4]), 0.7)


class TestEngine(unittest.TestCase):
    def _tiny_sim(self, seed=1):
        miners = [Miner(uid=i, quality=q) for i, q in
                  enumerate([0.9, 0.6, 0.3, 0.1])]
        validators = [Validator(uid=0, stake=2.0), Validator(uid=1, stake=1.0)]
        return SubnetSim(miners, validators, SimConfig(epochs=5, seed=seed))

    def test_emission_split_sums(self):
        # 41/41/18 split of 1.0 unit per epoch
        self.assertAlmostEqual(
            MINER_EMISSION_SHARE + VALIDATOR_EMISSION_SHARE + OWNER_EMISSION_SHARE,
            1.0)
        result = self._tiny_sim().run()
        for rec in result.history:
            self.assertAlmostEqual(sum(rec.miner_emissions),
                                   MINER_EMISSION_SHARE, places=9)
            self.assertAlmostEqual(sum(rec.validator_emissions),
                                   VALIDATOR_EMISSION_SHARE, places=9)

    def test_incentive_normalised(self):
        result = self._tiny_sim().run()
        for rec in result.history:
            self.assertAlmostEqual(sum(rec.incentive), 1.0, places=9)
            self.assertAlmostEqual(sum(rec.dividends), 1.0, places=9)

    def test_determinism(self):
        a = self._tiny_sim(seed=7).run().cumulative_miner_emissions()
        b = self._tiny_sim(seed=7).run().cumulative_miner_emissions()
        self.assertEqual(a, b)

    def test_best_miner_earns_most(self):
        result = self._tiny_sim().run()
        emissions = result.cumulative_miner_emissions()
        self.assertEqual(emissions.index(max(emissions)), 0)  # quality 0.9


class TestScenarios(unittest.TestCase):
    def test_all_scenarios_run_and_summarise(self):
        for name in SCENARIOS:
            with self.subTest(scenario=name):
                result = build_scenario(name, seed=42, epochs=10).run()
                metrics = summarise(result, ATTACK_OPERATORS.get(name, ()))
                self.assertEqual(metrics["epochs"], 10)
                self.assertGreaterEqual(metrics["quality_correlation"], -1.0)
                self.assertLessEqual(metrics["quality_correlation"], 1.0)

    def test_honest_baseline_pays_for_quality(self):
        result = build_scenario("honest-baseline", seed=42, epochs=30).run()
        metrics = summarise(result)
        self.assertGreater(metrics["quality_correlation"], 0.7)
        # uniform-random pay would give the top quartile 25%; honest Yuma
        # pay must beat that clearly (observed ~0.36 for seed 42)
        self.assertGreater(metrics["top_quartile_quality_share"], 0.30)

    def test_sybil_attack_is_measured(self):
        result = build_scenario("sybil-flood", seed=42, epochs=30).run()
        metrics = summarise(result, ATTACK_OPERATORS["sybil-flood"])
        self.assertGreater(metrics["attacker_miner_share"], 0.0)
        self.assertLess(metrics["attacker_miner_share"], 0.34)  # contained, not total

    def test_copiers_do_no_work(self):
        result = build_scenario("weight-copying", seed=42, epochs=30).run()
        metrics = summarise(result)
        self.assertEqual(metrics["copier_evaluations"], 0)
        self.assertGreater(metrics["honest_evaluations"], 0)
        self.assertGreater(metrics["copier_dividend_share"], 0.0)

    def test_scenario_determinism(self):
        m1 = summarise(build_scenario("validator-cartel", seed=3, epochs=15).run(),
                       ATTACK_OPERATORS["validator-cartel"])
        m2 = summarise(build_scenario("validator-cartel", seed=3, epochs=15).run(),
                       ATTACK_OPERATORS["validator-cartel"])
        self.assertEqual(m1, m2)


if __name__ == "__main__":
    unittest.main()
