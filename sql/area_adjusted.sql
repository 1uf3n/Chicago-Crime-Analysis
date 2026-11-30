-- Crime-mix-adjusted recorded arrest share by community (direct standardization).
-- Each community's category-specific arrest shares are weighted by the citywide
-- category mix, so communities are compared as if they had the same crime mix.
-- Dividing by SUM(weight) renormalizes when a community lacks some categories.
-- Still descriptive: case age and reporting practices remain uncontrolled.
WITH city AS (
  SELECT primary_type, 1.0 * COUNT(*) / (SELECT COUNT(*) FROM crimes) AS weight
  FROM crimes
  GROUP BY primary_type),
cell AS (
  SELECT community_area, primary_type,
         COUNT(*) AS incidents, SUM(arrest) AS arrests,
         1.0 * SUM(arrest) / COUNT(*) AS rate
  FROM crimes
  WHERE community_area IS NOT NULL
  GROUP BY community_area, primary_type)
SELECT cell.community_area, a.name AS community_name,
       SUM(cell.incidents) AS incidents, SUM(cell.arrests) AS arrests,
       1.0 * SUM(cell.arrests) / SUM(cell.incidents) AS crude_arrest_rate,
       SUM(cell.rate * city.weight) / SUM(city.weight) AS adjusted_arrest_rate
FROM cell
JOIN city USING (primary_type)
JOIN community_areas AS a ON a.area_num = cell.community_area
GROUP BY cell.community_area, a.name
ORDER BY incidents DESC;
