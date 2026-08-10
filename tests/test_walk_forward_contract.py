import unittest

import numpy as np
import pandas as pd

from src.walk_forward_contract import (
    OFFICIAL_WINDOW,
    ensemble_window_predictions,
    equal_group_weights,
    validate_outer_fit_metadata,
    weekly_metrics,
)


class WalkForwardContractTests(unittest.TestCase):
    def test_equal_group_weights_give_equal_group_mass(self):
        frame = pd.DataFrame({"group_id": ["a", "a", "b", "b", "b", "b"]})
        frame["weight"] = equal_group_weights(frame)
        mass = frame.groupby("group_id")["weight"].sum()
        self.assertAlmostEqual(mass.loc["a"], mass.loc["b"])

    def test_window_ensemble_requires_exactly_three_scores(self):
        incomplete = pd.DataFrame(
            {
                "model_name": ["m", "m"],
                "row_id": [1, 1],
                "training_window": ["expanding", "rolling_3y"],
                "group_id": ["2024-01", "2024-01"],
                "prediction": [0.1, 0.2],
            }
        )
        with self.assertRaises(ValueError):
            ensemble_window_predictions(incomplete, expected_windows=3)

    def test_window_ensemble_returns_one_score_per_row(self):
        rows = []
        for window, values in {
            "expanding": [1.0, 2.0, 3.0],
            "rolling_3y": [2.0, 3.0, 1.0],
            "rolling_5y": [3.0, 1.0, 2.0],
        }.items():
            for row_id, value in enumerate(values):
                rows.append(
                    {
                        "model_name": "model",
                        "row_id": row_id,
                        "training_window": window,
                        "group_id": "2024-01",
                        "prediction": value,
                    }
                )
        result = ensemble_window_predictions(pd.DataFrame(rows), expected_windows=3)
        self.assertEqual(len(result), 3)
        self.assertTrue(result["row_id"].is_unique)
        self.assertTrue(result["training_window"].eq(OFFICIAL_WINDOW).all())
        self.assertTrue(result["window_count"].eq(3).all())

    def test_weekly_metrics_detect_perfect_ordering(self):
        frame = pd.DataFrame(
            {
                "group_id": ["week"] * 30,
                "prediction": np.arange(30, dtype=float),
                "label": np.arange(30, dtype=float),
            }
        )
        result = weekly_metrics(frame, "label")
        self.assertAlmostEqual(result.loc[0, "rank_ic"], 1.0)
        self.assertGreater(result.loc[0, "top_minus_bottom"], 0)

    def test_outer_fit_metadata_rejects_label_access(self):
        metadata = pd.DataFrame(
            {
                "model_name": ["model"],
                "split_id": ["split"],
                "outer_eval_label_passed_to_fit": [True],
            }
        )
        with self.assertRaises(ValueError):
            validate_outer_fit_metadata(metadata)


if __name__ == "__main__":
    unittest.main()
