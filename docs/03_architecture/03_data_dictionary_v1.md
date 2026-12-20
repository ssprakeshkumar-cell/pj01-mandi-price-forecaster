# 03 Data dictionary and glossary (v1)

## Price terms
| Term | Meaning |
| --- | --- |
| **Modal price** | The price at which most of the day's volume traded in a mandi (Rs per quintal). PJ01 forecasts this. |
| **Min / max price** | Lowest and highest traded prices that day. Used only to catch entry errors. |
| **Quintal** | 100 kg. Rs 2,000/quintal = Rs 20/kg. The app always shows Rs/kg. |
| **Arrivals** | Quantity that reached the mandi that day (tonnes). Used to weight varieties when combining them. |
| **Retail price** | Shop price per kg reported by the Department of Consumer Affairs. |
| **Retail ratio / markup** | Retail Rs/kg ÷ mandi Rs/kg. Median of the last 8 weeks; fallback 1.4 if no retail data. |

## Forecasting terms
| Term | Meaning |
| --- | --- |
| **Origin** | The last date of data a forecast is allowed to use. |
| **Horizon (h)** | How far ahead: days in the daily view (1–7), weeks in the weekly view (1–4). |
| **Backtest** | Re-running forecasts at many past origins, using only the data available then, and comparing them with what happened. |
| **MAPE** | Mean absolute percentage error: the average of \|forecast − actual\| ÷ actual. 5% means forecasts were off by 5% on average. |
| **MAE** | Mean absolute error in Rs per quintal. |
| **Direction hit rate** | How often the forecast got up vs down right when the price moved more than 1%. |
| **Skill vs seasonal naive** | % reduction in MAE compared with "last year, adjusted to today's level". Positive = better than the baseline. |
| **80% range** | The band the actual price fell within about 8 times out of 10 in the backtest. |
| **Observed flag** | True when a price was actually reported; false when filled because the mandi was closed or did not report. Only observed values are scored. |

## Files
| File | Rows | Written by | Read by |
| --- | --- | --- | --- |
| `data/raw/*.csv` | raw records | you (downloads) / API pull | pipeline |
| `data/raw/retail/*.csv` | retail records | you (downloads) | pipeline |
| `data/sample/SYNTHETIC_*.csv` | synthetic demo data | `scripts/make_synthetic_data.py` | pipeline `--sample`, tests |
| `outputs/history.csv` | modelling series | pipeline | app |
| `outputs/forecasts.csv` | latest forecasts | pipeline | app, WhatsApp |
| `outputs/backtest_metrics.csv` | accuracy table | pipeline | app accuracy panel |
| `outputs/backtest_predictions.csv` | every backtest forecast | pipeline | analysis notebooks (not committed) |
| `outputs/run_meta.json` | run summary | pipeline | app, you |
| `outputs/whatsapp_message.txt` | weekly alert text | pipeline | you (broadcast) |
