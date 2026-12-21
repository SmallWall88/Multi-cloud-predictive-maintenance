-- Transcribed from capstone Appendix A (not in query history).
WITH bands AS (
 SELECT quality_type, machine_failure,
 CASE WHEN tool_wear_min < 100 THEN '0-99'
 WHEN tool_wear_min < 200 THEN '100-199' ELSE '200+' END AS wear_band
 FROM silver_ai4i
)
SELECT COALESCE(wear_band, 'All wear') AS wear_group,
 COALESCE(quality_type, 'All tiers') AS quality_tier,
 COUNT(*) AS observations, SUM(machine_failure) AS failures,
 ROUND(100.0 * CAST(SUM(machine_failure) AS DOUBLE)/COUNT(*), 2) AS failure_rate_pct
FROM bands
GROUP BY GROUPING SETS ((), (quality_type), (wear_band, quality_type))
ORDER BY wear_group, quality_tier;
