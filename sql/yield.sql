SELECT COUNT(*) AS units,
       SUM(passed) AS passes,
       ROUND(100.0 * AVG(passed), 2) AS yield_pct
FROM fact_test_result;

WITH weekly AS (
    SELECT d.week_start, COUNT(*) AS units, SUM(f.passed) AS passes
    FROM fact_test_result f
    JOIN dim_date d ON d.date_id = f.date_id
    GROUP BY d.week_start
)
SELECT week_start, units, passes,
       ROUND(100.0 * passes / units, 2) AS yield_pct,
       ROUND(100.0 * SUM(passes) OVER w / SUM(units) OVER w, 2) AS rolling_4wk_pct
FROM weekly
WINDOW w AS (ORDER BY week_start ROWS BETWEEN 3 PRECEDING AND CURRENT ROW)
ORDER BY week_start;
