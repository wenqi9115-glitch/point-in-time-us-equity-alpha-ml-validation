import json
import unittest
from pathlib import Path

import pandas as pd

from src.evaluate_models import EXPECTED_MODELS, load_inputs, run_checks


ROOT = Path(__file__).resolve().parents[1]


class EvaluationContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models, cls.tails, cls.mechanisms, cls.contract = load_inputs(ROOT)

    def test_expected_model_set_is_complete(self):
        self.assertEqual(set(self.models["model_name"]), EXPECTED_MODELS)

    def test_all_rolling_rank_ic_minima_are_negative(self):
        self.assertTrue(self.models["development_rolling20_rank_ic_min"].lt(0).all())

    def test_transparent_baseline_beats_every_challenger(self):
        baseline = self.models.loc[
            self.models["model_name"].eq("equal_family_baseline"), "development_rank_ic"
        ].item()
        challenger_best = self.models.loc[
            self.models["model_name"].ne("equal_family_baseline"), "development_rank_ic"
        ].max()
        self.assertGreater(baseline, challenger_best)

    def test_no_model_or_mechanism_is_a_candidate(self):
        self.assertFalse(self.models["passed"].astype(bool).any())
        self.assertFalse(self.mechanisms["candidate_gate"].astype(bool).any())
        self.assertIsNone(self.contract["decision"]["promotable_candidate"])

    def test_freshness_is_supported_but_not_promoted(self):
        freshness = self.mechanisms.loc[self.mechanisms["variant"].eq("freshness_le20")].iloc[0]
        self.assertGreaterEqual(freshness["eligible_week_ratio"], 0.90)
        self.assertTrue(freshness["mechanism_supported"])
        self.assertFalse(freshness["inherited_rolling_gate_pass"])
        self.assertLess(freshness["research_2025_raw_spread"], 0)

    def test_all_public_checks_pass(self):
        checks = run_checks(self.models, self.tails, self.mechanisms, self.contract)
        self.assertTrue(checks["passed"].all(), checks.loc[~checks["passed"]].to_dict("records"))


if __name__ == "__main__":
    unittest.main()
