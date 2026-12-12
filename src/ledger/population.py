"""First population comparison for California's 58 counties.

Two questions, using only the files in data/raw/population/:

1. How far was each county's first-published Census estimate for July 1 of a year (Vintages 2011 to 2019)
   from the final number for that same date (the 2010-2020 intercensal table, tied to the 2020 Census)?
2. How far was the California Department of Finance's 2016-baseline projection (2019 release) of each
   county's population in 2019 and 2020 from what the Census later found?

Error = (first published or projected - later) / later, in percent. Positive means the first number was too high.

Run with:  python -m ledger.population
"""

from __future__ import annotations

import csv
import statistics
from pathlib import Path

from .registry import ROOT, load_counties

RAW_DIR = ROOT / "data" / "raw" / "population"
RESULTS_DIR = ROOT / "data" / "results"

VINTAGE_YEARS = list(range(2011, 2020))  # each vintage's own newest year is its "first published" number
INTERCENSAL_FILE = "co-est2020int-pop-06.xlsx"
DOF_FILE = "P1_County_1yr_interim.xlsx"

# Size groups use each county's April 1, 2010 Census count, so the groups are known before any later year.
SIZE_GROUPS = [
    ("under 50,000", 0, 50_000),
    ("50,000 to 249,999", 50_000, 250_000),
    ("250,000 to 999,999", 250_000, 1_000_000),
    ("1,000,000 or more", 1_000_000, float("inf")),
]


def pct_error(first: float, later: float) -> float:
    return (first - later) / later * 100


def size_group(census_2010: int) -> str:
    for label, low, high in SIZE_GROUPS:
        if low <= census_2010 < high:
            return label
    raise ValueError(census_2010)


def read_vintage(path: Path, year: int) -> dict[str, dict]:
    """California county rows from one Census vintage file. Returns {fips: {census_2010, estimate}}."""
    with open(path, encoding="latin-1", newline="") as f:
        rows = list(csv.DictReader(f))
    key = {name.lower(): name for name in rows[0]}
    out = {}
    for row in rows:
        if row[key["sumlev"]] != "050" or int(row[key["state"]]) != 6:
            continue
        fips = f"06{int(row[key['county']]):03d}"
        out[fips] = {
            "census_2010": int(row[key["census2010pop"]]),
            "estimate": int(row[key[f"popestimate{year}"]]),
        }
    return out


def _clean_name(raw: str) -> str:
    """'.Alameda County, California' or 'Alameda County' -> 'Alameda'."""
    name = raw.strip().lstrip(".").split(",")[0]
    return name.removesuffix(" County").strip()


def read_intercensal(path: Path, name_to_fips: dict[str, str]) -> dict[str, dict]:
    """Final July 1 numbers for 2010-2019 and the April 1, 2020 Census count. {fips: {year: n, 'census_2020': n}}."""
    import openpyxl

    sheet = openpyxl.load_workbook(path, data_only=True).worksheets[0]
    rows = list(sheet.iter_rows(values_only=True))
    years = {col: int(value) for col, value in enumerate(rows[3]) if isinstance(value, int) and 2000 < value < 2100}
    out = {}
    for row in rows[4:]:
        if not row[0] or not str(row[0]).startswith("."):
            continue
        name = _clean_name(row[0])
        fips = name_to_fips[name]
        record = {year: int(row[col]) for col, year in years.items()}
        record["census_2020"] = int(row[max(years) + 1])  # the column right after the last July 1 year
        out[fips] = record
    return out


def read_dof(path: Path, name_to_fips: dict[str, str]) -> dict[str, dict[int, int]]:
    """The state's county numbers by July 1 year. {fips: {year: n}}."""
    import openpyxl

    sheet = openpyxl.load_workbook(path, data_only=True).worksheets[0]
    rows = list(sheet.iter_rows(values_only=True))
    header = rows[3]
    years = {col: int(value) for col, value in enumerate(header) if str(value).isdigit()}
    out = {}
    for row in rows[4:]:
        if not row[0] or not str(row[0]).endswith("County"):
            continue
        fips = name_to_fips[_clean_name(row[0])]
        out[fips] = {year: int(row[col]) for col, year in years.items()}
    return out


def first_vs_later(raw_dir: Path = RAW_DIR) -> list[dict]:
    """One row per county and year: first-published estimate, final number, error."""
    counties = load_counties()
    name_to_fips = {c["name"]: c["fips"] for c in counties}
    final = read_intercensal(raw_dir / INTERCENSAL_FILE, name_to_fips)
    census_2010 = read_vintage(raw_dir / "co-est2019-alldata.csv", 2019)
    rows = []
    for year in VINTAGE_YEARS:
        vintage = read_vintage(raw_dir / f"co-est{year}-alldata.csv", year)
        for county in counties:
            fips = county["fips"]
            first = vintage[fips]["estimate"]
            later = final[fips][year]
            rows.append(
                {
                    "fips": fips,
                    "county": county["name"],
                    "size_group": size_group(census_2010[fips]["census_2010"]),
                    "year": year,
                    "first_published": first,
                    "later_final": later,
                    "error_pct": round(pct_error(first, later), 3),
                }
            )
    return rows


def projection_vs_census(raw_dir: Path = RAW_DIR) -> list[dict]:
    """One row per county and projected year (2019, 2020): the state's 2016-baseline number against the later one."""
    counties = load_counties()
    name_to_fips = {c["name"]: c["fips"] for c in counties}
    final = read_intercensal(raw_dir / INTERCENSAL_FILE, name_to_fips)
    dof = read_dof(raw_dir / DOF_FILE, name_to_fips)
    census_2010 = read_vintage(raw_dir / "co-est2019-alldata.csv", 2019)
    rows = []
    for county in counties:
        fips = county["fips"]
        group = size_group(census_2010[fips]["census_2010"])
        for label, projected, later in (
            ("July 1, 2019 (vs final July 1, 2019)", dof[fips][2019], final[fips][2019]),
            ("2020 (vs April 1, 2020 Census count)", dof[fips][2020], final[fips]["census_2020"]),
        ):
            rows.append(
                {
                    "fips": fips,
                    "county": county["name"],
                    "size_group": group,
                    "comparison": label,
                    "projected": projected,
                    "later": later,
                    "error_pct": round(pct_error(projected, later), 3),
                }
            )
    return rows


def _percentile(values: list[float], share: float) -> float:
    ordered = sorted(values)
    position = share * (len(ordered) - 1)
    low = int(position)
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] + (ordered[high] - ordered[low]) * (position - low)


def summarise(rows: list[dict], group_key: str = "size_group") -> list[dict]:
    """Typical miss and worst case for each size group, by absolute percent error."""
    out = []
    for label, _, _ in SIZE_GROUPS:
        errors = [r["error_pct"] for r in rows if r[group_key] == label]
        if not errors:
            continue
        absolute = [abs(e) for e in errors]
        out.append(
            {
                "size_group": label,
                "counties": len({r["fips"] for r in rows if r[group_key] == label}),
                "numbers_checked": len(errors),
                "typical_miss_pct": round(statistics.median(absolute), 2),
                "nine_in_ten_within_pct": round(_percentile(absolute, 0.9), 2),
                "worst_case_pct": round(max(absolute), 2),
                "average_direction_pct": round(statistics.mean(errors), 2),
            }
        )
    return out


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    estimates = first_vs_later()
    projections = projection_vs_census()
    write_csv(RESULTS_DIR / "population_first_vs_later.csv", estimates)
    write_csv(RESULTS_DIR / "population_state_projection_vs_census.csv", projections)
    write_csv(RESULTS_DIR / "population_estimates_by_size.csv", summarise(estimates))
    only_2020 = [r for r in projections if r["comparison"].startswith("2020")]
    write_csv(RESULTS_DIR / "population_state_projection_2020_by_size.csv", summarise(only_2020))
    print(f"{len(estimates)} county-year estimate comparisons, {len(projections)} projection comparisons")
    for row in summarise(estimates):
        print(row)
    print("State projection of 2020 vs 2020 Census:")
    for row in summarise(only_2020):
        print(row)


if __name__ == "__main__":
    main()
