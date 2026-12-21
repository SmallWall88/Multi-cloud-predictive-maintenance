-- Recovered from Athena history; replace YOUR_BUCKET before CTAS. Run each statement individually.

-- Original Athena execution: 2026-11-22T23:00:33.146-07:00; scanned 465.02 KB; runtime 1.035 sec
SELECT event_date,
       COUNT(*) AS readings,
       ROUND(AVG(oil_temperature), 2) AS avg_oil_temp_c,
       ROUND(AVG(motor_current), 3) AS avg_motor_current_a
FROM silver_metropt
WHERE event_month = '2020-06'
GROUP BY event_date
ORDER BY event_date;

-- Original Athena execution: 2026-11-22T23:02:16.573-07:00; scanned 3.32 MB; runtime 1.47 sec
SELECT event_date,
       COUNT(*) AS readings,
       ROUND(AVG(oil_temperature), 2) AS avg_oil_temp_c,
       ROUND(AVG(motor_current), 3) AS avg_motor_current_a
FROM silver_metropt
GROUP BY event_date
ORDER BY event_date;
