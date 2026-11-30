-- Which communities drove the citywide rise to the peak year, and the fall since?
-- Same base/peak/end years and equal Jan..cutoff months as category_change.sql.
-- Shares are of the change across known communities (unknown codes excluded).
WITH c AS (
  SELECT community_area,
         SUM(year = :base_year) AS base_n,
         SUM(year = :peak_year) AS peak_n,
         SUM(year = :end_year)  AS end_n
  FROM crimes
  WHERE month <= :comparison_months
    AND year IN (:base_year, :peak_year, :end_year)
    AND community_area IS NOT NULL
  GROUP BY community_area)
SELECT c.community_area, a.name AS community_name, base_n, peak_n, end_n,
       peak_n - base_n AS rise,
       1.0 * (peak_n - base_n) / NULLIF(SUM(peak_n - base_n) OVER (), 0) AS rise_share,
       1.0 * (peak_n - base_n) / NULLIF(base_n, 0) AS rise_pct,
       end_n - peak_n AS fall,
       1.0 * (end_n - peak_n) / NULLIF(SUM(end_n - peak_n) OVER (), 0) AS fall_share,
       1.0 * (end_n - peak_n) / NULLIF(peak_n, 0) AS fall_pct
FROM c
JOIN community_areas AS a ON a.area_num = c.community_area
ORDER BY rise DESC, c.community_area;
