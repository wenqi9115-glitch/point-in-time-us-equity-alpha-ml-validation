# Final Model-Risk Audit

## Decision

**Public audit status:** `PASS`

**Research decision:** `COMPLETED — NO PROMOTABLE CANDIDATE`

The frozen study contains 226,078 security-weeks, 814 mapped US equities, 89 point-in-time features, and 13 feature families. No complex model beat the transparent equal-family baseline, and every model failed the rolling-stability condition.

## Model comparison

| model_name | development_rank_ic | development_newey_west_t | development_rolling20_rank_ic_min | development_spread | research_2025_spread | passed |
| --- | --- | --- | --- | --- | --- | --- |
| Equal-family baseline | 0.036381 | 4.819955 | -0.012719 | 0.001717 | -0.001481 | False |
| LightGBM Huber | 0.001970 | 0.209082 | -0.058744 | 0.000451 | 0.001196 | False |
| CatBoost Huber | 0.022109 | 1.890780 | -0.067566 | -0.000498 | -0.003888 | False |
| LightGBM LambdaRank | -0.022184 | -3.607853 | -0.052509 | 0.000306 | 0.006688 | False |
| CatBoost YetiRankPairwise | 0.011979 | 1.661071 | -0.048712 | -0.000605 | -0.003936 | False |
| Qlib DoubleEnsemble | -0.004048 | -0.376116 | -0.078141 | -0.000933 | 0.004004 | False |

## Mechanism comparison

| variant | eligible_week_ratio | development_rank_ic | development_rolling20_rank_ic_min | development_spread | research_2025_raw_spread | candidate_gate |
| --- | --- | --- | --- | --- | --- | --- |
| baseline_full_carry | 1.000000 | 0.036381 | -0.012719 | 0.001717 | -0.010262 | False |
| freshness_le20 | 0.965116 | 0.046428 | -0.013024 | 0.004559 | -0.001091 | False |
| source_event_first_week | 0.437984 | 0.054362 |  | 0.004397 | -0.002831 | False |

The `event_age_sessions <= 20` rule improves average diagnostics and retains sufficient weekly coverage, but it does not clear the inherited rolling gate. Its 2025 raw price-excess spread also remains negative. It is a frozen future hypothesis, not a candidate.

## Tail diagnosis

- Selected adverse observations: 200
- CRSP return-path reconstruction rate: 100.0%
- Bottom-leg share of audited tail loss: 63.2%
- Bottom-leg share of selected high-impact loss: 84.8%
- Large-price-move share of selected adverse contribution: 72.0%
- Delisting share of selected adverse contribution: 0.58%

The source audit supports an economic-instability diagnosis rather than a data-corruption diagnosis.

## Contract checks

| check | passed | evidence |
| --- | --- | --- |
| expected_models_present | True | 6 unique models |
| model_rows_unique | True | duplicates=0 |
| transparent_baseline_is_strongest_average_ranker | True | baseline=0.036381; best_challenger=0.022109 |
| all_models_fail_rolling_stability | True | maximum rolling minimum=-0.012719 |
| no_model_passed | True | passed=0 |
| source_return_reconciliation_complete | True | rate=100.0% |
| bottom_leg_dominates_selected_tail | True | share=84.8% |
| freshness_rule_has_sufficient_weekly_coverage | True | eligible_week_ratio=96.5% |
| freshness_improves_average_but_not_rolling_gate | True | development_rank_ic=0.046428; rolling_min=-0.013024 |
| frozen_decision_blocks_promotion | True | stable_alpha=False; candidate=None; QC=False |

## Interpretation boundary

The 2025 period was inspected during research and is not presented as a pristine holdout. This public audit uses cleared aggregate tables only; it does not refit models or redistribute licensed observations. A new candidate would require an untouched future sample and a one-shot conjunctive gate.
