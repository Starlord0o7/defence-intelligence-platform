from pathlib import Path
import json
import pandas as pd


# --------------------------------------------------
# PATHS
# --------------------------------------------------

BACKEND_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    BACKEND_DIR
    / "datasets"
    / "raw"
    / "ucdp_ged"
    / "GEDEvent_v26_1.csv"
)

OUTPUT_DIR = BACKEND_DIR / "datasets" / "processed"

OUTPUT_CSV = OUTPUT_DIR / "ucdp_india_events.csv"
OUTPUT_JSON = OUTPUT_DIR / "ucdp_india_summary.json"


# --------------------------------------------------
# DATASET INFORMATION
# --------------------------------------------------

DATASET_NAME = "UCDP Georeferenced Event Dataset"
DATASET_VERSION = "v26.1"
DATASET_SCOPE = "India"

VIOLENCE_TYPE_LABELS = {
    1: "State-based conflict",
    2: "Non-state conflict",
    3: "One-sided violence",
}


# --------------------------------------------------
# MAIN PROCESSING FUNCTION
# --------------------------------------------------

def process_ucdp_india():

    print("\n======================================")
    print(" UCDP INDIA DATA PROCESSING")
    print("======================================")

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"UCDP input file not found: {INPUT_FILE}"
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("\n[1/6] Loading original UCDP dataset...")

    df = pd.read_csv(
        INPUT_FILE,
        low_memory=False
    )

    print("Original records:", len(df))

    required_columns = [
        "id",
        "year",
        "country",
        "type_of_violence",
        "date_start",
        "date_end",
        "latitude",
        "longitude",
        "best",
        "high",
        "low",
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Required columns missing: {missing_columns}"
        )

    print("\n[2/6] Selecting India records...")

    india = df[
        df["country"]
        .astype("string")
        .str.strip()
        .str.casefold()
        .eq("india")
    ].copy()

    print("India records found:", len(india))

    if india.empty:
        raise ValueError("No India records found in the dataset.")

    print("\n[3/6] Cleaning dates and numeric fields...")

    india["date_start"] = pd.to_datetime(
        india["date_start"],
        errors="coerce"
    )

    india["date_end"] = pd.to_datetime(
        india["date_end"],
        errors="coerce"
    )

    numeric_columns = [
        "id",
        "year",
        "type_of_violence",
        "latitude",
        "longitude",
        "deaths_a",
        "deaths_b",
        "deaths_civilians",
        "deaths_unknown",
        "best",
        "high",
        "low",
        "number_of_sources",
    ]

    for column in numeric_columns:
        if column in india.columns:
            india[column] = pd.to_numeric(
                india[column],
                errors="coerce"
            )

    # Keep records with missing coordinates or death estimates.
    # Missing values are not replaced with zero.

    print("\n[4/6] Adding readable category labels...")

    india["violence_type_label"] = (
        india["type_of_violence"]
        .map(VIOLENCE_TYPE_LABELS)
        .fillna("Unknown")
    )

    # Select fields useful for the platform.
    output_columns = [
        "id",
        "relid",
        "year",
        "date_start",
        "date_end",
        "country",
        "region",
        "adm_1",
        "adm_2",
        "where_coordinates",
        "where_description",
        "latitude",
        "longitude",
        "type_of_violence",
        "violence_type_label",
        "conflict_name",
        "dyad_name",
        "side_a",
        "side_b",
        "number_of_sources",
        "source_article",
        "source_office",
        "source_date",
        "source_headline",
        "source_original",
        "event_clarity",
        "deaths_a",
        "deaths_b",
        "deaths_civilians",
        "deaths_unknown",
        "best",
        "high",
        "low",
    ]

    output_columns = [
        column
        for column in output_columns
        if column in india.columns
    ]

    processed = india[output_columns].copy()

    processed = processed.sort_values(
        by=["date_start", "id"],
        ascending=[False, False],
        na_position="last"
    )

    print("\n[5/6] Saving processed India dataset...")

    processed.to_csv(
        OUTPUT_CSV,
        index=False,
        encoding="utf-8"
    )

    print("Saved CSV:", OUTPUT_CSV)
    print("Processed records:", len(processed))

    print("\n[6/6] Generating summary statistics...")

    valid_dates = processed["date_start"].dropna()

    year_counts = (
        processed["year"]
        .dropna()
        .astype(int)
        .value_counts()
        .sort_index()
    )

    category_counts = (
        processed["violence_type_label"]
        .value_counts()
        .to_dict()
    )

    state_counts = (
        processed["adm_1"]
        .fillna("Unknown")
        .value_counts()
        .head(15)
        .to_dict()
    )

    total_best_fatalities = (
        pd.to_numeric(processed["best"], errors="coerce")
        .sum(min_count=1)
    )

    total_civilian_fatalities = (
        pd.to_numeric(
            processed["deaths_civilians"],
            errors="coerce"
        )
        .sum(min_count=1)
    )

    summary = {
        "dataset": DATASET_NAME,
        "version": DATASET_VERSION,
        "geographic_scope": DATASET_SCOPE,
        "data_type": "Historical recorded conflict events",
        "source_file": INPUT_FILE.name,
        "total_records": int(len(processed)),
        "earliest_event_date": (
            str(valid_dates.min().date())
            if not valid_dates.empty else None
        ),
        "latest_event_date": (
            str(valid_dates.max().date())
            if not valid_dates.empty else None
        ),
        "yearly_event_counts": {
            str(int(year)): int(count)
            for year, count in year_counts.items()
        },
        "violence_category_counts": {
            str(category): int(count)
            for category, count in category_counts.items()
        },
        "top_15_states_or_regions": {
            str(state): int(count)
            for state, count in state_counts.items()
        },
        "best_estimate_fatalities_total": (
            int(total_best_fatalities)
            if pd.notna(total_best_fatalities) else None
        ),
        "civilian_fatalities_total": (
            int(total_civilian_fatalities)
            if pd.notna(total_civilian_fatalities) else None
        ),
        "records_with_coordinates": int(
            processed[["latitude", "longitude"]]
            .notna()
            .all(axis=1)
            .sum()
        ),
        "records_missing_start_date": int(
            processed["date_start"].isna().sum()
        ),
        "attribution": (
            "Uppsala Conflict Data Program (UCDP), "
            "Georeferenced Event Dataset, version 26.1. "
            "Retain the dataset's required CC BY 4.0 attribution."
        ),
        "limitations": [
            "Historical event records, not live intelligence.",
            "Fatality figures are dataset estimates.",
            "Missing values are not assumed to be zero.",
            "The dataset does not represent military deployments."
        ]
    }

    with open(OUTPUT_JSON, "w", encoding="utf-8") as file:
        json.dump(
            summary,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("Saved summary:", OUTPUT_JSON)

    print("\n======================================")
    print(" PROCESSING COMPLETED")
    print("======================================")
    print("India records:", len(processed))
    print("Date range:", summary["earliest_event_date"],
          "to", summary["latest_event_date"])
    print("CSV:", OUTPUT_CSV)
    print("JSON:", OUTPUT_JSON)


if __name__ == "__main__":
    process_ucdp_india()
