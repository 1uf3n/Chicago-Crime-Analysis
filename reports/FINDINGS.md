# Findings from the frozen extract

Extraction date: 10 November 2026. Scope: 1 January 2020–31 October 2026 inclusive. Source: City of Chicago Crimes API, `ijzp-q8t2`. These are exploratory descriptions of one extract. The City cautions against time comparisons, and preliminary records can change.

- **Records:** 1,620,720. Unknown community codes: 2,351 (0.145%). Missing/invalid coordinate pairs: 25,839 (1.59%).
- **Comparable annual counts:** 2023 is highest at 221,027. January–October 2026 has 195,294, versus 202,106 in 2025 (-3.4%).
- **Motor vehicle theft:** highest comparable count in 2023 (24,771); 2026 has 15,165 (-38.8% versus that peak).
- **Timing:** the largest hourly bin is 00:00 (117,012); Friday has the largest weekday total (238,280). Pooled counts are not exposure-adjusted, and recorded times may be approximate.
- **Seasonality:** among complete years 2020–2025, Summer averages 701.2 incidents/day, versus 602.5 in Winter.
- **Geography:** Austin has the largest recorded total (84,214). These are counts, not population-normalized risks.
- **Arrest share over time:** in comparable January–October windows, the recorded arrest share fell from 16.4% (29,476/179,825) in 2020 to 12.1% (24,137/199,561) in 2022, then recovered to 16.3% (32,902/202,106) in 2025 and 15.5% in 2026. Newer cases have had less time to be updated, which would push recent shares down, so the recovery is unlikely to be an artifact of case maturity.
- **Domestic-flag share:** in comparable January–October windows, the share of records flagged domestic fell from 23.2% (40,587/175,115) in 2021 to 18.0% (39,720/221,027) in 2023 and was 19.2% in 2026. Domestic counts stayed near 38,000–41,000 each year, so the falling share reflects growth in non-domestic records rather than fewer domestic ones.
- **Arrest category comparison:** among the seven largest categories, BATTERY has 48,737/292,283 marked arrest (16.7%), versus 2,961/114,769 (2.6%) for DECEPTIVE PRACTICE.
- **Arrest community comparison:** among the seven largest communities, North Lawndale has 11,095/45,927 (24.2%), versus 3,864/47,142 (8.2%) in West Town. Crime mix and case maturity are uncontrolled.
- **Crime-mix-adjusted community comparison:** weighting each community's category-specific arrest shares by the citywide category mix (`sql/area_adjusted.sql`), North Lawndale falls from 24.2% to 14.7% and West Town rises from 8.2% to 12.6%. Among the seven largest communities the spread narrows from 16.0 to 7.6 percentage points, and the Loop (19.7%) ranks highest. Much of the crude gap reflects which categories are recorded in each community. Case maturity remains uncontrolled.

## What drove the rise and fall (category contributions)

- **Rise, 2021→2023 (Jan–Oct):** records grew by 45,912. Motor vehicle theft contributed 16,330 (36%) and theft 14,491 (32%), together about two-thirds. All other categories combined grew about 11% (133,522→148,613), versus 26% for the total.
- **Fall, 2023→2026:** records fell by 25,733. Motor vehicle theft accounts for 9,606 (37%), theft 5,477 (21%) and robbery 5,074 (20%). Burglary moved the other way (+5,570).
- **Inside motor vehicle theft:** completed AUTOMOBILE thefts rose from 7,656 (2021) to 17,083 (2023). ATTEMPT – AUTOMOBILE rose from 127 to 5,887, a 46-fold increase, then fell to 1,495 in 2026. The surge was concentrated in automobiles, and attempts grew fastest.
- **Inside theft:** RETAIL THEFT roughly doubled, from 4,957 (2021) to 10,467 (2026), even as overall theft fell after 2024.
- **Recording changes:** `label_changes.csv` shows THEFT FROM MOTOR VEHICLE becoming common from August 2024 and BURGLARY FROM MOTOR VEHICLE from September 2024 (both near zero before). Burglary's 2023→2026 increase comes entirely from the new label (0→6,860), while other burglary fell (6,190→4,901). Some category movements after mid-2024 therefore likely reflect classification rather than behavior. This illustrates the City's caution about time comparisons.

## Traceability

Use `annual.csv`, `category_year.csv`, `category_change.csv`, `subtype_year.csv`, `label_changes.csv`, `time.csv`, `areas.csv`, `categories.csv` and `analysis.json` to verify the findings. `analysis.json` includes day-normalized season summaries. Numerators and denominators are preserved. `run.json` is labeled as offline replay for the delivered execution, so its extract-node timing measures manifest reading, not the original API download.
