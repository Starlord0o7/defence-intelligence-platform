from pathlib import Path
from functools import lru_cache
import json

import pandas as pd


BACKEND_DIR = Path(__file__).resolve().parent

DATA_FILE = (
    BACKEND_DIR
    / "datasets"
    / "processed"
    / "ucdp_india_events.csv"
)

SUMMARY_FILE = (
    BACKEND_DIR
    / "datasets"
    / "processed"
    / "ucdp_india_summary.json"
)


@lru_cache(maxsize=1)
def load_events():
    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Processed UCDP dataset not found: {DATA_FILE}"
        )

    return pd.read_csv(DATA_FILE, low_memory=False)


def get_summary():
    if not SUMMARY_FILE.exists():
        raise FileNotFoundError(
            f"UCDP summary not found: {SUMMARY_FILE}"
        )

    with open(SUMMARY_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def get_states():
    df = load_events()

    states = (
        df["adm_1"]
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )

    return sorted(states)


def get_years():
    df = load_events()

    years = (
        pd.to_numeric(df["year"], errors="coerce")
        .dropna()
        .astype(int)
        .unique()
        .tolist()
    )

    return sorted(years, reverse=True)


def get_categories():
    df = load_events()

    return sorted(
        df["violence_type_label"]
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )


def get_events(
    limit=50,
    offset=0,
    state=None,
    category=None,
    year=None,
    search=None,
):
    df = load_events()
    filtered = df.copy()

    if state:
        filtered = filtered[
            filtered["adm_1"]
            .astype("string")
            .str.contains(state, case=False, na=False)
        ]

    if category:
        filtered = filtered[
            filtered["violence_type_label"]
            .astype("string")
            .str.casefold()
            == category.casefold()
        ]

    if year is not None:
        filtered = filtered[
            pd.to_numeric(
                filtered["year"], errors="coerce"
            ) == year
        ]

    if search:
        searchable_columns = [
            "conflict_name",
            "dyad_name",
            "side_a",
            "side_b",
            "where_description",
            "adm_1",
            "adm_2",
        ]

        searchable_columns = [
            column
            for column in searchable_columns
            if column in filtered.columns
        ]

        matches = pd.Series(
            False,
            index=filtered.index
        )

        for column in searchable_columns:
            matches |= (
                filtered[column]
                .astype("string")
                .str.contains(
                    search,
                    case=False,
                    na=False,
                    regex=False
                )
            )

        filtered = filtered[matches]

    total = len(filtered)

    page = filtered.iloc[offset:offset + limit]

    # Convert missing values to JSON null and NumPy values
    # to standard JSON-compatible values.
    events = json.loads(
        page.to_json(
            orient="records",
            date_format="iso"
        )
    )

    return {
        "total": int(total),
        "limit": int(limit),
        "offset": int(offset),
        "events": events,
    }
