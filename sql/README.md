# SQL analysis

These are the actual SQL files executed by `src/pipeline.py:analyze`, not duplicate examples. They query the SQLite `crimes` table after extraction and cleaning. The pipeline binds `comparison_months` and `last_year` from the configured exclusive cutoff. The current study uses 10 and 2026. After `annual.sql` runs, it also binds `base_year` (lowest year before the peak), `peak_year` and `end_year` from the annual totals: 2021, 2023 and 2026 for this snapshot.

| File | SQL concepts | Output |
|---|---|---|
| annual.sql | WHERE, GROUP BY, COUNT, SUM, ORDER BY | Comparable annual totals |
| category_year.sql | Multiple grouping columns | Category/year trends |
| monthly.sql | Calendar grouping | Monthly counts |
| time.sql | Weekday/hour grouping | Temporal heatmap |
| season.sql | Filter complete years | Seasonal counts |
| areas.sql | LEFT JOIN to `community_areas`, NULL grouping, numeric division | Community names, counts and arrest shares |
| categories.sql | Aggregation and calculated ratio | Category arrest shares |
| domestic.sql | Equal-month filter, calculated ratio | Domestic-flag share by year |
| category_change.sql | CTE, conditional SUM, window function `SUM() OVER ()`, NULLIF | Each category's share of the rise to the peak year and the fall since |
| subtype_year.sql | Three grouping columns | Source sub-type (description) counts by year |
| label_changes.sql | Multiple CTEs, scalar subquery, conditional MIN | Sub-types that appear abruptly, flagging likely recording changes |
| area_adjusted.sql | Two CTEs, JOIN USING, weighted average (direct standardization) | Crude and crime-mix-adjusted arrest share by community |
| area_profile.sql | Partitioned window sums, `ROW_NUMBER() OVER (PARTITION BY …)` | Each community's three largest categories, shares and location quotients |
| area_change.sql | CTE, conditional SUM, `SUM() OVER ()`, NULLIF | Each community's share of the rise to the peak year and the fall since |
| category_arrest_year.sql | Equal-month filter, two grouping columns | Recorded arrest share by category and year |
| arrest_composition.sql | Window over an aggregate, `SUM(SUM(…)) OVER ()` | Each category's share of records versus share of arrests |

Run the pipeline first to create `data/crimes.sqlite`. Example using Python, with no SQLite CLI dependency:

```python
import sqlite3
from pathlib import Path

with sqlite3.connect("data/crimes.sqlite") as db:
    query = Path("sql/annual.sql").read_text()
    for row in db.execute(query, {"comparison_months": 10}):
        print(row)
```

Counts represent source records. Arrest share is SUM(arrest)/COUNT(*), not a conviction or official clearance rate. Spatial NULLs stay in aggregate tables. Seasonal day normalization takes place in Python after SQL aggregation.
