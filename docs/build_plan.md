# Build plan

This is exactly how I will build the ledger, in order. Each phase ends with something that runs, is tested, and is published with the code.

## Phase 0: setup (done)

- Repository, Python environment, tests, and continuous testing on GitHub.
- A checked list of data sources (`config/sources.toml`, `docs/sources.md`).
- The downloader, which retries, identifies itself properly, and writes a receipt with a SHA-256 fingerprint for every file.
- A snapshot command that saves the current QCEW files for all 58 counties.
- Nothing has been measured. No comparison exists yet.

## Phase 1: population (about two weeks)

1. Download the Census vintage files, the final 2010-2020 series, and the 2020 Census count file. Keep the 58 California counties.
2. For each county and year, take the first-published estimate (from that year's own vintage) and the later number (the final series, or for 2020 onward the newest release).
3. Compute the error: (first published - later) / later. Store it with the vintage, year and county.
4. Compare the Department of Finance 2016-baseline projection of 2020 with the 2020 Census count. Report the error with and without the pandemic effect.
5. Tests: recompute a sample of numbers from the raw files; check totals for the state; check no county is missing in any vintage.
6. Output: one tidy table, one chart, one methods page.

## Phase 2: archive and unemployment (about two weeks, then ongoing)

1. Turn on the scheduled snapshot so each new BLS release is saved with a receipt.
2. Pull every saved version of county unemployment from ALFRED (2017 onward) and compute first published against revised.
3. Output: the same kind of table and chart as phase 1.

## Phase 3: jobs (about two weeks, then ongoing)

1. Save each QCEW quarter from the open API as it is released.
2. Compute net change in jobs (this quarter minus the same quarter a year earlier) for each saved version, then first release against revised.
3. Compare my revision sizes with BLS's revisions tables.
4. Reuse the existing annual QCEW pipeline for the yearly comparison.

## Phase 4: trust ranges (about two weeks)

1. Group the 58 counties by population size.
2. For each group and measure, report the typical miss and the worst case.
3. Test the ranges on years left out when building them.
4. Publish the rule of thumb for each group, with the data behind it.

## Phase 5: the public site (about three weeks)

1. A static site, one page per county, with the three measures and the trust ranges.
2. Downloadable data and a methods page that explains every calculation.
3. An outside economist reviews the methods before the site is announced.

## Phase 6: beyond California

Every source is national, so the same code can cover other states. California stays the first and only case until the first five phases are finished and reviewed.

## How I keep it honest

- Every number can be recomputed from a raw file, and the raw file's fingerprint is in the receipts.
- Missing or withheld values are never treated as zero.
- Each write-up says what the ledger has not proven.
- If a result is dull or surprising, it gets published as it is.

## Open questions

- Where to find the Census Vintage 2010 county file.
- Whether earlier versions of the state's 2016-baseline projections can be recovered.
- How far back first-published QCEW and unemployment numbers can be rebuilt from other archives.
- Which hosting to use for the public site (GitHub Pages is the plan).
