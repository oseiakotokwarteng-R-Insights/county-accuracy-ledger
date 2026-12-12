"""Downloads the files the first population comparison needs, and writes a receipt for each.

Run with:  python -m ledger.population_download
Files go to data/raw/population/ (not committed). Receipts go to data/receipts/population.jsonl (committed).
"""

from __future__ import annotations

from pathlib import Path

from .fetch import fetch_to_file
from .registry import ROOT, load_sources

RAW_DIR = ROOT / "data" / "raw" / "population"
RECEIPTS = ROOT / "data" / "receipts" / "population.jsonl"

# Census vintages 2011-2020, the final 2010-2020 table, and the state's saved 2016-baseline file.
WANTED = [f"census_pep_{year}" for year in range(2011, 2021)] + [
    "census_intercensal_2010_2020_ca",
    "dof_p1_2016_baseline",
]


def file_name(source: dict) -> str:
    """The name the file is saved under: the last part of its address, minus the Wayback prefix."""
    return source["url"].rstrip("/").rsplit("/", 1)[-1]


def download(raw_dir: Path = RAW_DIR, receipts: Path = RECEIPTS) -> list[dict]:
    by_id = {s["id"]: s for s in load_sources()}
    done = []
    for source_id in WANTED:
        source = by_id[source_id]
        dest = raw_dir / file_name(source)
        if dest.exists():
            print(f"already have {dest.name}")
            continue
        receipt = fetch_to_file(source, source["url"], dest, receipts)
        print(f"saved {dest.name} ({receipt['bytes']:,} bytes)")
        done.append(receipt)
    return done


if __name__ == "__main__":
    download()
