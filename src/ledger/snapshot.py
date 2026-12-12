"""Saves today's copy of a release that BLS only publishes in its current form.

QCEW files for a quarter get revised later and the old version disappears from BLS.
Saving each one, with a date and a fingerprint, is what lets us compare first release
with revised release. Run it on a schedule.

    python -m ledger.snapshot qcew 2026 2
"""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

from .fetch import fetch_to_file
from .registry import ROOT, load_counties, load_sources


def snapshot_qcew(year: int, quarter: int, out_dir: Path, *, fetcher=fetch_to_file, today: date | None = None) -> list[dict]:
    """Save one QCEW file for each California county. Returns the receipts."""
    source = next(s for s in load_sources() if s["id"] == "bls_qcew_api_area")
    stamp = (today or date.today()).isoformat()
    receipts_file = out_dir / "receipts.jsonl"
    receipts = []
    for county in load_counties():
        url = source["url"].format(year=year, qtr=quarter, fips=county["fips"])
        dest = out_dir / "qcew" / f"{year}q{quarter}" / stamp / f"{county['fips']}.csv"
        receipts.append(fetcher(source, url, dest, receipts_file))
    return receipts


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 3 or args[0] != "qcew":
        print("Usage: python -m ledger.snapshot qcew YEAR QUARTER")
        return 2
    receipts = snapshot_qcew(int(args[1]), int(args[2]), ROOT / "data" / "archive")
    print(f"Saved {len(receipts)} files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
