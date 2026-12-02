"""Independent UCDP India dataset verification (validation-only script)."""
import pandas as pd

CSV = "datasets/processed/ucdp_india_events.csv"

df = pd.read_csv(CSV, low_memory=False)
print("columns:", list(df.columns))
print("total events:", len(df))

# Dates
ds = pd.to_datetime(df["date_start"], errors="coerce")
de = pd.to_datetime(df["date_end"], errors="coerce")
print("missing date_start:", int(ds.isna().sum()))
print("missing date_end:", int(de.isna().sum()))
print("date_start range:", ds.min(), "->", ds.max())
print("date_end range:", de.min(), "->", de.max())
print("rows where date_end < date_start:", int((de < ds).sum()))

# Year vs date_start consistency
y = pd.to_numeric(df["year"], errors="coerce")
print("missing year:", int(y.isna().sum()))
mismatch = (ds.dt.year != y) & ds.notna() & y.notna()
print("year != date_start.year:", int(mismatch.sum()))
print("year range:", int(y.min()), "-", int(y.max()))

# Categories
print("\ncategory counts:")
print(df["violence_type_label"].value_counts(dropna=False))
print("type_of_violence counts:")
print(df["type_of_violence"].value_counts(dropna=False))

# Coordinates
lat = pd.to_numeric(df["latitude"], errors="coerce")
lon = pd.to_numeric(df["longitude"], errors="coerce")
print("\nmissing lat:", int(lat.isna().sum()))
print("missing lon:", int(lon.isna().sum()))
in_india = (lat.between(6, 36) & lon.between(68, 98))
print("coords inside India bbox (6-36N, 68-98E):", int(in_india.sum()))
print("coords outside bbox:", int((lat.notna() & lon.notna() & ~in_india).sum()))
out = df[lat.notna() & lon.notna() & ~in_india]
if len(out):
    print(out[["id", "adm_1", "latitude", "longitude", "where_description"]].head(20).to_string())

# Fatalities
for col in ["best", "high", "low", "deaths_civilians", "deaths_a", "deaths_b", "deaths_unknown"]:
    v = pd.to_numeric(df[col], errors="coerce")
    print(f"\n{col}: sum={v.sum()}, min={v.min()}, max={v.max()}, missing={int(v.isna().sum())}")

# States
print("\nstate (adm_1) counts top 20:")
print(df["adm_1"].value_counts(dropna=False).head(20))
print("distinct states:", df["adm_1"].dropna().nunique())
print("missing adm_1:", int(df["adm_1"].isna().sum()))

# Deaths by category
print("\nbest fatalities by category:")
print(df.groupby("violence_type_label")["best"].sum())
print("\ncivilian fatalities by category:")
print(df.groupby("violence_type_label")["deaths_civilians"].sum())

# Fatalities by year
print("\nbest fatalities by year (first/last 5):")
byyear = df.groupby("year")["best"].sum()
print(byyear.head())
print(byyear.tail())

# Duplicate ids
print("\nduplicate ids:", int(df["id"].duplicated().sum()))
