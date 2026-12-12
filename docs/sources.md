# Data sources

Every source is listed in `config/sources.toml`, and the tests check that file. This page explains what each one is for. On 2026-12-11 I checked that each address below responds. I have downloaded and read only the files for the first population comparison: Census Vintages 2011 to 2020, the final 2010 to 2020 table for California, and the state's saved 2016 projection file. Their fingerprints are in `data/receipts/population.jsonl`.

## Population

| What | Where | Used for |
|---|---|---|
| Census population estimates, one file per release ("vintage"), 2011 to 2025 | `https://www2.census.gov/programs-surveys/popest/datasets/` (folder and file names are in `config/sources.toml`, for example `2010-2019/counties/totals/co-est2019-alldata.csv`) | The first-published estimate for each county and year |
| Census final 2010-2020 estimates for California counties | `https://www2.census.gov/programs-surveys/popest/tables/2010-2020/intercensal/county/co-est2020int-pop-06.xlsx` | The corrected number for each July 1 in the 2010s |
| 2020 Census count, California | `https://www2.census.gov/programs-surveys/decennial/2020/data/01-Redistricting_File--PL_94-171/California/ca2020.pl.zip` | The April 1, 2020 count |
| California Department of Finance 2016-baseline county projections (saved copy) | `https://web.archive.org/web/20190902034213id_/http://www.dof.ca.gov:80/Forecasting/Demographics/projections/documents/P1_County_1yr_interim.xlsx` and the P-3 file in `config/sources.toml` | The forecast of each county's population for 2020 |

Not found yet: the Census Vintage 2010 county file (it is not in the same folder pattern), and earlier versions of the state's 2016-baseline projections (only the 2019 release of that baseline is saved).

## Unemployment

| What | Where | Used for |
|---|---|---|
| BLS county unemployment, monthly | `https://download.bls.gov/pub/time.series/la/la.data.64.County` | Saving the current release on a schedule |
| BLS county unemployment, annual averages | `https://www.bls.gov/lau/laucnty{yy}.xlsx` | Annual comparison after each yearly revision |
| St. Louis Fed ALFRED, every saved version since 2017 | `https://api.stlouisfed.org/fred/series/observations` with series like `LAUCN06001000000003` | First published against revised, back to 2017 |

BLS needs a real contact address in the request (`BLS_CONTACT_EMAIL`). ALFRED needs a free key (`FRED_API_KEY`). Both are read from your own `.env` file and never stored in the repository.

## Jobs

| What | Where | Used for |
|---|---|---|
| BLS QCEW open data, one county and quarter per file | `https://data.bls.gov/cew/data/api/{year}/{qtr}/area/{fips}.csv` | Saving each quarter's release, so the first version can be compared with the revised one |
| BLS QCEW revisions tables | `https://www.bls.gov/cew/revisions/` | Checking my revision numbers against BLS's own |
| Annual QCEW files | The existing public pipeline: `https://github.com/oseiakotokwarteng-R-Insights/managed-analytics-labor-market-pipeline` | Annual jobs data, already collected, checked and loaded (California is built in) |

## What I checked on 2026-12-11

- All Census vintage files from 2011 to 2025, the 2000-2010 and 2010-2020 final series, and the California 2020 count file respond with HTTP 200.
- The QCEW open data address responds without a key.
- The BLS pages return 403 until a contact address is in the request, which is what BLS documents.
- The Census API (`api.census.gov`) now asks for a key on the 2020 count query, so I use the open download file for the 2020 count instead.
- The two California Department of Finance files exist in the Internet Archive. I downloaded the county file (about 32 KB) and read it. It is the May 2019 release: 2010 to 2018 are the state's estimates, and 2019 onward are projections. The larger P-3 file has not been downloaded.
