# Data-quality log v1

- Units: 1567
- Sensor columns: 590
- Date range: 2008-07-19 11:55:00 to 2008-10-17 06:07:00
- Passes: 1463
- Fails: 104
- Repeated timestamps: 33
- Missing cells overall: 4.5%
- Sensors with any missing values: 538
- Sensors more than 50% missing: 28
- Constant sensors: 116

## Notes
- The data is imbalanced: 104 of 1,567 units failed (about 6.6%), so accuracy alone would be a misleading measure.
- Missing data: 4.5% of all cells are missing. 538 of 590 sensors have at least one missing value, and 28 are more than 50% missing (the worst are about 91%). These 28 are candidates for dropping on day 3.
- 116 sensors are constant. They can't help separate passes from fails, so I plan to remove them.
- 33 rows repeat an earlier timestamp. I will keep them, since a shared timestamp alone doesn't show they are duplicate records.
- Sensor names are anonymized, so I can't say what any sensor physically measures.
- No data has been removed yet. Cleaning rules will be decided and documented on day 3.