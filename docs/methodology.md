# Methodology

## 1. Research question

The capstone asks whether nonlinear regression and learning-to-rank models improve a transparent point-in-time stock-ranking baseline under a frozen, leakage-safe evaluation contract.

The goal is not to maximize a single average metric. A model must improve ranking quality without creating unacceptable rolling instability, risk dependence, or weak portfolio economics.

## 2. Cross-sectional prediction task

For security (i) at weekly anchor (t), the model receives point-in-time features (X_{i,t}) and produces a score:

$$
s_{i,t}=f_{\theta}(X_{i,t}).
$$

The target is a future 10-day market-excess return, neutralized within each week against sector, trailing beta, and realized volatility. Models are evaluated as cross-sectional rankers rather than as precise return forecasters.

## 3. Transparent baseline

The 89 inputs are grouped into 13 economic feature families. Features are transformed to weekly cross-sectional ranks in `[-1, 1]`. The baseline first averages within each family and then assigns equal weight across families.

This construction is intentionally simple. A complex model must beat it rather than merely produce a positive statistic.

## 4. Model set

| Model | Objective | Role |
|---|---|---|
| LightGBM Huber | Robust regression | Nonlinear continuous-return prediction |
| CatBoost Huber | Robust regression | Alternative tree architecture and missing-value handling |
| LightGBM LambdaRank | Learning to rank | Direct weekly relevance ranking |
| CatBoost YetiRankPairwise | Pairwise ranking | Query-balanced cross-sectional ordering |
| Qlib DoubleEnsemble | Reweighted ensemble regression | Feature and sample reweighting across GBDT submodels |

Four challengers use a locked 24-trial inner search. DoubleEnsemble uses a fixed predeclared configuration because it already trains multiple internal submodels.

## 5. Purged walk-forward design

Each outer evaluation year is scored by three training histories:

- expanding history;
- rolling three-year history;
- rolling five-year history.

For each security-week, the three window-specific scores are independently ranked to `[-1, 1]` within that week and then averaged. Official metrics use the resulting single score per model and security-week.

Outer evaluation labels are never passed into `fit`, early stopping, or candidate selection. The saved contract contains 75 outer fits: five models, five evaluation years, and three training-window designs.

## 6. Evaluation metrics

### Rank information coefficient

For each week:

$$
\operatorname{RankIC}_{t}=\operatorname{Spearman}(s_{i,t},y_{i,t+10}).
$$

The project reports the mean weekly Rank IC, Newey-West t-statistic, worst year, and rolling-20 minimum.

### Portfolio spread

The top and bottom 20% of weekly scores define a diagnostic long-short spread:

$$
\operatorname{Spread}_{t}=\overline{y}_{\text{top},t}-\overline{y}_{\text{bottom},t}.
$$

The long and short legs are reported separately so a favorable average cannot hide bottom-leg reversals.

### Stability and promotion

The original gate also examines positive-year ratios, risk-neutral retention, turnover, cost assumptions, monotonicity, and tail concentration. Promotion is conjunctive; partial passes do not authorize downstream validation.

## 7. Independent quality audit

The saved Phase 48 results were audited without importing the training script. The audit confirmed:

- locked specification and training-script hashes;
- unchanged frozen dataset hash;
- all six official score sets present;
- identical security-week coverage across models;
- 24/24 completed trials for each tuned challenger;
- no outer-label use in any outer fit;
- independent recalculation of Rank IC and Newey-West statistics to floating-point tolerance.

## 8. Failure attribution

Four locked 20-week failure episodes were examined. The 50 largest adverse contributions from each episode produced 200 selected observations. Their price-excess returns were reconstructed from targeted CRSP daily paths.

The audit separates:

- genuine extreme price moves;
- neutralization shifts;
- repeated event carry;
- distributions and delistings;
- unresolved data paths.

All 200 paths matched. The dominant failure was a broad reversal in bottom-ranked names, not a single corrupted observation.

## 9. Predeclared mechanism test

One freshness rule and one event-deduplication rule were frozen before testing:

1. retain events with age at most 20 trading sessions;
2. retain only the first scored week for each source event.

The freshness rule improved average metrics and retained 96.5% of eligible weeks. It still failed the inherited rolling gate. The first-week rule retained only 43.8% of weeks and was coverage-limited.

## 10. Decision rule

The project stops when the transparent baseline is unstable, complex models do not improve it, source data reproduce correctly, and predeclared mechanism repairs fail the inherited gate. Under that evidence, another hyperparameter search would increase selection risk rather than scientific confidence.
