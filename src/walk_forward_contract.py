"""Reusable, vendor-independent pieces of the frozen walk-forward contract."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd


OFFICIAL_WINDOW = "window_ensemble"


def equal_group_weights(frame: pd.DataFrame, group_col: str = "group_id") -> np.ndarray:
    """Give every cross-sectional group equal total mass during model fitting."""

    if frame.empty:
        return np.array([], dtype=float)
    sizes = frame.groupby(group_col)[group_col].transform("size").to_numpy(float)
    if (sizes <= 0).any():
        raise ValueError("Group sizes must be positive.")
    weights = 1.0 / sizes
    return weights / weights.mean()


def ensemble_window_predictions(predictions: pd.DataFrame, expected_windows: int = 3) -> pd.DataFrame:
    """Rank each training-window score within week, then average by security-week."""

    required = {"model_name", "row_id", "training_window", "group_id", "prediction"}
    missing = required - set(predictions.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")
    if predictions.empty:
        return predictions.copy()

    keys = ["model_name", "row_id"]
    counts = predictions.groupby(keys).size()
    if not counts.eq(expected_windows).all():
        bad = counts.loc[~counts.eq(expected_windows)].head().to_dict()
        raise ValueError(
            f"Expected exactly {expected_windows} training-window predictions per model and row_id: {bad}"
        )

    ranked = predictions.copy()
    ranked["window_rank"] = (
        ranked.groupby(["model_name", "training_window", "group_id"], sort=False)["prediction"]
        .rank(method="average", pct=True)
        .mul(2.0)
        .sub(1.0)
    )

    metadata = ranked.sort_values("training_window").drop_duplicates(keys).copy()
    metadata = metadata.drop(
        columns=[
            column
            for column in ["prediction", "window_rank", "training_window", "split_id"]
            if column in metadata.columns
        ]
    )
    mean_rank = (
        ranked.groupby(keys, as_index=False)["window_rank"]
        .mean()
        .rename(columns={"window_rank": "prediction"})
    )
    result = mean_rank.merge(metadata, on=keys, how="left", validate="one_to_one")
    result["training_window"] = OFFICIAL_WINDOW
    result["split_id"] = OFFICIAL_WINDOW
    result["window_count"] = expected_windows
    return result


def rank_correlation(x: pd.Series, y: pd.Series, minimum_names: int = 20) -> float:
    """Compute a tie-aware Spearman correlation without scipy."""

    valid = pd.DataFrame({"x": x, "y": y}).dropna()
    if len(valid) < minimum_names or valid["x"].nunique() < 2 or valid["y"].nunique() < 2:
        return math.nan
    return float(valid["x"].rank(method="average").corr(valid["y"].rank(method="average")))


def weekly_metrics(
    predictions: pd.DataFrame,
    label_col: str,
    score_col: str = "prediction",
    group_col: str = "group_id",
    tail_fraction: float = 0.20,
    minimum_names: int = 30,
) -> pd.DataFrame:
    """Calculate weekly Rank IC and equal-weight top-minus-bottom spread."""

    required = {group_col, label_col, score_col}
    missing = required - set(predictions.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")
    if not 0 < tail_fraction < 0.5:
        raise ValueError("tail_fraction must be between zero and one half.")

    rows: list[dict[str, float | int | str]] = []
    for group_id, group in predictions.groupby(group_col, sort=True):
        valid = group[[score_col, label_col]].dropna().sort_values(score_col)
        if len(valid) < minimum_names:
            continue
        tail_size = max(1, int(math.floor(len(valid) * tail_fraction)))
        bottom = valid.head(tail_size)[label_col].mean()
        top = valid.tail(tail_size)[label_col].mean()
        rows.append(
            {
                group_col: group_id,
                "names": len(valid),
                "rank_ic": rank_correlation(valid[score_col], valid[label_col], minimum_names=minimum_names),
                "top_return": float(top),
                "bottom_return": float(bottom),
                "top_minus_bottom": float(top - bottom),
            }
        )
    return pd.DataFrame(rows)


def validate_outer_fit_metadata(metadata: pd.DataFrame) -> None:
    """Fail if any saved outer fit reports evaluation-label access."""

    required = {"model_name", "split_id", "outer_eval_label_passed_to_fit"}
    missing = required - set(metadata.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")
    if metadata["outer_eval_label_passed_to_fit"].astype(bool).any():
        bad = metadata.loc[metadata["outer_eval_label_passed_to_fit"].astype(bool)]
        raise ValueError(f"Outer evaluation labels reached fitting in {len(bad)} saved fits.")
