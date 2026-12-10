# Section 2 report · Google Trends data collection

**Status:** done (9 December 2026). **Output:** `data/processed/trends_raw_long.parquet`, one long table with every downloaded value.

## Goal
Get Google Trends search interest for all 216 fashion terms in `terms.csv`, on a scale that can be compared across terms:
- **monthly**, January 2004 to today, for every term (to see full lifecycles)
- **weekly**, the last 5 years, for the 89 new terms (first seen 2020 or later), because fast trends can rise and fall inside a few weeks

## Method

### Settings (the same for every download)
| Setting | Value |
|---|---|
| Region | Worldwide |
| Category | All categories |
| Search type | Web Search |
| Monthly range | 2004 to present |
| Weekly range | 2021-12-01 to 2026-11-30 (fixed) |
| Terms per download | anchor + 4 terms (Google's limit is 5) |

### Anchor: trench coat
Google scales every chart so its own highest point is 100, so numbers from two different downloads can't be compared directly. **Trench coat** is in every download as a fixed reference. Of three tested staples (trench coat, denim jacket, ankle boots) it was the steadiest, it is medium-sized, and it has one clear meaning. In Section 3 every term is rescaled by the anchor's value in the same file. See `02_load_trends.ipynb`, "Anchor choice".

### Bare terms, not variants
I tested `term` against `term + variants` (plurals, spellings) for butter yellow and ballet flats. The curves had the same shape, and the extra variants only moved the level a little. So I used the bare term only, which keeps all 5 places in a download for real terms. (`02_load_trends.ipynb`, section 5, images `variants_*.png`)

### Batches
| | Monthly | Weekly |
|---|---|---|
| Terms | 216 | 89 |
| Overlap terms (downloaded twice) | leather jacket, black jeans, wrap dress | cargo pants, baggy jeans, knee high boots |
| Batches (files) | 55 (M01–M55) | 23 (W01–W23) |

Terms are sorted by category, then cut into groups of 4. **Overlap terms** are downloaded in two different batches as a test of the anchor method: after rescaling, both copies should give the same curve. The batch lists are in `data/processed/batches_monthly.csv` and `batches_weekly.csv`.

### Downloading
78 CSV files were downloaded by hand from the Google Trends website on 8 December 2026. Automatic download was not possible: `pytrends` stopped working (archived April 2025), and the official Trends API is a closed alpha (I applied on 9 December 2026). A helper notebook (`03_download_trends.ipynb`) opened the right link for each batch, renamed the file to its batch id and wrote `data/raw/trends/download_log.csv`.

### Loading: `src/trends_io.py`
| Function | What it does |
|---|---|
| `load_trends_file` | reads one CSV, turns `<1` into 0.5, cleans column names, drops the last month/week (not finished on download day) |
| `to_long` | wide table → long table; the anchor value goes into its own column `anchor_interest` |
| `load_folder` | all files in `monthly/` or `weekly/` into one table |
| `load_all` | monthly + weekly into one table |
| `check_long` | 6 checks with `assert`: right columns, no empty values, every term present, anchor never a term, every file has the same number of dates |

The result has one row per term per date:

| term | date | interest | anchor_interest | batch | resolution |
|---|---|---|---|---|---|

## Result
| | Monthly | Weekly | Total |
|---|---|---|---|
| Rows | 60,225 | 24,012 | **84,237** |
| Terms | 216 | 89 | |
| Dates | 275 (Jan 2004 – Nov 2026) | 261 (Nov 2021 – Nov 2026) | |
| Files | 55 | 23 | 78 |

All 6 checks pass. About 21% of all values are `<1` (stored as 0.5).

## Findings

**1. The data looks real.** Ten random curves per resolution show real fashion shapes: skinny jeans rise around 2009 and fade after about 2020, ankle boots peak every winter, white sneakers grow slowly. (`exercise_trends_io.ipynb`, images `sanity_monthly.png`, `sanity_weekly.png`)

**2. The anchor behaves as expected.** Trench coat has the same shape in every file. Its height changes from file to file (about 23 in one, 100 in most) because each file is scaled to its own biggest line. This is exactly what Section 3 corrects.

**3. Small terms are a problem.** Next to trench coat, many terms never go above 10, so their curves are mostly `<1` and 1–2, with little shape left.

| Category | Small terms (max < 10) | All terms |
|---|---|---|
| aesthetics | 32 | 39 |
| colours | 14 | 32 |
| bottoms | 13 | 40 |
| prints | 12 | 34 |
| shoes | 12 | 36 |
| staples | 9 | 35 |
| **total (monthly)** | **92** | **216** |

In weekly it is 40 of 89 terms. Aesthetics are hit hardest: they are niche internet words, much smaller than a clothing item like trench coat. 7 monthly and 6 weekly terms never reach 1 at all. (`exercise_load_one_file.ipynb`, section 7)

## Open issues for Section 3
1. **Small terms:** download them again without the anchor (or with a smaller anchor), or drop them with a written reason.
2. **Rescaling:** put every file on one scale with `anchor_interest`.
3. **Overlap test:** the two copies of each overlap term should differ by less than 10% after rescaling.
4. **Google data breaks:** Google changed its data collection in 2016 and 2022, and all terms jump in 2025–26. Treat jumps at those dates with care.
5. **API:** if alpha access comes, replace the manual downloads for the small terms.

## Files
| File | Content |
|---|---|
| `notebooks/02_load_trends.ipynb` | anchor choice, batch planning, overlap terms, variants test |
| `notebooks/03_download_trends.ipynb` | download helper |
| `notebooks/exercise_load_one_file.ipynb` | reading one file, small-terms analysis |
| `notebooks/exercise_trends_io.ipynb` | testing the loader, sanity-check plots |
| `src/trends_io.py` | the loader |
| `data/raw/trends/` | 78 raw CSV files + `download_log.csv` |
| `data/processed/trends_raw_long.parquet` | the long table |
