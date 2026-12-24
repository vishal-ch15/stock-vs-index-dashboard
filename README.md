# Stock vs Index Analysis Dashboard

A Python and Streamlit dashboard that compares a stock's price history with a market index using standard statistical and risk metrics. It reads an Excel workbook (one sheet for the stock, one for the index), cleans the data, and shows metrics, charts and a downloadable summary table.

Example used in this project: **Laurus Labs vs Nifty 50** (15 Dec 2021 to 15 Dec 2026, 1,241 trading days).

## Features

- Upload one Excel file and pick the stock sheet and the index sheet
- Automatic cleaning: date parsing, sorting, duplicate removal, numeric conversion, missing-value handling
- Inner join on common trading dates
- Daily, weekly or monthly frequency, plus a date-range filter
- Adjustable risk-free rate
- 14 summary metrics: mean, geometric mean, standard deviation, variance, annual return, annual volatility, Sharpe, Sortino, max drawdown, skewness, kurtosis, VaR (95%), beta and alpha
- Also available in code: CAGR, R-squared, correlation, tracking error, information ratio, rolling volatility, rolling beta
- Six charts: cumulative returns, return histogram, drawdown, rolling volatility, scatter with regression line, rolling beta
- Metrics table with CSV download
- Cached data loading and friendly error messages
- Unit tests with pytest

## Screenshots

Add your own images to a `screenshots/` folder and link them here.

```
Cards = "Screenshots\Cards.png"
Overview = "Screenshots\Overview.png"
Multiple Stocks Daily = "Screenshots\Multi_daily.png"
Multiple Stocks Montly = "Screenshots\Multi_montly.png"
Multiple Stocks Correlation Heatmap = "Screenshots\Multi_corr_hm.png"
Growth of multiple stocks = "Screenshots\Multi_growthgit status.png"
```

## Sample results (Laurus Labs vs Nifty 50, daily data, risk-free rate 7%)

| Metric | Laurus Labs | Nifty 50 |
|---|---|---|
| Annual return | 41.4% | 8.7% |
| Annual volatility | 32.7% | 13.9% |
| Beta | 0.88 | 1.00 |
| Alpha (Jensen's) | 32.9% | 0.0% |
| Sharpe ratio | 1.05 | 0.12 |
| Sortino ratio | 1.55 | 0.17 |
| Max drawdown | -52.6% | -16.5% |
| Skewness | -0.16 | -0.32 |
| Excess kurtosis | 2.76 | 3.66 |
| VaR 95% (daily) | -2.9% | -1.4% |
| CAGR | 40.7% | 8.5% |
| R-squared vs Nifty | 0.14 | n/a |
| Tracking error / Information ratio | 30.4% / 1.08 | n/a |

Key observations:

- Laurus beat Nifty with a lower beta, but with about 2.4 times the volatility and a drawdown about 3 times deeper.
- Only about 14% of Laurus's daily movement is explained by Nifty (R-squared 0.14), so beta says little about its day-to-day behaviour.
- Rolling 60-day beta ranged from about -0.12 to 2.21, so the single 5-year beta hides large changes over time.
- Both series have fat tails (positive excess kurtosis), so standard deviation understates extreme-day risk.

## Multi-stock comparison

Compare several stocks with one index at the same time. Pick the index sheet and any number of stock sheets in the sidebar (run `streamlit run app_multi.py`).

Sample results (Daily, rf 7%, Dec 2021 to Dec 2026):

| Metric | Laurus Labs | Sun Pharma | Cipla | Nifty 50 |
|---|---|---|---|---|
| Annual return | 41.4% | 21.8% | 11.4% | 8.7% |
| Annual volatility | 32.7% | 19.9% | 22.4% | 13.9% |
| Beta | 0.88 | 0.55 | 0.45 | 1.00 |
| Alpha | 32.9% | 13.8% | 3.6% | 0 |
| Sharpe | 1.05 | 0.74 | 0.20 | 0.12 |
| Max drawdown | -52.6% | -19.8% | -29.0% | -16.5% |

Charts: growth of Rs 1, correlation heatmap, risk vs return.

Findings:
- Sun Pharma earned about half of Laurus's return with about 40% less volatility and a much shallower drawdown (-19.8% against -52.6%).
- Cipla took more risk than Sun but earned about half the return, so its Sharpe ratio is only slightly above the index.
- Pairwise correlations between the three pharma stocks and Nifty are all between 0.28 and 0.39, so company-specific news drives most daily movement.
- Beta depends on frequency: Sun's beta is 0.55 on daily data and 0.81 on monthly data. Daily returns of a stock and the index can react to the same news on different days. Monthly beta uses only about 60 points, so it is noisier.
- Max drawdown is smaller on monthly data because the deepest day within a month is not seen.

Limitations: three stocks from one sector, one five-year window, and an inner join keeps only dates present in every sheet.

## Formulas

| Metric | Formula |
|---|---|
| Simple return | (P_t - P_t-1) / P_t-1 |
| Geometric mean | (product of (1 + r)) ^ (1/n) - 1 |
| Annual return | (1 + geometric mean) ^ periods - 1 |
| CAGR | (end price / start price) ^ (1 / years) - 1 |
| Annual volatility | daily std x sqrt(periods) |
| Beta | cov(stock, index) / var(index) |
| Jensen's alpha | R_stock - [rf + beta x (R_index - rf)] |
| Sharpe ratio | (annual return - rf) / annual volatility |
| Sortino ratio | (annual return - rf) / annualised downside deviation |
| Max drawdown | min(cumulative growth / running peak - 1) |
| Tracking error | std(stock - index) x sqrt(periods) |
| Information ratio | (stock annual return - index annual return) / tracking error |
| VaR 95% | 5th percentile of returns |

`periods` is 252 for daily, 52 for weekly and 12 for monthly data.

## Assumptions and limitations

- Trading days per year: 252 (daily), 52 (weekly), 12 (monthly). The sample data has about 248 return days per calendar year, so annualised return is slightly higher than CAGR.
- Risk-free rate: 7% by default (approximate Indian 10-year government bond yield). It is an input in the sidebar and should be updated to the current yield.
- Prices are treated as adjusted prices. The index is a price index, so the stock may carry a small dividend advantage that can slightly inflate alpha.
- Statistics use sample variance (n - 1), matching Excel's `VAR.S` and `STDEV.S`.
- Missing prices are forward-filled, then any remaining gaps are dropped. Prices are never filled with zero.
- Results cover one stock and one five-year window. A strong alpha is partly luck and should not be read as a forecast.
- This project is for learning and analysis, not investment advice.

## Data format

One Excel workbook with two sheets. Each sheet needs a `Date` column and a `Price` column. Other columns (such as `Vol.`) are ignored. Dates may be in any order.

## Installation and usage

```
pip install -r requirements.txt
streamlit run app.py
```

If `streamlit` is not recognised on Windows, use:

```
python -m streamlit run app.py
```

Then upload your Excel file, choose the two sheets, and adjust the risk-free rate, frequency and date range in the sidebar.

## Tests

```
python -m pytest -v
```

The tests check the maths against cases with known answers: geometric mean of +50% and -50% (about -0.134), a beta of exactly 2.0, a max drawdown of -0.36, and the index's beta (1.0) and alpha (0.0) against itself.

## Project structure

```
Stats_Analysis/
├── cleaning.py        # load, clean and merge the Excel sheets
├── metrics.py         # all statistical functions and the summary table
├── plots.py           # Matplotlib chart functions (return figures)
├── app.py             # Streamlit dashboard
├── test_metrics.py    # pytest unit tests
├── requirements.txt
└── README.md
```

## Tools

Python, pandas, NumPy, SciPy, Matplotlib, Streamlit, pytest.
