-- Source sub-type (description) counts per year over equal months.
-- Shows what changed inside a category, e.g. attempted vs completed vehicle thefts.
SELECT year, primary_type, description,
       COUNT(*) AS incidents, SUM(arrest) AS arrests
FROM crimes
WHERE month <= :comparison_months
GROUP BY year, primary_type, description
ORDER BY primary_type, description, year;
