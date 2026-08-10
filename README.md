# Point-in-Time US Equity Alpha Research & ML Validation System

[![Python 3.11](https://img.shields.io/badge/python-3.11-3776AB.svg)](https://www.python.org/)
[![Research status](https://img.shields.io/badge/research-completed%20%7C%20no%20candidate-6B7280.svg)](#research-decision)
[![License: MIT](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)

An end-to-end research system for testing whether machine-learning stock rankings survive point-in-time reconstruction, leakage-safe walk-forward evaluation, risk controls, transaction-cost diagnostics, and tail attribution.

The system integrates aggregate evidence from a frozen CRSP, Compustat, and I/B/E/S study. It compares transparent factor-family scores with gradient-boosting regressors, learning-to-rank models, and Qlib DoubleEnsemble. The main result is deliberately conservative: no complex model produced a stable, promotable alpha candidate.

## Why this project exists

A positive average information coefficient is not enough to establish tradable alpha. A model can rank stocks correctly on average while failing during consecutive windows, relying on unstable risk exposures, or losing its apparent edge after costs.

This project treats candidate promotion as a conjunction:

$$
\text{Promotable Candidate}=
\text{Data Integrity}
\times\text{PIT Correctness}
\times\text{Cross-Sectional Signal}
\times\text{Rolling Stability}
\times\text{Post-Cost Economics}
\times\text{Independent Evidence}.
$$

If one term fails, the candidate does not advance.

## Research architecture

```mermaid
flowchart LR
    A["CRSP prices and delistings"] --> D["Historical security-week panel"]
    B["Compustat fundamentals"] --> D
    C["I/B/E/S events and revisions"] --> D
    D --> E["Point-in-time and tradability checks"]
    E --> F["Transparent family baseline"]
    E --> G["Regression and learning-to-rank models"]
    F --> H["Purged walk-forward OOS scores"]
    G --> H
    H --> I["Rank IC, spread, risk, cost, and rolling gates"]
    I --> J["Tail and failure attribution"]
    J --> K["Reject, freeze, or promote"]
```

## Point-in-time research contract

- Stable CRSP `PERMNO` identity is preferred to ticker-only history.
- Compustat and I/B/E/S observations enter only after their public availability dates.
- The weekly signal anchor is the last available close in each `W-FRI` group.
- Forward returns start on the first trading session strictly after the signal anchor.
- Inactive and later-delisted securities remain in the research universe.
- Outer evaluation labels never enter fitting, early stopping, or candidate selection.
- Risk-state variables are reserved for neutralization and diagnostics rather than model alpha features.

The public repository contains no vendor rows, security-level predictions, or proprietary identifiers.

## Frozen study scope

| Item | Frozen value |
|---|---:|
| Security-weeks | 226,078 |
| Mapped US equities | 814 |
| Weekly groups | 467 |
| Source events | 26,487 |
| Primary features | 89 |
| Feature families | 13 |
| Official OOS rows per model | 129,794 |
| Official OOS weeks | 258 |
| Training-window designs | Expanding, rolling 3Y, rolling 5Y |
| Primary target | 10-day neutralized market-excess return |

Development covers 2021–2024. The 2025 period is reported as an already-inspected research diagnostic, not as a pristine holdout.

## Model comparison

| Model | Development Rank IC | NW t-stat | Rolling-20 minimum | Development spread | 2025 diagnostic spread | Decision |
|---|---:|---:|---:|---:|---:|---|
| Equal-family baseline | 0.0364 | 4.82 | -0.0127 | 0.0017 | -0.0015 | Reference; unstable |
| LightGBM Huber | 0.0020 | 0.21 | -0.0587 | 0.0005 | 0.0012 | Reject |
| CatBoost Huber | 0.0221 | 1.89 | -0.0676 | -0.0005 | -0.0039 | Reject |
| LightGBM LambdaRank | -0.0222 | -3.61 | -0.0525 | 0.0003 | 0.0067 | Reject |
| CatBoost YetiRankPairwise | 0.0120 | 1.66 | -0.0487 | -0.0006 | -0.0039 | Reject |
| Qlib DoubleEnsemble | -0.0040 | -0.38 | -0.0781 | -0.0009 | 0.0040 | Reject |

No challenger beat the transparent baseline, and every model had a negative rolling-20 Rank IC minimum. An independent audit reproduced the headline calculations to floating-point tolerance and confirmed that the outer evaluation labels were excluded from all 75 outer fits.

## Failure attribution

The strongest result is not simply that the models failed. The project localized why they failed.

- All `200/200` selected adverse observations were reconciled to their CRSP return paths.
- Bottom-ranked names contributed `63.2%` of adverse loss across the audited tails.
- The bottom leg contributed `84.8%` of the selected high-impact subset.
- Large genuine price moves explained `72.0%` of selected adverse contribution.
- Delisting effects explained only `0.58%`; the failure was not a bad join or one corrupted record.
- A predeclared `event_age_sessions <= 20` rule improved average Rank IC and spread, but rolling minima remained negative and the raw 2025 spread remained below zero.

This changed the diagnosis from “the pipeline may be wrong” to “the economic relationship is not stable enough to promote.”

## Research decision

```text
stable_alpha_found      = False
promotable_candidate    = None
model_retraining        = Stopped
quantconnect_handoff    = Blocked
next_valid_evaluation   = One-shot test on newly licensed, untouched data
```

This is a completed research decision, not an unfinished model search. The project does not claim a profitable strategy, production deployment, paper trading, or live trading.

## Repository map

```text
configs/          Frozen public research contract
data/aggregate/   Cleared model, mechanism, and attribution summaries
docs/             Data contract, methodology, and limitations
notebooks/        Executed capstone audit using aggregate evidence only
reports/          Generated final model-risk decision
src/              Reusable aggregate evaluation code
tests/            Research-contract and conclusion tests
.github/          Continuous integration
```

## Reproduce the public audit

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m src.evaluate_models --output reports/final_model_risk_audit.md
jupyter nbconvert --to notebook --execute --inplace notebooks/01_walk_forward_ml_audit.ipynb
```

The public audit recalculates conclusions from cleared aggregate tables. Reproducing the original vendor-data panel or refitting the frozen models requires separately licensed CRSP, Compustat, and I/B/E/S access and is intentionally outside this repository.

See [methodology](docs/methodology.md), [data contract](docs/data_contract.md), [limitations](docs/limitations.md), and the [final audit](reports/final_model_risk_audit.md) for details.

## Disclaimer

This repository is for research and educational purposes only. It is not investment advice and does not contain a trading recommendation.
