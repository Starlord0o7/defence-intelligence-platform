"""Validation-only: test UCDP API endpoints against independent stats."""
import json
import requests

BASE = "http://127.0.0.1:8000"
results = []

def check(name, ok, detail):
    results.append((name, ok, detail))
    print(("PASS" if ok else "FAIL"), "-", name, "-", detail)

# 1. /ucdp/summary
r = requests.get(f"{BASE}/ucdp/summary", timeout=60)
s = r.json()
check("summary HTTP 200", r.status_code == 200, f"status={r.status_code}")
check("summary total 18209", s.get("total_records") == 18209, f"got {s.get('total_records')}")
check("summary dates 1989-01-01..2025-12-28",
      s.get("earliest_event_date") == "1989-01-01" and s.get("latest_event_date") == "2025-12-28",
      f"got {s.get('earliest_event_date')}..{s.get('latest_event_date')}")
check("summary yearly counts sum to total",
      sum(s["yearly_event_counts"].values()) == 18209,
      f"sum={sum(s['yearly_event_counts'].values())}, years={len(s['yearly_event_counts'])}")
check("summary category counts",
      s.get("violence_category_counts") == {
          "State-based conflict": 12599,
          "One-sided violence": 4929,
          "Non-state conflict": 681},
      str(s.get("violence_category_counts")))
check("summary best fatalities 61637", s.get("best_estimate_fatalities_total") == 61637, f"got {s.get('best_estimate_fatalities_total')}")
check("summary civilian fatalities 15154", s.get("civilian_fatalities_total") == 15154, f"got {s.get('civilian_fatalities_total')}")
check("summary records with coordinates 18209", s.get("records_with_coordinates") == 18209, f"got {s.get('records_with_coordinates')}")
check("summary missing start dates 0", s.get("records_missing_start_date") == 0, f"got {s.get('records_missing_start_date')}")
print("top states:", s["top_15_states_or_regions"])

# 2. /ucdp/states
r = requests.get(f"{BASE}/ucdp/states", timeout=60)
states = r.json()["states"]
check("states HTTP 200", r.status_code == 200, f"status={r.status_code}")
check("states count 32", len(states) == 32, f"got {len(states)}: {states}")
check("states includes J&K", "Jammu and Kashmir state" in states, "ok")
check("states missing-adm_1 rows excluded (no 'nan')",
      all(st and st.lower() != "nan" for st in states), "ok")

# 3. /ucdp/years
r = requests.get(f"{BASE}/ucdp/years", timeout=60)
years = r.json()["years"]
check("years HTTP 200", r.status_code == 200, f"status={r.status_code}")
check("years 1989-2025, 37 years, newest first",
      len(years) == 37 and years[0] == 2025 and years[-1] == 1989,
      f"got {len(years)} years: {years[0]}..{years[-1]}")

# 4. /ucdp/categories
r = requests.get(f"{BASE}/ucdp/categories", timeout=60)
cats = r.json()["categories"]
check("categories HTTP 200", r.status_code == 200, f"status={r.status_code}")
check("categories 3 expected labels", cats == sorted([
    "State-based conflict", "One-sided violence", "Non-state conflict"]),
    f"got {cats}")

# 5. /ucdp/events - default page
r = requests.get(f"{BASE}/ucdp/events", timeout=120)
d = r.json()
check("events HTTP 200", r.status_code == 200, f"status={r.status_code}")
check("events default page: total 18209, 50 rows",
      d["total"] == 18209 and len(d["events"]) == 50,
      f"total={d['total']}, rows={len(d['events'])}")
ev = d["events"][0]
required_fields = ["id", "year", "date_start", "latitude", "longitude",
                   "violence_type_label", "adm_1", "best", "deaths_civilians"]
check("events row has required fields",
      all(k in ev for k in required_fields),
      f"fields present: {[k for k in required_fields if k in ev]}")

# events sorted newest first?
dates = [e["date_start"][:10] for e in d["events"]]
check("events default sort newest first", dates == sorted(dates, reverse=True), f"{dates[0]}..{dates[-1]}")

# pagination
r2 = requests.get(f"{BASE}/ucdp/events?limit=500&offset=18000", timeout=120)
d2 = r2.json()
check("events last page (offset 18000, limit 500) returns 209 rows",
      d2["total"] == 18209 and len(d2["events"]) == 209,
      f"rows={len(d2['events'])}")

# filter: state
r3 = requests.get(f"{BASE}/ucdp/events", params={"state": "Jammu and Kashmir", "limit": 500}, timeout=120)
d3 = r3.json()
check("events state filter (J&K) totals 9741",
      d3["total"] == 9741, f"got {d3['total']}")
r3b = requests.get(f"{BASE}/ucdp/events", params={"state": "kashmir"}, timeout=120)
check("events state filter is substring/case-insensitive",
      r3b.json()["total"] == 9741, f"kashmir -> {r3b.json()['total']}")

# filter: category
r4 = requests.get(f"{BASE}/ucdp/events", params={"category": "One-sided violence", "limit": 500}, timeout=120)
d4 = r4.json()
check("events category filter (One-sided violence) totals 4929",
      d4["total"] == 4929, f"got {d4['total']}")
r4b = requests.get(f"{BASE}/ucdp/events", params={"category": "one-sided VIOLENCE"}, timeout=120)
check("events category filter case-insensitive",
      r4b.json()["total"] == 4929, f"got {r4b.json()['total']}")

# filter: year
r5 = requests.get(f"{BASE}/ucdp/events", params={"year": 2000, "limit": 500}, timeout=120)
d5 = r5.json()
check("events year filter (2000) totals 1535",
      d5["total"] == 1535, f"got {d5['total']}")

# combined filters
r6 = requests.get(f"{BASE}/ucdp/events",
                  params={"state": "Assam", "category": "State-based conflict", "year": 2000, "limit": 500},
                  timeout=120)
check("events combined filter (Assam + State-based conflict + 2000) totals 55",
      r6.json()["total"] == 55, f"got {r6.json()['total']}")

# search
r7 = requests.get(f"{BASE}/ucdp/events", params={"search": "naxal", "limit": 500}, timeout=120)
check("events search 'naxal' totals 9",
      r7.json()["total"] == 9, f"got {r7.json()['total']}")
r7b = requests.get(f"{BASE}/ucdp/events", params={"search": "MUMBAI", "limit": 500}, timeout=120)
check("events search 'MUMBAI' case-insensitive totals 27",
      r7b.json()["total"] == 27, f"got {r7b.json()['total']}")

# invalid year / limit validation
r8 = requests.get(f"{BASE}/ucdp/events", params={"year": 1800}, timeout=60)
check("events year 1800 (out of range) returns HTTP 200 with total 0",
      r8.status_code == 200 and r8.json()["total"] == 0,
      f"status={r8.status_code}, total={r8.json().get('total')}")
r9 = requests.get(f"{BASE}/ucdp/events", params={"limit": 0}, timeout=60)
check("events limit=0 rejected (422)", r9.status_code == 422, f"status={r9.status_code}")
r10 = requests.get(f"{BASE}/ucdp/events", params={"limit": 501}, timeout=60)
check("events limit=501 rejected (422)", r10.status_code == 422, f"status={r10.status_code}")

# state filter with no match
r11 = requests.get(f"{BASE}/ucdp/events", params={"state": "Nonexistent"}, timeout=60)
check("events no-match state returns 0 cleanly",
      r11.status_code == 200 and r11.json()["total"] == 0, f"status={r11.status_code}, total={r11.json().get('total')}")

passed = sum(1 for _, ok, _ in results if ok)
print(f"\n=== {passed}/{len(results)} checks passed ===")
for name, ok, detail in results:
    if not ok:
        print("FAILED:", name, detail)
