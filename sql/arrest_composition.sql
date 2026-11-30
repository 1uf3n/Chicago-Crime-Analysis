-- Share of all records versus share of all arrest-flagged records, by category.
-- Categories such as NARCOTICS are usually recorded because of an arrest, so
-- they make up far more of the arrests than of the records.
SELECT primary_type, COUNT(*) AS incidents, SUM(arrest) AS arrests,
       1.0 * SUM(arrest) / COUNT(*) AS arrest_rate,
       1.0 * COUNT(*) / SUM(COUNT(*)) OVER () AS record_share,
       1.0 * SUM(arrest) / SUM(SUM(arrest)) OVER () AS arrest_share
FROM crimes
GROUP BY primary_type
ORDER BY arrests DESC, primary_type;
