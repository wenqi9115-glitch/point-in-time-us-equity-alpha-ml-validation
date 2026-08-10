"""Reproduce the public model-risk decision from cleared aggregate evidence."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "aggregate"
CONFIG_PATH = ROOT / "configs" / "research_contract.json"

EXPECTED_MODELS = {
    "equal_family_baseline",
    "lightgbm_huber",
    "catboost_huber",
    "lightgbm_lambdarank",
    "catboost_yetirank",
    "qlib_doubleensemble",
}

DISPLAY_NAMES = {
    "equal_family_baseline": "Equal-family baseline",
    "lightgbm_huber": "LightGBM Huber",
    "catboost_huber": "CatBoost Huber",
    "lightgbm_lambdarank": "LightGBM LambdaRank",
    "catboost_yetirank": "CatBoost YetiRankPairwise",
    "qlib_doubleensemble": "Qlib DoubleEnsemble",
}


def load_inputs(root: Path = ROOT) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Load the cleared aggregate tables and frozen public contract."""

    data_dir = root / "data" / "aggregate"
    models = pd.read_csv(data_dir / "model_summary.csv")
    tails = pd.read_csv(data_dir / "tail_attribution_summary.csv")
    mechanisms = pd.read_csv(data_dir / "mechanism_comparison.csv")
    contract = json.loads((root / "configs" / "research_contract.json").read_text(encoding="utf-8"))
    return models, tails, mechanisms, contract


def _tail_value(tails: pd.DataFrame, metric: str) -> float:
    rows = tails.loc[tails["metric"].eq(metric), "value"]
    if len(rows) != 1:
        raise ValueError(f"Expected exactly one tail metric named {metric!r}.")
    return float(rows.iloc[0])


def run_checks(
    models: pd.DataFrame,
    tails: pd.DataFrame,
    mechanisms: pd.DataFrame,
    contract: dict[str, Any],
) -> pd.DataFrame:
    """Evaluate public integrity and conclusion checks without vendor-level data."""

    baseline = models.loc[models["model_name"].eq("equal_family_baseline")].iloc[0]
    challengers = models.loc[models["model_name"].ne("equal_family_baseline")]
    freshness = mechanisms.loc[mechanisms["variant"].eq("freshness_le20")].iloc[0]

    checks = [
        {
            "check": "expected_models_present",
            "passed": set(models["model_name"]) == EXPECTED_MODELS,
            "evidence": f"{models['model_name'].nunique()} unique models",
        },
        {
            "check": "model_rows_unique",
            "passed": not models["model_name"].duplicated().any(),
            "evidence": f"duplicates={int(models['model_name'].duplicated().sum())}",
        },
        {
            "check": "transparent_baseline_is_strongest_average_ranker",
            "passed": float(baseline["development_rank_ic"]) > float(challengers["development_rank_ic"].max()),
            "evidence": (
                f"baseline={baseline['development_rank_ic']:.6f}; "
                f"best_challenger={challengers['development_rank_ic'].max():.6f}"
            ),
        },
        {
            "check": "all_models_fail_rolling_stability",
            "passed": bool(models["development_rolling20_rank_ic_min"].lt(0).all()),
            "evidence": f"maximum rolling minimum={models['development_rolling20_rank_ic_min'].max():.6f}",
        },
        {
            "check": "no_model_passed",
            "passed": not models["passed"].astype(bool).any(),
            "evidence": f"passed={int(models['passed'].astype(bool).sum())}",
        },
        {
            "check": "source_return_reconciliation_complete",
            "passed": _tail_value(tails, "return_path_reconstruction_rate") == 1.0,
            "evidence": f"rate={_tail_value(tails, 'return_path_reconstruction_rate'):.1%}",
        },
        {
            "check": "bottom_leg_dominates_selected_tail",
            "passed": _tail_value(tails, "bottom_leg_adverse_share_selected") > 0.5,
            "evidence": f"share={_tail_value(tails, 'bottom_leg_adverse_share_selected'):.1%}",
        },
        {
            "check": "freshness_rule_has_sufficient_weekly_coverage",
            "passed": float(freshness["eligible_week_ratio"]) >= 0.90,
            "evidence": f"eligible_week_ratio={freshness['eligible_week_ratio']:.1%}",
        },
        {
            "check": "freshness_improves_average_but_not_rolling_gate",
            "passed": bool(freshness["mechanism_supported"]) and not bool(freshness["inherited_rolling_gate_pass"]),
            "evidence": (
                f"development_rank_ic={freshness['development_rank_ic']:.6f}; "
                f"rolling_min={freshness['development_rolling20_rank_ic_min']:.6f}"
            ),
        },
        {
            "check": "frozen_decision_blocks_promotion",
            "passed": (
                contract["decision"]["stable_alpha_found"] is False
                and contract["decision"]["promotable_candidate"] is None
                and contract["decision"]["quantconnect_handoff"] is False
            ),
            "evidence": "stable_alpha=False; candidate=None; QC=False",
        },
    ]
    return pd.DataFrame(checks)


def _markdown_table(frame: pd.DataFrame) -> str:
    text = frame.copy()
    for column in text.select_dtypes(include="number").columns:
        text[column] = text[column].map(lambda value: "" if pd.isna(value) else f"{value:.6f}")
    columns = list(text.columns)
    header = "| " + " | ".join(columns) + " |"
    separator = "| " + " | ".join(["---"] * len(columns)) + " |"
    rows = ["| " + " | ".join(map(str, row)) + " |" for row in text.itertuples(index=False, name=None)]
    return "\n".join([header, separator, *rows])


def render_report(
    models: pd.DataFrame,
    tails: pd.DataFrame,
    mechanisms: pd.DataFrame,
    checks: pd.DataFrame,
    contract: dict[str, Any],
) -> str:
    """Render a deterministic Markdown decision report."""

    model_table = models[
        [
            "model_name",
            "development_rank_ic",
            "development_newey_west_t",
            "development_rolling20_rank_ic_min",
            "development_spread",
            "research_2025_spread",
            "passed",
        ]
    ].copy()
    model_table["model_name"] = model_table["model_name"].map(DISPLAY_NAMES)

    mechanism_table = mechanisms[
        [
            "variant",
            "eligible_week_ratio",
            "development_rank_ic",
            "development_rolling20_rank_ic_min",
            "development_spread",
            "research_2025_raw_spread",
            "candidate_gate",
        ]
    ].copy()

    failed_checks = checks.loc[~checks["passed"]]
    audit_status = "PASS" if failed_checks.empty else "FAIL"
    dataset = contract["frozen_dataset"]

    return f"""# Final Model-Risk Audit

## Decision

**Public audit status:** `{audit_status}`

**Research decision:** `COMPLETED — NO PROMOTABLE CANDIDATE`

The frozen study contains {dataset['security_weeks']:,} security-weeks, {dataset['securities']:,} mapped US equities, {dataset['primary_features']} point-in-time features, and {dataset['feature_families']} feature families. No complex model beat the transparent equal-family baseline, and every model failed the rolling-stability condition.

## Model comparison

{_markdown_table(model_table)}

## Mechanism comparison

{_markdown_table(mechanism_table)}

The `event_age_sessions <= 20` rule improves average diagnostics and retains sufficient weekly coverage, but it does not clear the inherited rolling gate. Its 2025 raw price-excess spread also remains negative. It is a frozen future hypothesis, not a candidate.

## Tail diagnosis

- Selected adverse observations: {int(_tail_value(tails, 'selected_observations'))}
- CRSP return-path reconstruction rate: {_tail_value(tails, 'return_path_reconstruction_rate'):.1%}
- Bottom-leg share of audited tail loss: {_tail_value(tails, 'bottom_leg_adverse_share_all_tails'):.1%}
- Bottom-leg share of selected high-impact loss: {_tail_value(tails, 'bottom_leg_adverse_share_selected'):.1%}
- Large-price-move share of selected adverse contribution: {_tail_value(tails, 'large_price_move_adverse_share_selected'):.1%}
- Delisting share of selected adverse contribution: {_tail_value(tails, 'delisting_adverse_share_selected'):.2%}

The source audit supports an economic-instability diagnosis rather than a data-corruption diagnosis.

## Contract checks

{_markdown_table(checks)}

## Interpretation boundary

The 2025 period was inspected during research and is not presented as a pristine holdout. This public audit uses cleared aggregate tables only; it does not refit models or redistribute licensed observations. A new candidate would require an untouched future sample and a one-shot conjunctive gate.
"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "reports" / "final_model_risk_audit.md",
        help="Path for the generated Markdown report.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    models, tails, mechanisms, contract = load_inputs()
    checks = run_checks(models, tails, mechanisms, contract)
    report = render_report(models, tails, mechanisms, checks, contract)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(report, encoding="utf-8")
    failed = checks.loc[~checks["passed"]]
    print(f"public_model_risk_audit={'PASS' if failed.empty else 'FAIL'} checks={len(checks)}")
    if not failed.empty:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
