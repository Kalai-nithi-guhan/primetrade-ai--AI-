# Trader Performance vs Market Sentiment

## Scope
- Sentiment overlap window: 2023-05-01 to 2025-05-01 (479 matched sentiment days).
- Account-day panel: 2,340 rows across 32 accounts.
- Daily panel: 479 rows with 211,218 executed trades mapped to sentiment.

## Key Findings
- Raw linear correlation between sentiment value and account-day PnL is 0.0002; on the daily panel it is -0.0826. In other words, the relationship is weak if you look only at a straight line.
- The day-after relationship is also weak (-0.1078), so the main signal is not a simple one-day lead/lag effect.
- Regime buckets are more informative than raw score correlation: the average PnL and win rate shift across Fear/Greed bands instead of moving smoothly with the index.

## Account-Day Summary by Sentiment Class
| classification   |   days |          pnl_sum |   pnl_mean |   pnl_median |   win_rate |   trades_mean |   volume_mean |   sentiment_mean |
|:-----------------|-------:|-----------------:|-----------:|-------------:|-----------:|--------------:|--------------:|-----------------:|
| Fear             |    630 |      3.35716e+06 |    5328.82 |       107.89 |       0.6  |         98.15 |        767182 |            33.29 |
| Extreme Greed    |    526 |      2.71517e+06 |    5161.92 |       418.32 |       0.68 |         76.03 |        236626 |            79.41 |
| Extreme Fear     |    160 | 739110           |    4619.44 |       218.38 |       0.6  |        133.75 |        715527 |            19.59 |
| Neutral          |    376 |      1.29292e+06 |    3438.62 |       167.55 |       0.62 |        100.23 |        479367 |            48.76 |
| Greed            |    648 |      2.15013e+06 |    3318.1  |       158.21 |       0.61 |         77.63 |        445343 |            68.12 |

## Daily Summary by Sentiment Class
| classification   |   days |          pnl_sum |   pnl_mean |   pnl_median |   win_rate |   trades_mean |   volume_mean |   sentiment_mean |
|:-----------------|-------:|-----------------:|-----------:|-------------:|-----------:|--------------:|--------------:|-----------------:|
| Extreme Fear     |     14 | 739110           |    52793.6 |     22561.7  |       0.64 |       1528.57 |   8.17745e+06 |            19.29 |
| Fear             |     91 |      3.35716e+06 |    36891.8 |      1412.31 |       0.74 |        679.53 |   5.31126e+06 |            32.26 |
| Extreme Greed    |    114 |      2.71517e+06 |    23817.3 |      3127.54 |       0.88 |        350.81 |   1.0918e+06  |            79.25 |
| Neutral          |     67 |      1.29292e+06 |    19297.3 |      1818.57 |       0.67 |        562.48 |   2.69018e+06 |            49.79 |
| Greed            |    193 |      2.15013e+06 |    11140.6 |       678.48 |       0.73 |        260.64 |   1.49525e+06 |            68.34 |

## Sentiment Quartiles
| sentiment_bucket   |   days |     pnl_sum |   pnl_mean |   pnl_median |   win_rate |
|:-------------------|-------:|------------:|-----------:|-------------:|-----------:|
| (9.999, 34.0]      |    600 | 2.66121e+06 |    4435.34 |       132.92 |       0.61 |
| (34.0, 55.0]       |    589 | 2.85091e+06 |    4840.26 |       151.09 |       0.62 |
| (55.0, 74.0]       |    625 | 2.02719e+06 |    3243.51 |       147.61 |       0.61 |
| (74.0, 94.0]       |    526 | 2.71517e+06 |    5161.92 |       418.32 |       0.68 |

## Daily Sentiment Quartiles
| sentiment_bucket   |   days |     pnl_sum |   pnl_mean |   pnl_median |   win_rate |
|:-------------------|-------:|------------:|-----------:|-------------:|-----------:|
| (9.999, 48.0]      |    125 | 4.94732e+06 |   39578.6  |      4869.35 |       0.73 |
| (48.0, 67.0]       |    115 | 1.06558e+06 |    9265.91 |       486.56 |       0.64 |
| (67.0, 74.0]       |    125 | 1.52642e+06 |   12211.3  |       756.66 |       0.77 |
| (74.0, 94.0]       |    114 | 2.71517e+06 |   23817.3  |      3127.54 |       0.88 |

## Top Accounts By Total PnL
- 0xb1231a4a2dd02f2276fa3c5e2a2f3436e6bfed23: 2,143,382.60
- 0x083384f897ee0f19899168e3b1bec365f52a9012: 1,600,229.82
- 0xbaaaf6571ab7d571043ff1e313a9609a10637864: 940,163.81
- 0x513b8629fe877bb581bf244e326a047b249c4ff1: 840,422.56
- 0xbee1707d6b44d4d52bfe19e41f8a828645437aab: 836,080.55

## Interpretation
- The sentiment index does not behave like a standalone forecasting rule for PnL.
- The more useful pattern is conditional: performance differs by sentiment regime, so position sizing or risk controls may be more valuable than directional sentiment trading.
- Because one or two large accounts can dominate totals, the account-day view is included alongside the daily view to keep the result from being overstated by a single cluster of fills.