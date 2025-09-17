# mkt-dataset-yahoo

Daily underlyings (max history from Yahoo) + today's options chains (ITM ±5 strikes).

## Underlyings (data/underlyings/)
- SPX_index_daily.csv — S&P 500 index (^GSPC), proxy for SPY pre-1993, ~1950→today
- DJI_index_daily.csv — Dow Jones (^DJI), ~1950→today
- RUT_index_daily.csv — Russell 2000 (^RUT), 1984→today
- GLD_daily.csv — GLD ETF, 2004→today
- AAPL/MSFT/AMZN/NVDA/GOOGL/META/TSLA_daily.csv — from IPO → today

## Options (data/options/)
- One CSV per ticker (SPY, IWM, DIA, GLD, AAPL, MSFT, NVDA, AMZN, GOOGL, META, TSLA)
- Front expiry only, filtered to *in-the-money* seed strike with ±5 neighbors (calls + puts)
