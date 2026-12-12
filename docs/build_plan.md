# Build plan

This is how I will build the ledger, in order. It runs 13 weeks at about 20 hours a week, 260 hours in all. Each phase ends with something that runs, is tested, and is published with the code.

| Weeks | Work | My hours |
|---|---|---|
| 1-2 | Population comparison, 58 counties | 40 |
| 3-4 | Unemployment, and the saved archive starts | 40 |
| 5-6 | Jobs | 40 |
| 7-8 | Trust ranges by county size | 40 |
| 9-11 | County pages and methods page | 60 |
| 10-12 | Outside economist reviews the methods | not my hours |
| 12-13 | Test with city and nonprofit staff, publish findings | 40 |

The saved archive starts in week 3 and keeps running after week 13.

## Phase 0: setup (done)

- Repository, Python environment, tests, and continuous testing on GitHub.
- A checked list of data sources (`config/sources.toml`, `docs/sources.md`).
- The downloader, which retries, identifies itself properly, and writes a receipt with a SHA-256 fingerprint for every file.
- A snapshot command that saves the current QCEW files for all 58 counties.
- A first population comparison (Vintages 2011 to 2019 against the final numbers, 522 comparisons) is done as a head start on phase 1. Unemployment and jobs have not been started.

## Phase 1: population (weeks 1-2, 40 hours)

1. Download the Census vintage files, the final 2010-2020 series, and the 2020 Census count file. Keep the 58 California counties.
2. For each county and year, take the first-published estimate (from that year's own vintage) and the later number (the final series, or for 2020 onward the newest release).
3. Compute the error: (first published - later) / later. Store it with the vintage, year and county.
4. Compare the Department of Finance 2016-baseline projection of 2020 with the 2020 Census count. Report the error with and without the pandemic effect.
5. Tests: recompute a sample of numbers from the raw files; check totals for the state; check no county is missing in any vintage.
6. Output: one tidy table, one chart, one methods note.

## Phase 2: unemployment and the saved archive (weeks 3-4, 40 hours)

1. Turn on the scheduled snapshot so each new BLS release is saved with a receipt. This keeps running after week 13.
2. Pull every saved version of county unemployment from ALFRED (2017 onward) and compute first published against revised.
3. Output: the same kind of table and chart as phase 1.

## Phase 3: jobs (weeks 5-6, 40 hours)

1. Save each QCEW quarter from the open API as it is released.
2. Compute net change in jobs (this quarter minus the same quarter a year earlier) for each saved version, then first release against revised.
3. Compare my revision sizes with BLS's revisions tables.
4. Reuse the existing annual QCEW pipeline for the yearly comparison.

## Phase 4: trust ranges (weeks 7-8, 40 hours)

1. Group the 58 counties by population size.
2. For each group and measure, report the typical miss and the worst case.
3. Test the ranges on years left out when building them.
4. Write the rule of thumb for each group, with the data behind it.

## Phase 5: county pages and methods page (weeks 9-11, 60 hours)

1. A static site, one page per county, with the three measures and the trust ranges.
2. Downloadable data and a methods page that explains every calculation.
3. Send the methods page to the outside economist by the start of week 10.

## Phase 6: outside review (weeks 10-12)

An economist outside the project reads the methods and the first results and tells me what is wrong or unclear. I fix what they find before anything is announced. Their comments and what I changed are published with the methods.

## Phase 7: testing and publishing (weeks 12-13, 40 hours)

1. Ask staff at cities and nonprofits to use the county pages and tell me what is confusing.
2. Fix what they find.
3. Publish the findings, including what the ledger has not proven.

## After week 13

The saved archive keeps running. Every source is national, so the same code could cover other states, but California stays the only case until the first phases are finished and reviewed. Extending is not part of this plan.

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
- Who the outside economist will be. Not chosen yet.
