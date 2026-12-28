# Cleaning rules

1. Drop sensors more than 50% missing: 28
2. Drop constant sensors: 116
3. Flag values beyond 3 x IQR as outliers; keep them.
4. Leave remaining missing values blank (no imputation).

- Sensors dropped in total: 144
- Sensors kept: 446
- Units with at least one outlier: 1392
- Sensors skipped by outlier rule (IQR = 0): 10

All validation checks passed.
