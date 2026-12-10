"""Load the Google Trends CSV downloads into one long table.

Every raw file (data/raw/trends/monthly/M01.csv ... weekly/W23.csv) compares the
anchor (trench coat) with 4 other terms. This module reads all of them and
returns ONE long table with one row per term per date:

    term | date | interest | anchor_interest | batch | resolution

Usage (from a notebook in notebooks/):

    from src import trends_io as tio
    long = tio.load_all()
    tio.check_long(long, pd.read_csv("../terms.csv"))

Tested in notebooks/exercise_trends_io.ipynb.
"""
from pathlib import Path

import pandas as pd

ANCHOR = "trench coat"
LONG_COLUMNS = ["term", "date", "interest", "anchor_interest", "batch", "resolution"]


def load_trends_file(path):
    """Read one Google Trends CSV into a WIDE table: one row per date, one column per term.

    Drops the 2 header lines, turns "<1" into 0.5, removes ": (Worldwide)" from the
    column names and drops the last (unfinished) month or week.
    """
    df = pd.read_csv(path, skiprows=2)

    date_col = df.columns[0]
    df[date_col] = pd.to_datetime(df[date_col])
    df = df.set_index(date_col)

    df = df.replace("<1", 0.5).apply(pd.to_numeric)
    df.columns = df.columns.str.replace(": (Worldwide)", "", regex=False)
    df = df.iloc[:-1]
    df.index.name = "date"   # same name for monthly and weekly
    return df


def to_long(wide, batch, resolution):
    """Turn one WIDE table into the LONG format (LONG_COLUMNS).

    The anchor is not a row of its own: its value goes into anchor_interest,
    next to every term on the same date.
    """
    long = (wide.drop(columns=ANCHOR)
                .reset_index()
                .melt(id_vars="date", var_name="term", value_name="interest"))

    long["anchor_interest"] = long["date"].map(wide[ANCHOR])

    long["batch"] = batch
    long["resolution"] = resolution

    return long[LONG_COLUMNS]


def load_folder(folder, resolution):
    """Load every CSV in one folder (monthly/ or weekly/) into one long table."""
    long_tables = []
    for path in sorted(Path(folder).glob("*.csv")):
        wide = load_trends_file(path)
        batch = path.stem
        long = to_long(wide, batch, resolution)
        long_tables.append(long)
    return pd.concat(long_tables, ignore_index=True)


def load_all(raw_dir="../data/raw/trends"):
    """Load monthly + weekly into one long table."""
    monthly = load_folder(Path(raw_dir) / "monthly", "monthly")
    weekly = load_folder(Path(raw_dir) / "weekly", "weekly")
    return pd.concat([monthly, weekly], ignore_index=True)


def check_long(long, terms):
    """Stop with an error if something is missing or wrong. `terms` is terms.csv as a table."""
    monthly = long[long["resolution"] == "monthly"]
    weekly = long[long["resolution"] == "weekly"]

    # a) the columns are exactly LONG_COLUMNS
    assert list(long.columns) == LONG_COLUMNS, \
        f"Columns are {list(long.columns)} instead of {LONG_COLUMNS}"
    # b) no empty values anywhere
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
    #    (a short file would mean a wrong download).
    assert monthly.groupby("batch")["date"].nunique().nunique() == 1, \
        "Not all monthly batches have the same number of dates"
    assert weekly.groupby("batch")["date"].nunique().nunique() == 1, \
        "Not all weekly batches have the same number of dates"
    print("All checks passed")
