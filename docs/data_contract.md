# Point-in-Time Data Contract

## Objective

The data contract prevents a model from learning information that was unavailable at the historical signal date. It also prevents current security identities and active-status information from being backfilled into earlier periods.

## Source roles

| Source | Research role | Stable identity | Availability clock | Main control |
|---|---|---|---|---|
| CRSP daily | Prices, market returns, liquidity, inactive securities, delistings | `PERMNO` | Trading date | Preserve inactive history and reconstruct forward returns from tradable sessions |
| Compustat quarterly | Profitability, valuation, accrual, balance-sheet, investment, and issuance features | `GVKEY` linked to `PERMNO` | Public report availability | Do not use fiscal period end as if it were the public date |
| I/B/E/S | Earnings events, surprise, revisions, dispersion, and coverage | Historical ticker/OFTIC/CUSIP mapped to `PERMNO` | Announcement or estimate date | Retain historical identifiers, deduplicate events, and apply availability delays |

The licensed row-level sources are not distributed in this repository.

## Security identity

Ticker is a display label, not the canonical research key. Tickers can change, be reused, or disappear after delisting. The historical panel therefore uses CRSP `PERMNO` as its security key and applies date-valid links when joining other sources.

At event date (t), a link is eligible only when:

$$
\text{link\_start} \le t \le \text{link\_end}.
$$

Current active status is never used as a historical investability filter.

## Signal and return timing

The panel is indexed by a weekly ranking anchor. Each `W-FRI` group uses the last available trading close in that week.

```text
public event or statement
        ↓
historical identity mapping
        ↓
week-end signal anchor
        ↓
first trading session strictly after the anchor
        ↓
5-day or 10-day forward return window
```

The primary 10-day label is constructed from stock price return less the CRSP value-weighted market price return, then residualized cross-sectionally against sector, trailing beta, and realized volatility.

## Event carry

I/B/E/S event information can remain active for several weekly observations. The frozen study uses event-age buckets of `0–5`, `6–10`, `11–20`, and `21–40` trading sessions, with an exponential decay half-life of ten sessions.

The model comparison uses the full frozen carry contract. A later diagnostic tests one predeclared freshness rule:

```text
event_age_sessions <= 20
```

No threshold grid or combined post-hoc rule is permitted.

## Label leakage controls

- Outer evaluation labels cannot be supplied to model fitting or early stopping.
- Hyperparameter selection is performed inside the training history available before each outer evaluation year.
- Each official score contains one prediction per model and security-week.
- Window-specific predictions are ensembled before evaluation and are not treated as independent observations.
- The 2025 period was already inspected and is labeled a research diagnostic rather than a pristine holdout.

## Public boundary

The repository includes aggregate model metrics, aggregate failure attribution, the research contract, and executable public audit code. It excludes:

- licensed CRSP, Compustat, or I/B/E/S rows;
- security-level predictions, labels, and identifiers;
- model binaries and Optuna databases;
- Qlib provider files;
- private filesystem paths and credentials.
