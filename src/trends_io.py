"""Load the Google Trends CSV downloads into one long table.

Every raw file (data/raw/trends/monthly/M01.csv ... weekly/W23.csv) compares the
anchor (trench coat) with 4 other terms. This module reads all of them and
returns ONE long table with one row per term per date:

    term | date | interest | anchor_interest | batch | resolution

EXERCISE: the lines marked TODO are for me to write.
Test every function in notebooks/exercise_trends_io.ipynb after each TODO.
"""
from pathlib import Path

import pandas as pd

ANCHOR = "trench coat"
LONG_COLUMNS = ["term", "date", "interest", "anchor_interest", "batch", "resolution"]


def load_trends_file(path):
    df = pd.read_csv(path, skiprows=2)

    date_col = df.columns[0]
    df[date_col] = pd.to_datetime(df[date_col])
    df = df.set_index(date_col)

    df = df.replace("<1", 0.5).apply(pd.to_numeric)
    df.columns = df.columns.str.replace(": (Worldwide)", "", regex=False)
    df = df.iloc[:-1]
    df.index.name = "date"   # new: same name for monthly and weekly
    return df


def to_long(wide, batch, resolution):
    """Turn one WIDE table into the LONG format (LONG_COLUMNS).

    The anchor is not a row of its own: its value goes into anchor_interest,
    next to every term on the same date.
    """
    # TODO 2a: melt every column EXCEPT the anchor into rows: date, term, interest.
    #   Hint: wide.drop(columns=ANCHOR).reset_index().melt(id_vars="date", var_name=..., value_name=...)
    long = (wide.drop(columns=ANCHOR).
            reset_index()
            .melt(id_vars="date", var_name="term", value_name="interest"))

    # TODO 2b: add anchor_interest: the anchor's value on the same date.
    #   Hint: long["date"].map(wide[ANCHOR])   (map looks up each date in the anchor column)
    long["anchor_interest"] = long["date"].map(wide[ANCHOR])

    # TODO 2c: add the columns batch and resolution (the same value in every row).
    long["batch"] = batch
    long["resolution"] = resolution

    # TODO 2d: return the columns in the order of LONG_COLUMNS.
    return long[LONG_COLUMNS]


def load_folder(folder, resolution):
    """Load every CSV in one folder (monthly/ or weekly/) into one long table."""
    # TODO 3: loop over the CSV files in the folder, sorted by name.
    #   For each file: load_trends_file -> to_long (batch = the file name without .csv)
    #   Collect the long tables in a list, then glue them with pd.concat(..., ignore_index=True).
    #   Hints: sorted(Path(folder).glob("*.csv"))  and  path.stem  ("M01")
    long_tables = []
    for path in sorted(Path(folder).glob("*.csv")):
        wide = load_trends_file(path)
        batch = path.stem
        long = to_long(wide, batch, resolution)
        long_tables.append(long)
    return pd.concat(long_tables, ignore_index=True)


def load_all(raw_dir="../data/raw/trends"):
    """Load monthly + weekly into one long table."""
    # TODO 4: load_folder for monthly and for weekly, then pd.concat the two.
    monthly = load_folder(Path(raw_dir) / "monthly", "monthly")
    weekly = load_folder(Path(raw_dir) / "weekly", "weekly")
    return pd.concat([monthly, weekly], ignore_index=True)


def check_long(long, terms):
    """Stop with an error if something is missing or wrong. `terms` is terms.csv as a table."""
    monthly = long[long["resolution"] == "monthly"]
    weekly = long[long["resolution"] == "weekly"]

    # TODO 5: one assert per rule.
    # a) the columns are exactly LONG_COLUMNS
    assert list(long.columns) == LONG_COLUMNS, \
        f"Columns are {list(long.columns)} instead of {LONG_COLUMNS}"
    # b) no empty values anywhere. Hint: long.isna().sum().sum()
    assert long.isna().sum().sum() == 0, \
        "There are empty values in the long table"
    # c) every term in terms.csv (except the anchor) is in the monthly data
    assert set(terms["term"]) - {ANCHOR} <= set(monthly["term"]), \
        "Some terms from terms.csv are missing in the monthly data"
    # d) every new term (first_seen_year >= 2020) is in the weekly data
    new_terms = set(terms.loc[terms["first_seen_year"] >= 2020, "term"])
    assert new_terms <= set(weekly["term"]), \
        "Some new terms (first_seen_year >= 2020) are missing in the weekly data"
    # e) the anchor is never a term row
    assert not (long["term"] == ANCHOR).any(), \
        "The anchor appears as a term row in the long table"
    # f) every batch has the same number of dates within its resolution
    #    (a short file would mean a wrong download). Hint: groupby("batch")["date"].nunique()
    assert monthly.groupby("batch")["date"].nunique().nunique() == 1, \
        "Not all monthly batches have the same number of dates"
    assert weekly.groupby("batch")["date"].nunique().nunique() == 1, \
        "Not all weekly batches have the same number of dates"
    print("All checks passed")
