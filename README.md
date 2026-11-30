# Global EV Data Analysis

An exploratory analysis of global electric vehicle (EV) sales, charging infrastructure, prices and 2035 projections, built with **pandas** and **matplotlib**.

## Data cleaning and pitfalls

- **Duplicates:** 15 exact duplicate rows removed.
- **Missing region:** 1,078 rows (all price data) have a blank `region_country`, relabeled "Not specified" instead of being dropped.
- **Double counting:** the powertrain `EV` already equals BEV + PHEV (+ FCEV). Totals use `EV` directly, or BEV and PHEV separately, never all together.
- **Aggregates mixed with countries:** `World`, `Europe`, `European Union` and similar sit in the same column as countries. An `is_country` flag keeps them out of country rankings.
- **Projections:** exist only for 2035, so they are kept separate from historical data.

## Analyses and key findings

### 1. World EV car sales over time
![World EV car sales](outputs/ev_1_world_sales.png)

- Sales reached about **21.2 million** cars in 2025 (14.0M BEV, 7.2M PHEV), up about 21% on 2024.
- Growth is slowing in percentage terms (121% in 2021, 28% in 2024, 21% in 2025) while volumes keep rising.

### 2. Top countries by EV car sales (2025)
![Top countries by sales](outputs/ev_2_top_countries.png)

- **China** sold about 13.0M, far ahead of the USA (1.5M), Germany (0.86M), the UK (0.70M) and France (0.45M).

### 3. Top countries by EV share of new car sales (2025)
![Top countries by share](outputs/ev_3_top_share.png)

- **Norway** leads at 97%, followed by Denmark (71%), Nepal (68%), Iceland (62%) and Sweden (61%).
- Share and volume tell different stories: China is only 8th on share but first on volume.

### 4. Fastest-growing markets, 2020 to 2025 (terminal output)
![Fastest Growing](outputs/ev_4_fastest_growth.png)
- Largest growth multiples among markets that sold at least 1,000 EVs in 2020: **Turkiye (about 185x)**, Brazil (69x), India (53x), Mexico (24x).
- The 1,000-car minimum avoids meaningless multiples from tiny starting markets.

### 5. Public charging infrastructure (2025)
![Charging points](outputs/ev_5_charging.png)

- **China** has about 4.7M public charging points, roughly ten times Korea (about 0.49M, second).
- Fast and ultra-fast chargers are 46.6% of China's total but only 3.5% of the Netherlands'.

### 6. Today vs 2035 scenarios
![2035 projections](outputs/ev_6_projections.png)

- **STEPS** assumes announced policy pledges are met; **CPS** assumes only policies already in place.
- World EV share of new car sales rises from 25% today to 46% (CPS) or 53% (STEPS) in 2035.
- The gap between scenarios is biggest in India (5% vs 24%) and the USA (8% vs 20%); China and Europe reach about 85 to 94% in both.

### 7. Car prices, BEV vs ICEV
![Car prices](outputs/ev_7_prices.png)

- A medium BEV costs a median of about **$41,000** in 2025 vs about **$24,000** for an ICEV (roughly a 71% premium).
- The BEV premium peaked around 2023 and the BEV price has fallen since 2021.

## Limitations

- **Prices:** price rows mix country-level and unlabeled data, so the median is a rough global picture, not exact. The 2010 BEV point (about $150,000) is an outlier from very few observations, and some years are missing.
- **Rounding:** values are rounded in the source, so `EV` totals can differ slightly from BEV + PHEV (e.g. 21.0M vs 21.2M for the World in 2025).
- **Scope:** most analyses cover cars only (`mode = Cars`); vans, buses, trucks and two/three wheelers are not analysed.
- **Projections:** 2035 values are scenario estimates, not forecasts of what will certainly happen.

## Possible extensions

- Compare STEPS vs CPS gaps for every region
- Relate charging points to EV stock using the "Electric LDVs per charging point" parameter
- Analyse buses, trucks and two/three wheelers
- Add a focused deep dive on one country, such as India