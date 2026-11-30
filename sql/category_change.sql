-- Which categories drove the rise to the peak year, and the fall since?
-- Base, peak and end years come from annual.sql results (equal Jan..cutoff months).
-- rise_share / fall_share = each category's part of the citywide change.
WITH c AS (
  SELECT primary_type,
         SUM(year = :base_year) AS base_n,
         SUM(year = :peak_year) AS peak_n,
         SUM(year = :end_year)  AS end_n
  FROM crimes
  WHERE month <= :comparison_months
    AND year IN (:base_year, :peak_year, :end_year)
  GROUP BY primary_type)
SELECT primary_type, base_n, peak_n, end_n,
       peak_n - base_n AS rise,
       1.0 * (peak_n - base_n) / NULLIF(SUM(peak_n - base_n) OVER (), 0) AS rise_share,
       end_n - peak_n AS fall,
       1.0 * (end_n - peak_n) / NULLIF(SUM(end_n - peak_n) OVER (), 0) AS fall_share
FROM c
ORDER BY rise DESC, primary_type;
