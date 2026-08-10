# Public Aggregate Audit: Reproducibility Review

**Reviewer:** [Peter9700299](https://github.com/Peter9700299)

**Review date:** 2026-08-10

**Scope:** Public repository and cleared aggregate evidence only

## What I reviewed

I reviewed the frozen research contract, aggregate input tables, evaluation code, tests, generated report, and executed notebook. I then ran the documented public workflow in a clean shell session.

This was not a reconstruction of the licensed CRSP, Compustat, and I/B/E/S panel. Those security-level rows are deliberately excluded from the repository, so the review can test the released arithmetic and decision logic but cannot independently refit the original models.

## Reproduction log

Environment: macOS, Python 3.10.11.

```bash
python3 -m unittest discover -s tests -v
python3 -m src.evaluate_models --output reports/final_model_risk_audit.md
jupyter nbconvert --to notebook --execute --inplace \
  notebooks/01_walk_forward_ml_audit.ipynb \
  --ExecutePreprocessor.timeout=180
python3 -m src.audit_release
```

| Check | Result |
|---|---:|
| Unit and contract tests | 13/13 passed |
| Public model-risk checks | 10/10 passed |
| Aggregate audit notebook | Executed successfully |
| Release-policy violations | 0 |

Re-executing the notebook changed only generated output metadata; its source cells and execution counts were unchanged. I excluded that environment-specific churn from this review commit.

## Contract reconciliation

The following items agree across `configs/research_contract.json`, the tests, the generated report, and the README:

- the release covers 226,078 security-weeks, 814 mapped equities, 467 weekly groups, 26,487 source events, 89 primary features, and 13 feature families;
- each official model has 129,794 out-of-sample rows across 258 weeks;
- development covers 2021-2024, while 2025 is explicitly labeled an inspected research diagnostic rather than a pristine holdout;
- the target begins strictly after the weekly signal anchor, inactive and delisted securities are retained, and outer labels are prohibited from fitting and early stopping;
- promotion is conjunctive and the frozen decision is `stable_alpha_found = false`, `promotable_candidate = null`, and `quantconnect_handoff = false`.

## Recalculated findings

The public aggregate tables reproduce the headline model conclusion:

| Model | Development Rank IC | Rolling-20 minimum | Development spread | Passed |
|---|---:|---:|---:|---:|
| Equal-family baseline | 0.036381 | -0.012719 | 0.001717 | No |
| Best challenger by Rank IC: CatBoost Huber | 0.022109 | -0.067566 | -0.000498 | No |

The transparent baseline has the highest average development Rank IC, but its rolling minimum is negative. All five complex challengers also have negative rolling minima, and none passes the frozen gate. A positive average statistic therefore does not overturn the stability failure.

The failure-attribution tables are internally consistent as well:

- 200/200 selected return paths are marked as reconstructed;
- the bottom leg accounts for 63.2% of audited adverse tails and 84.8% of the selected high-impact subset;
- large price moves account for 72.0% of selected adverse contribution;
- delisting contribution is 0.58%, which does not support a single bad-join or delisting explanation;
- `event_age_sessions <= 20` improves average diagnostics and retains 96.5% weekly coverage, but its rolling minimum remains negative and its 2025 raw spread remains below zero.

## Review observations

1. The public decision code is intentionally narrow. It verifies the frozen aggregate conclusion; it is not a training pipeline.
2. The tests protect important failure modes, including model-set completeness, rolling-instability detection, candidate blocking, outer-label access, equal group weighting, and release-policy compliance.
3. The strongest defensible conclusion is a research stop: the tested models did not produce a stable candidate under the stated gate.
4. The 2025 period cannot be presented as independent validation because it had already been inspected.
5. A new promotion claim would require newly licensed, untouched observations and a pre-frozen one-shot decision rule.

## Reviewer conclusion

The released public audit is reproducible within its stated aggregate-evidence boundary. I found no discrepancy between the frozen contract, executable checks, aggregate tables, and documented no-candidate decision.

This review does **not** independently verify the licensed row-level panel, the original 75 model fits, or future profitability. It supports the repository's conclusion that no model should be promoted from the inspected evidence.
