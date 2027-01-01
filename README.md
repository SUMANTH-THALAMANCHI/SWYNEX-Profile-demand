# SWYNEX Task 1: Profile demand
Simulated inventory planning case. All data is synthetic practice data.

## Run
    pip install pandas matplotlib
    python profile_demand.py
    python run_tests.py

## Workflow
`data/practice-data.csv` (160 rows, unchanged) -> input checks -> per-SKU statistics and gap detection -> `output/`

- `output/demand_profile.csv`: demand statistics per SKU
- `output/missing_weeks.csv`: every missing SKU-week
- `output/demand_chart.png`: observed demand (gaps left blank)
- `tests/validation.csv`, `tests/test_log.txt`: expected vs observed

## Findings
- 8 SKUs, weeks 1-40, total observed demand 2618.
- Each SKU has 20 of 40 weeks. SKU-001 to 004 have only odd weeks; SKU-005 to 008 only even weeks.
- This regular pattern suggests fortnightly recording or how the sample was built, not random loss. This should be confirmed with the data owner.
- Variability: CV 0.43 to 0.63 (SKU-002 and 008 are X; the others Y).

## Assumptions and decisions
- Expected calendar is every week from 1 to 40 for every SKU.
- A missing week means unknown demand, not zero. Nothing is filled or interpolated.
- `demand` is units for that single week.
- Standard deviation is the sample (n-1) version. CV = std dev / mean.
- XYZ: X if CV <= 0.5, Y if <= 1.0, else Z.
- ABC: by sum of weekly demand x unit_cost, highest first. A until 80% cumulative share is reached, B until 95%, then C.

## Limitations
- Statistics cover observed weeks only. Doubling totals to estimate 40 weeks would be an unverified assumption.
- SKU values are close to each other, so ABC separates them poorly.
- `unit_cost` and `lead_time_days` change between weeks for the same SKU. Later stock calculations need a documented rule.
- No trend or seasonality test was done.
