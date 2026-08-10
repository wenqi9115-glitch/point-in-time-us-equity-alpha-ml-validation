# Limitations

This repository documents a completed research audit, not a production strategy.

## Evidence limitations

- The 2025 period was inspected during research and is not a pristine holdout.
- The public notebook operates on cleared aggregate evidence rather than licensed security-level observations.
- The original panel uses a top-liquid research universe; it is not a reconstruction of historical index membership.
- Hyperparameters and feature families were evaluated on the inspected historical panel, so model-selection uncertainty remains.
- Newey-West inference and rolling diagnostics reduce, but do not eliminate, dependence and multiple-testing concerns.

## Portfolio limitations

- Top-bottom spreads are research diagnostics, not executable portfolio returns.
- The public aggregate tables do not provide a capacity estimate.
- Borrow availability, locate fees, market impact, taxes, and operational constraints are not fully represented.
- A weak short leg can make a long-short diagnostic economically infeasible even when average Rank IC is positive.
- Risk neutralization is estimated historically and can drift out of sample.

## Data limitations

- CRSP, Compustat, and I/B/E/S are licensed datasets and are not redistributed.
- Historical identity mapping reduces ticker bias but cannot guarantee that every vendor linkage is economically unambiguous.
- Accounting and analyst fields have different availability conventions and may require vendor-specific interpretation.
- Event carry creates repeated exposure to the same source event and must be treated explicitly.

## Model limitations

- Failure of the tested models does not prove that every possible model or feature set must fail.
- Success on one average metric would not establish stability, capacity, or live profitability.
- Feature importance is model-conditional and is not a causal explanation.
- The negative rolling minima show historical instability, not a forecast of future returns.

## What is not claimed

- No stable standalone alpha was found.
- No candidate was approved for QuantConnect handoff.
- No LEAN strategy, paper-trading system, or live deployment was produced.
- No Sharpe ratio, portfolio return, or assets-under-management claim is made.

The next scientifically valid evaluation would freeze the surviving hypothesis and test it once on newly licensed, untouched data without retuning after observing the result.
