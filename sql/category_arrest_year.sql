-- Recorded arrest share by category and year, equal Jan..cutoff months.
-- Recent years have had less time for arrest flags to be updated.
SELECT primary_type, year, COUNT(*) AS incidents, SUM(arrest) AS arrests,
       1.0 * SUM(arrest) / COUNT(*) AS arrest_rate
FROM crimes
WHERE month <= :comparison_months
GROUP BY primary_type, year
ORDER BY primary_type, year;
