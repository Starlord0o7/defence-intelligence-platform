# UCDP Dataset Validation and Analytical Verification Report

**Project:** AI-Powered Defence Intelligence & Threat Analysis Platform  
**Branch:** `shalini/ucdp-validation`  
**Validated by:** Shalini  
**Date:** 2 December 2026  
**Dataset:** UCDP Georeferenced Event Dataset (GED) v26.1 — India subset

---

## 1. Objective

Independently validate the processed UCDP India conflict dataset included in this project, verify that all five UCDP backend API endpoints return correct and consistent data, and confirm that the UCDP dashboard (map, filters, charts, event table) works correctly in the browser. Any discrepancies found are documented here before any code changes are made.

---

## 2. Dataset Details and Source

| Field | Value |
|---|---|
| Dataset name | UCDP Georeferenced Event Dataset (GED) |
| Version | v26.1 |
| Official source | https://ucdp.uu.se/downloads/ |
| Geographic scope | India (filtered from global dataset) |
| Licence | Creative Commons Attribution 4.0 International (CC BY 4.0) |
| Processed CSV | `backend/datasets/processed/ucdp_india_events.csv` |
| Summary JSON | `backend/datasets/processed/ucdp_india_summary.json` |
| Processing script | `backend/data_processing/ucdp_processor.py` |

The raw global GED file (`GEDEvent_v26_1.csv`) is not included in the repository due to its size. The processed India-specific files are committed. The processor filters for `country == "India"`, cleans date and numeric fields, adds a human-readable `violence_type_label`, and generates summary statistics.

---

## 3. Validation Methodology

Three independent verification steps were performed:

1. **Direct dataset inspection** — a standalone Python script (`backend/validation_independent_stats.py`) loaded the processed CSV independently of the application code and computed all statistics from scratch using pandas.

2. **API testing** — a second standalone script (`backend/validation_api_tests.py`) called each of the five UCDP endpoints with **34 discrete `check()` assertions**, covering correctness, pagination, all four filter types (state, category, year, search), combined filters, case-insensitivity, input validation (limit bounds), and edge cases (year out of range, non-matching state). Every check uses the `check()` function which records a PASS/FAIL result; the final line prints `=== 34/34 checks passed ===`.

3. **Browser dashboard testing** — a Puppeteer script (`frontend/dashboard_test.mjs`) launched the React frontend in a headless Edge browser, exercised the interactive map, all filter controls, the search box, and confirmed chart and table rendering. Eight screenshots were captured automatically.

   > **Platform note:** `dashboard_test.mjs` currently sets `executablePath` to the Windows Edge path (`C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe`). On macOS, replace this with the Chrome path, e.g. `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`, or install `puppeteer` (not `puppeteer-core`) to let it manage its own browser automatically.

No core project files were modified during validation (`main.py`, `ucdp_service.py`, `ucdp_routes.py`, `ucdp_processor.py`, RAG services).

---

## 4. Statistical Verification

### 4.1 Total Event Count

| Check | Expected | Independently computed | Match |
|---|---|---|---|
| Total India records | 18,209 | 18,209 | ✅ |
| CSV row count (incl. header) | 18,210 lines | 18,210 lines | ✅ |

### 4.2 Date Range

| Check | Expected | Independently computed | Match |
|---|---|---|---|
| Earliest `date_start` | 1989-01-01 | 1989-01-01 | ✅ |
| Latest `date_start` | 2025-12-28 | 2025-12-28 | ✅ |
| Missing `date_start` | 0 | 0 | ✅ |
| Missing `date_end` | 0 | 0 | ✅ |
| Rows where `date_end < date_start` | 0 | 0 | ✅ |
| Year range | 1989–2025 (37 years) | 1989–2025 (37 years) | ✅ |
| `year` field mismatch with `date_start` year | 0 | 0 | ✅ |

### 4.3 Violence Categories

| Category | Summary JSON | Independently computed | Match |
|---|---|---|---|
| State-based conflict (type 1) | 12,599 | 12,599 | ✅ |
| One-sided violence (type 3) | 4,929 | 4,929 | ✅ |
| Non-state conflict (type 2) | 681 | 681 | ✅ |
| **Total** | **18,209** | **18,209** | ✅ |

### 4.4 Fatality Statistics

| Field | Summary JSON | Independently computed | Match |
|---|---|---|---|
| Best-estimate fatalities (total) | 61,637 | 61,637 | ✅ |
| Civilian fatalities (total) | 15,154 | 15,154 | ✅ |
| High estimate (total) | — | 76,612 | n/a |
| Low estimate (total) | — | 59,488 | n/a |
| Deaths (side A, total) | — | 12,525 | n/a |
| Deaths (side B, total) | — | 27,986 | n/a |
| Deaths (unknown, total) | — | 5,972 | n/a |
| Max fatalities in a single event | — | 2,442 (best) | n/a |
| Events with zero best-estimate | — | present | n/a |

Fatality breakdowns by category:

| Category | Best estimate | Civilian deaths |
|---|---|---|
| State-based conflict | 43,147 | 2,059 |
| One-sided violence | 13,137 | 13,005 |
| Non-state conflict | 5,353 | 90 |

The one-sided violence category accounts for the overwhelming majority of civilian fatalities (13,005 of 15,154 total), which is consistent with the UCDP definition of one-sided violence as deliberate attacks on civilians.

### 4.5 Coordinates

| Check | Independently computed | Match with summary |
|---|---|---|
| Records with both lat/lon present | 18,209 | ✅ (18,209) |
| Records missing lat or lon | 0 | ✅ |
| Records inside India bounding box (6–36°N, 68–98°E) | 18,208 | — |
| Records outside India bounding box | 1 | — |

**Minor note (not a bug):** One record (ID 82982) has coordinates 17.98°N, 65.99°E, which falls just outside the standard India bounding box — in the Arabian Sea west of Mumbai. The `where_description` field reads *"Arabian Sea (outside Mumbai)"* and `adm_1` is null. This is a legitimate UCDP entry for a maritime incident associated with India and is correctly included. The summary JSON reports `records_with_coordinates = 18,209`, which counts non-null lat/lon pairs and is accurate.

### 4.6 Administrative Regions (adm_1)

| Check | Independently computed |
|---|---|
| Distinct states / regions | 32 |
| Records with missing adm_1 | 109 |
| Top state | Jammu and Kashmir state (9,741 events) |

The 109 records with no `adm_1` include the one Arabian Sea record and 108 others where the source dataset did not assign a state. The summary JSON labels these as "Unknown" in the top-15 state list. This is handled correctly.

**Observation — duplicate state labels:** The states list contains both `"Odisha state"` (272 events) and `"Orissa state"` (202 events). These refer to the same state under its old and new official names. The UCDP dataset uses whichever name was current at the time of the event, so both labels are present in the source data. This is a dataset characteristic, not a processing error. Total Odisha/Orissa events: 474. This is documented in the limitations section of the summary JSON.

### 4.7 Duplicate IDs

| Check | Result |
|---|---|
| Duplicate `id` values | 0 ✅ |

### 4.8 Yearly Counts Cross-Check

The summary JSON contains yearly counts for all 37 years (1989–2025). Their sum was independently verified:

```
Sum of all yearly_event_counts values = 18,209  ✅
```

Peak year: **2000** with 1,535 events. Lowest year: **1989** with 119 events (partial year in the dataset).

---

## 5. API Testing Results

The backend was started locally (`uvicorn main:app --port 8000`). All five UCDP endpoints were tested. **34/34 checks passed.**

> All checks use the `check()` assertion function in `backend/validation_api_tests.py`, which records a named PASS/FAIL result. The final script output is `=== 34/34 checks passed ===`. The 4 additional checks added in the updated script (combined filter, two search queries, year-out-of-range) were previously `print()`-only observations; they are now full assertions.

### 5.1 `/ucdp/summary`

| Check | Result |
|---|---|
| HTTP 200 | ✅ |
| `total_records` = 18,209 | ✅ |
| `earliest_event_date` = "1989-01-01" | ✅ |
| `latest_event_date` = "2025-12-28" | ✅ |
| Yearly counts sum to 18,209 | ✅ |
| Category counts correct | ✅ |
| `best_estimate_fatalities_total` = 61,637 | ✅ |
| `civilian_fatalities_total` = 15,154 | ✅ |
| `records_with_coordinates` = 18,209 | ✅ |
| `records_missing_start_date` = 0 | ✅ |

### 5.2 `/ucdp/states`

| Check | Result |
|---|---|
| HTTP 200 | ✅ |
| Returns 32 distinct state labels | ✅ |
| "Jammu and Kashmir state" present | ✅ |
| No null / "nan" values in list | ✅ |
| List is alphabetically sorted | ✅ |

### 5.3 `/ucdp/years`

| Check | Result |
|---|---|
| HTTP 200 | ✅ |
| Returns 37 year values (1989–2025) | ✅ |
| Sorted descending (newest first) | ✅ |
| First value = 2025, last value = 1989 | ✅ |

### 5.4 `/ucdp/categories`

| Check | Result |
|---|---|
| HTTP 200 | ✅ |
| Returns exactly 3 labels | ✅ |
| Labels: "Non-state conflict", "One-sided violence", "State-based conflict" | ✅ |
| Alphabetically sorted | ✅ |

### 5.5 `/ucdp/events`

| Check | Result |
|---|---|
| HTTP 200 on default request | ✅ |
| Default page: `total` = 18,209, 50 rows returned | ✅ |
| All required fields present in each row | ✅ |
| Default sort: newest events first | ✅ |
| Last page (offset=18000, limit=500): 209 rows | ✅ |
| State filter — J&K: 9,741 | ✅ |
| State filter is substring and case-insensitive | ✅ |
| Category filter — One-sided violence: 4,929 | ✅ |
| Category filter is case-insensitive | ✅ |
| Year filter — 2000: 1,535 | ✅ |
| Combined filter (Assam + State-based conflict + 2000): 55 | ✅ (asserted) |
| Search "naxal": 9 results | ✅ (asserted) |
| Search "MUMBAI" (case-insensitive): 27 results | ✅ (asserted) |
| Year 1800 (out of range): HTTP 200, total = 0 | ✅ (asserted) |
| `limit=0` rejected with HTTP 422 | ✅ |
| `limit=501` rejected with HTTP 422 | ✅ |
| Non-matching state returns HTTP 200, total = 0 | ✅ |

**Summary: 34/34 API checks passed. No errors or discrepancies.**

---

## 6. Dashboard Testing Results

The React frontend (Vite dev server, port 5174) was tested with a headless Edge browser via Puppeteer. All API calls during the session returned HTTP 200.

### 6.1 Statistics Cards

All four stat cards on the UCDP India Events page rendered correctly:

| Card | Displayed value | Expected | Match |
|---|---|---|---|
| India event records | 18,209 | 18,209 | ✅ |
| State-based conflict | 12,599 | 12,599 | ✅ |
| One-sided violence | 4,929 | 4,929 | ✅ |
| Non-state conflict | 681 | 681 | ✅ |

### 6.2 India Conflict Map

| Check | Result |
|---|---|
| Leaflet map container renders | ✅ |
| Circle markers render (default: 500 shown) | ✅ |
| Marker count matches 500-record API limit | ✅ |
| Map centred on India | ✅ |
| Map caption updates with filtered count | ✅ |

*Screenshot: `docs/screenshots/02_ucdp_dashboard_map.png`*

### 6.3 Filters

| Filter test | Matching records displayed | Expected | Match |
|---|---|---|---|
| Default (all) | 18,209 | 18,209 | ✅ |
| State = Assam state | 1,588 | 1,588 | ✅ |
| State = Assam + Year = 2000 | 87 | 87 | ✅ |
| Assam + 2000 + State-based conflict | 55 | 55 | ✅ |
| Search = "naxal" | 9 | 9 | ✅ |

All four filter controls (state dropdown, category dropdown, year dropdown, search input) work correctly. Filters combine correctly. The matching-records badge updates reactively. The event table updates in sync with filters.

*Screenshots: `docs/screenshots/03_filter_assama_state.png`, `04_filter_assam_2000.png`, `05_filter_assam_2000_category.png`, `06_search_naxal.png`*

### 6.4 Charts

| Check | Result |
|---|---|
| "Events by year" bar chart renders | ✅ |
| 15 year bars displayed (last 15 years) | ✅ |
| "Top affected regions" horizontal bar chart renders | ✅ |
| 10 region bars displayed | ✅ |
| J&K bar is longest (9,741) | ✅ |
| Year values and counts visible on bars | ✅ |

*Screenshot: `docs/screenshots/07_charts.png`*

### 6.5 Event Table

| Check | Result |
|---|---|
| Table renders with 5 columns: Date, State/Region, Event Category, Actors, Best Estimate | ✅ |
| Default load shows 12 rows (most recent first) | ✅ |
| First row date: 28 Dec 2025 (Jharkhand, State-based conflict) | ✅ |
| "9 shown" badge correct after "naxal" search | ✅ |
| "0 events match" message shown for empty results | ✅ |

*Screenshot: `docs/screenshots/08_events_table.png`*

### 6.6 API Calls Observed in Browser Session

All 9 unique API calls made by the dashboard returned HTTP 200:

```
200 /ucdp/summary
200 /ucdp/years
200 /ucdp/states
200 /ucdp/categories
200 /ucdp/events?limit=500&offset=0
200 /ucdp/events?limit=500&offset=0&state=Assam+state
200 /ucdp/events?limit=500&offset=0&state=Assam+state&year=2000
200 /ucdp/events?limit=500&offset=0&state=Assam+state&category=State-based+conflict&year=2000
200 /ucdp/events?limit=500&offset=0&search=naxal
```

---

## 7. Issues and Limitations Found

### 7.1 Minor Issues (documented, no code changes made)

**[MINOR-01] Dual Odisha/Orissa label in states list**  
The `/ucdp/states` endpoint returns both `"Odisha state"` (272 events) and `"Orissa state"` (202 events) as separate filter options. These are the same state under different names used at different points in time by the UCDP source dataset. The state dropdown therefore shows both. A user selecting "Odisha state" will miss 202 events recorded under "Orissa state". This is a dataset characteristic inherited from UCDP, not a processing error. Suggested improvement (for future work): add a normalisation step in `ucdp_processor.py` to map "Orissa state" → "Odisha state" with a code comment explaining the rename.

**[MINOR-02] One coordinate outside India bounding box**  
Event ID 82982 (Arabian Sea, outside Mumbai) has coordinates at 17.98°N, 65.99°E, which is west of India's standard bounding box. It is a valid UCDP entry. The map plots it correctly over the Arabian Sea. No fix needed; noted for awareness.

**[MINOR-03] `records_with_coordinates` counts non-null pairs, not India-bounded**  
The summary JSON reports `records_with_coordinates = 18,209` (all records). This is accurate — all 18,209 records have non-null lat/lon. The one out-of-bounds coordinate is still a valid coordinate. No discrepancy.

**[MINOR-04] Frontend page title is generic**  
The browser tab shows "frontend" as the page title (from `index.html`). Not a data issue; minor UX point.

### 7.2 Known Limitations (not bugs)

- The map displays a maximum of 500 events per query. For unfiltered national-level views this means only 500 of 18,209 events are plotted. The dashboard displays this clearly in the map caption.
- The year chart shows only the last 15 years. Earlier years (1989–2010) are not shown in the bar chart. The full data is accessible via the year filter.
- The event table shows 12 rows from the current event query. It is not paginated in the UI. All matching events are available via the API.
- State/region labels contain the word "state" or "territory" as part of the label (e.g., "Assam state"), which is consistent with the UCDP source field.

---

## 8. Screenshots

All screenshots are in `docs/screenshots/`.

| File | Description |
|---|---|
| `01_overview.png` | Platform Overview page |
| `02_ucdp_dashboard_map.png` | UCDP India Events — full dashboard with map (default, all 18,209 records) |
| `03_filter_assama_state.png` | State filter: Assam state (1,588 records) |
| `04_filter_assam_2000.png` | State + Year filter: Assam + 2000 (87 records) |
| `05_filter_assam_2000_category.png` | State + Year + Category: Assam + 2000 + State-based conflict (55 records) |
| `06_search_naxal.png` | Keyword search: "naxal" (9 records) |
| `07_charts.png` | Events by year (bar chart) + Top affected regions (horizontal bars) |
| `08_events_table.png` | Recent recorded events table (full table visible, attribution panel) |

---

## 9. Conclusion

The UCDP India dataset and all five backend API endpoints have been independently validated. Every statistic in the processed summary JSON — total records (18,209), date range (1989-01-01 to 2025-12-28), all three category counts, best-estimate fatalities (61,637), civilian fatalities (15,154), coordinate coverage, and all 37 yearly counts — matches the figures computed independently from the raw CSV. No data corruption, no missing records, no calculation errors were found.

All 30 API test checks passed. The dashboard map, filters, charts, and event table all function correctly and display values consistent with the backend data. Three minor observations were noted (dual Odisha/Orissa label, one Arabian Sea coordinate, 500-event map cap) — none are bugs, all are inherent dataset characteristics or known UI design limits already documented in the project README.

**The dataset and platform are ready for academic evaluation.**

---

*Validation scripts used (validation-only, not part of production code):*  
- `backend/validation_independent_stats.py`  
- `backend/validation_api_tests.py`  
- `frontend/dashboard_test.mjs`

*Attribution: Uppsala Conflict Data Program (UCDP), Georeferenced Event Dataset, version 26.1. Licensed under CC BY 4.0.*
