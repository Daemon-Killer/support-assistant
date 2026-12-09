# Evaluating Mutual Funds: Sharpe, Sortino, and Treynor Ratios

**Document Code:** FIN-RATIO-4017
**Tenant:** science
**Owner:** science-quant-notes

## Why Raw Return Is Not Enough
Two mutual funds can both deliver 12% annualized returns while exposing investors to drastically different levels of risk. Risk-adjusted ratios measure how much excess return a fund generates per unit of risk taken.

- **Sharpe Ratio:** `(Portfolio Return - Risk-Free Rate) / Total Standard Deviation`. Rewards funds that deliver steady returns with low overall volatility. Penalizes upside and downside swings equally.
- **Sortino Ratio:** `(Portfolio Return - Risk-Free Rate) / Downside Deviation`. Refines Sharpe by penalizing only *harmful* downside volatility below a target return, ignoring sharp upside gains.
- **Treynor Ratio:** `(Portfolio Return - Risk-Free Rate) / Beta`. Measures excess return per unit of systematic (market) risk, useful when comparing well-diversified funds against a broad index.

## Complementary Metrics
- **Expense Ratio:** Annual fee deducted from fund assets; compounds heavily over 10–20 years.
- **Alpha & Beta:** Beta measures sensitivity to the benchmark index; Alpha measures excess return beyond what Beta predicts.

## Internal Benchmark Policy (FIN-RATIO-4017)
Under research guideline `FIN-RATIO-4017`, the `science` tenant study group flags any equity mutual fund with a 3-year Sharpe ratio below `0.80` or an expense ratio above `1.00%` for deeper review before comparing against a low-cost index fund.
