-- What each community's records consist of: its three largest categories.
-- share = category records / all known-community records in that community.
-- location_quotient = community share / citywide share; above 1 means the
-- category is over-represented there. Unknown community codes are excluded.
WITH cell AS (
  SELECT community_area, primary_type, COUNT(*) AS incidents
  FROM crimes
  WHERE community_area IS NOT NULL
  GROUP BY community_area, primary_type),
scored AS (
  SELECT community_area, primary_type, incidents,
         1.0 * incidents / SUM(incidents) OVER (PARTITION BY community_area) AS share,
         1.0 * SUM(incidents) OVER (PARTITION BY primary_type) / SUM(incidents) OVER () AS city_share,
         ROW_NUMBER() OVER (PARTITION BY community_area ORDER BY incidents DESC, primary_type) AS rank_in_area
  FROM cell)
SELECT s.community_area, a.name AS community_name, s.rank_in_area, s.primary_type,
       s.incidents, s.share, s.city_share, s.share / s.city_share AS location_quotient
FROM scored AS s
JOIN community_areas AS a ON a.area_num = s.community_area
WHERE s.rank_in_area <= 3
ORDER BY s.community_area, s.rank_in_area;
