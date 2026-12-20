# 00 Desk research: market context and data (v1, 20 Dec 2026)

Facts below come from the linked sources, checked on 20 Dec 2026. Lines marked **To verify** are open questions, not facts.

## Onion market context
| Fact | Why it matters for PJ01 | Source |
| --- | --- | --- |
| India's onion area is about 19.68 lakh hectares and production about 307.67 lakh tonnes (2025–26 second advance estimates); Maharashtra, Madhya Pradesh and Gujarat are the main producers | Punjab is not a major producer, so Amritsar prices depend on supply from other states | [TNAU DEMIC, small onion price forecast](https://agritech.tnau.ac.in/ta/demic/pdf/Interim%20Price%20Forecast%20for%20Small%20Onion%20-%20English.pdf) |
| Onion comes in three seasons (kharif, late kharif, rabi); rabi is the largest share, with estimates ranging from about 60% to 75% of output | Supply, and so price, follows a yearly cycle the models can learn | [DD India, Mar 2025](https://ddindia.co.in/2025/03/centre-withdraws-20-duty-on-onion-exports-effective-from-april-1/), [The Federal](https://thefederal.com/category/news/onion-prices-rise-india-storage-weather-arrivals-255868) |
| Prices usually rise in the lean months of September to December, when stored rabi stock runs out before the kharif harvest arrives | The highest-value forecast window for buyers | [Business Standard](https://www.business-standard.com/industry/agriculture/onion-deflation-at-6-5-year-high-in-september-amid-subdued-exports-125102400810_1.html) |
| In Dec 2026 the all-India average onion mandi price fell from a high of Rs 4,656/quintal as fresh kharif arrivals rose; Lasalgaon prices fell 26% in November | Shows how fast prices move (about 40% in a month) | [PIB, Dec 2026](https://pib.gov.in/PressReleasePage.aspx?PRID=2345576), [Deccan Herald](https://www.deccanherald.com/india/onion-prices-crash-41-as-fresh-kharif-crop-floods-markets-4241957) |
| A 20% onion export duty imposed in September 2024 was withdrawn from 1 April 2025 | Policy shocks are sudden; models cannot foresee them, so ranges must be honest | [DD India](https://ddindia.co.in/2025/03/centre-withdraws-20-duty-on-onion-exports-effective-from-april-1/) |
| For 2026–27 the government targeted 2 lakh tonnes of rabi onion for the Price Stabilisation Fund buffer, with procurement from 15 May through NAFED and NCCF | Buffer releases cap price spikes in the lean season | [Business Today, Aug 2026](https://www.businesstoday.in/latest/economy/story/govt-starts-buffer-onion-releases-as-festive-demand-nears-551618-2026-08-26) |
| Lasalgaon (Nashik) is Asia's largest onion market and the industry benchmark | Candidate lead indicator for Amritsar onion prices (tested in Phase 5) | [Deccan Herald](https://www.deccanherald.com/india/onion-prices-crash-41-as-fresh-kharif-crop-floods-markets-4241957) |

**To research (task 0.3):** potato and tomato season calendars and price drivers. Starting points: Punjab is a major potato and seed-potato state (cold-store supply), and tomato prices are known to be the most volatile of the three.

## Amritsar markets
- Agmarknet lists onion trading in Amritsar district at **Amritsar (Amritsar Mewa Mandi)** and **Rayya**, among other Punjab mandis ([NaPanta market pages built from Agmarknet](https://www.napanta.com/commodity-agri-market/punjab/onion/rayya)).
- **To verify (task 0.8):** how many days per year each Amritsar mandi actually reports onion, potato and tomato prices.

## Data sources
| Source | What it gives | Access | Notes |
| --- | --- | --- | --- |
| Agmarknet portal | Daily min / max / modal price (Rs/quintal) and arrivals, by market, commodity and variety | Free reports and downloads on the portal | The original source behind most other datasets |
| CEDA Ashoka Agmarknet tool | Raw daily market-level prices since 2001 and arrivals since 2000, about 344 commodities and roughly 4,000 markets, downloadable as CSV ([README](https://agmarknet.ceda.ashoka.edu.in/README.html)) | Free download | Best for building history; the README notes data updated to Feb 2022 when written, so check how recent the files are |
| data.gov.in | Agmarknet-generated daily price datasets ([Variety-wise Daily Market Prices](https://www.data.gov.in/resource/variety-wise-daily-market-prices-data-commodity)) | Free API key after sign-up | One "current daily price" resource states that no API exists for it; use the variety-wise resource and copy its resource id (task 0.8) |
| Department of Consumer Affairs, Price Monitoring System | Daily retail and wholesale prices of essential commodities, including potato, onion and tomato, from about 550 centres ([PMD page](https://consumeraffairs.nic.in/price-monitoring-cell/price-monitoring-cell), [fcainfoweb](https://fcainfoweb.nic.in/)) | Free on the portal; CEDA also hosts a tool ([DCA tool](https://dca.ceda.ashoka.edu.in/README.html)) | **To verify (task 0.9):** whether Amritsar is a reporting centre. If not, use the nearest Punjab centre or the fallback markup |

## Benchmarks for "good accuracy"
- An April 2026 study on Maharashtra onion markets reported an average **MAPE of 17.73%** using 4-week rolling backtesting across 84 markets ([Smart Kanda, Zenodo](https://zenodo.org/records/19853878)). This is a useful reference point. Amritsar (a consuming market) may behave differently, so PJ01 sets its target relative to simple baselines (see PRD).
- TNAU's DEMIC publishes periodic price forecasts for farmers, such as small onion in Tamil Nadu ([TNAU DEMIC](https://agritech.tnau.ac.in/ta/demic/pdf/Interim%20Price%20Forecast%20for%20Small%20Onion%20-%20English.pdf)). This shows that public forecasting exists, but for producers and seasons, not weekly buyers in Punjab.

## Quick commerce (Zepto, Blinkit)
Not in v1 (decision #4). As far as we know neither offers a public ordering API, and their app prices are retail prices they set, not mandi prices. Revisit after the beta: a "buy now" deep link is possible without an API.
