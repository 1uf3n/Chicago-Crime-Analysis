-- Sub-types that were rare in the first study year (<100 records) but later
-- reach 100 records in a single month. That pattern suggests a new or renamed
-- source label (a recording change), so sub-type trends across it need care.
WITH monthly AS (
  SELECT primary_type, description, year * 100 + month AS ym, COUNT(*) AS n
  FROM crimes
  GROUP BY primary_type, description, ym),
start AS (SELECT MIN(year) * 100 + 12 AS first_year_end FROM crimes),
labels AS (
  SELECT primary_type, description,
         MIN(CASE WHEN n >= 100 THEN ym END) AS first_month_100,
         SUM(CASE WHEN ym <= (SELECT first_year_end FROM start) THEN n ELSE 0 END)
           AS first_year_records
  FROM monthly
  GROUP BY primary_type, description)
SELECT primary_type, description, first_month_100, first_year_records
FROM labels
WHERE first_month_100 > (SELECT first_year_end FROM start)
  AND first_year_records < 100
ORDER BY first_month_100, primary_type, description;
