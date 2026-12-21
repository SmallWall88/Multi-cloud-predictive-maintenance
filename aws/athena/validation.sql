-- Recovered from Athena history; replace YOUR_BUCKET before CTAS. Run each statement individually.

-- Original Athena execution: 2026-11-22T22:55:33.212-07:00; scanned 0 MB; runtime 457 ms
SELECT COUNT(*) AS row_count
FROM silver_ai4i;

-- Original Athena execution: 2026-11-22T22:57:13.888-07:00; scanned 0 MB; runtime 1.04 sec
SELECT COUNT(*) AS row_count
FROM silver_metropt;

-- Original Athena execution: 2026-11-22T22:57:41.689-07:00; scanned 0.75 KB; runtime 448 ms
SELECT COUNT(*) AS total_rows,
       SUM(machine_failure) AS failures,
       ROUND(100.0 * CAST(SUM(machine_failure) AS DOUBLE) / COUNT(*), 2)
           AS failure_rate_pct
FROM silver_ai4i;

-- Original Athena execution: 2026-11-22T22:58:04.731-07:00; scanned 3.29 KB; runtime 910 ms
SELECT quality_type,
       COUNT(*) AS units,
       SUM(machine_failure) AS failures,
       ROUND(100.0 * CAST(SUM(machine_failure) AS DOUBLE) / COUNT(*), 2)
           AS failure_rate_pct
FROM silver_ai4i
GROUP BY quality_type
ORDER BY failure_rate_pct DESC;

-- Original Athena execution: 2026-11-22T23:09:18.060-07:00; scanned 0.27 KB; runtime 483 ms
SELECT *
FROM gold_failure_by_quality
ORDER BY failure_rate_pct DESC;

-- Original Athena execution: 2026-11-22T23:09:42.368-07:00; scanned 5.41 KB; runtime 485 ms
SELECT *
FROM gold_metropt_daily
WHERE failure_report_day = 1
ORDER BY event_date;

-- Original Athena execution: 2026-12-03T11:22:57.698-07:00; scanned 5.39 KB; runtime 719 ms
SELECT * FROM gold_metropt_daily ORDER BY event_date;

-- Original Athena execution: 2026-12-13T10:53:59.047-07:00; scanned 0.75 KB; runtime 684 ms
SELECT COUNT(*) AS ai4i_rows,
       SUM(machine_failure) AS ai4i_failures
FROM silver_ai4i;

-- Original Athena execution: 2026-12-13T10:55:13.883-07:00; scanned 0.18 KB; runtime 672 ms
SELECT quality_type, units, failures, failure_rate_pct
FROM gold_failure_by_quality
ORDER BY failure_rate_pct DESC;

-- Original Athena execution: 2026-12-13T10:56:08.028-07:00; scanned 0 MB; runtime 834 ms
SELECT
    (SELECT COUNT(*) FROM silver_metropt) AS metropt_silver_rows,
    (SELECT COUNT(*) FROM gold_metropt_daily) AS metropt_gold_days;
