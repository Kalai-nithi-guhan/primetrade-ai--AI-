# PrimeTrade AI Sentiment Analysis

This workspace contains a simple, reproducible analysis of the relationship between Bitcoin market sentiment and Hyperliquid trader performance.

## Files

- `fear_greed_index.csv`: market sentiment index with date, numeric value, and classification.
- `historical_data.csv`: trade-level execution history.
- `analysis.py`: the analysis script that cleans both datasets, joins them by date, computes summary tables, and writes charts plus a markdown report.

## How to run

```bash
python analysis.py
```

The script writes results to `outputs/`:

- `sentiment_trader_report.md`
- `avg_daily_pnl_by_class.png`
- `pnl_vs_sentiment.png`
- `rolling_sentiment_and_pnl.png`

## What the analysis covers

- Daily and account-day PnL mapped to the Fear & Greed index.
- Sentiment class comparisons across Extreme Fear, Fear, Neutral, Greed, and Extreme Greed.
- Quartile-based buckets to check whether the relationship is linear or regime-based.
- A short interpretation focused on whether sentiment is a useful trading signal or mostly a risk/context variable.