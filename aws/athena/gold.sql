-- Recovered from Athena history; replace YOUR_BUCKET before CTAS. Run each statement individually.

-- Original Athena execution: 2026-11-22T23:08:25.824-07:00; scanned 20.14 KB; runtime 1.174 sec
CREATE TABLE gold_failure_by_quality
WITH (
    format = 'PARQUET',
    write_compression = 'SNAPPY',
    external_location = 's3://YOUR_BUCKET/gold/failure_by_quality/'
) AS
SELECT quality_type,
       COUNT(*) AS units,
       SUM(machine_failure) AS failures,
       ROUND(100.0 * CAST(SUM(machine_failure) AS DOUBLE) / COUNT(*), 2)
           AS failure_rate_pct,
       ROUND(AVG(temp_delta_k), 2) AS avg_temp_delta_k,
       ROUND(AVG(tool_wear_min), 1) AS avg_tool_wear_min
FROM silver_ai4i
GROUP BY quality_type;

-- Original Athena execution: 2026-11-22T23:08:49.181-07:00; scanned 4.46 MB; runtime 1.968 sec
CREATE TABLE gold_metropt_daily
WITH (
    format = 'PARQUET',
    write_compression = 'SNAPPY',
    external_location = 's3://YOUR_BUCKET/gold/metropt_daily/'
) AS
SELECT event_date,
       COUNT(*) AS readings,
       ROUND(AVG(oil_temperature), 2) AS avg_oil_temp_c,
       ROUND(AVG(motor_current), 3) AS avg_motor_current_a,
       ROUND(AVG(tp2), 3) AS avg_tp2_bar,
       CASE WHEN event_date IN (
           DATE '2020-04-18', DATE '2020-05-29', DATE '2020-05-30',
           DATE '2020-06-05', DATE '2020-06-06', DATE '2020-06-07',
           DATE '2020-07-15'
       ) THEN 1 ELSE 0 END AS failure_report_day
FROM silver_metropt
GROUP BY event_date;
