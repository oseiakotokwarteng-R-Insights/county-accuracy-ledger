# County Accuracy Ledger

A county's population, unemployment rate and job count come from the Census Bureau and the Bureau of Labor Statistics. They are estimates, and they get revised later. But grants get scored and plans get written on the first version. I want to know how far off that first version usually is, so I'm building a free, public record of it for California's 58 counties. It's a project from [Managed Analytics](https://managedanalytics.co). I'm using only public data so you can check every step.

## What it measures

Three numbers. For each one, I compare what was published first (or forecast) with what was found later.

1. **Population.** The Census Bureau's yearly county estimates against the final numbers for the same dates. I'm also comparing the California Department of Finance's 2016 forecast of each county's 2020 population with the 2020 Census count. That one is only a first pass so far (see below).
2. **Unemployment.** The county unemployment rate when BLS first published it, against the rate after BLS revised it.
3. **Jobs.** Jobs located in the county, counted where the work happens, from the BLS Quarterly Census of Employment and Wages (QCEW). I use net change: jobs this quarter minus jobs in the same quarter a year earlier. First published against revised.

Counties will be grouped by size, because a county of 1,000 people and one of 10 million shouldn't get the same confidence. For each group I want to report the typical miss and the worst case, and then test that on years I left out of the calculation.

## Where it stands

Only population has a first look. Unemployment and jobs are not started.

### The first result

For each of the 58 counties and each year from 2011 to 2019, I compared the Census Bureau's first published estimate with the final number for that same July 1. That's 522 comparisons. The typical miss was 0.5%, and about 88% of them landed within 2%.

| County size (2010 Census) | Counties | Typical miss | Worst miss |
|---|---|---|---|
| Under 50,000 | 15 | 0.9% | 22.8% |
| 50,000 to 249,999 | 17 | 0.8% | 5.5% |
| 250,000 to 999,999 | 17 | 0.3% | 1.6% |
| 1,000,000 or more | 9 | 0.5% | 2.8% |

![Each dot is one county in one year. The biggest misses are in the smallest counties.](docs/first_result.png)

The biggest misses are in the smallest counties, but the typical miss doesn't shrink steadily as counties get bigger. The two largest groups are both under 1%, and the biggest counties are slightly worse than the middle group.

One county does most of the damage. Trinity County has roughly 15,000 people. The Census Bureau's estimate for it fell every year, from 13,723 in 2011 to 12,285 in 2019. The final numbers went the other way, from 14,167 to 15,908. By 2019 the estimate was 22.8% too low. Take Trinity out and the worst miss in the smallest group is 9.1% (Mono County in 2019, too high). I haven't looked into why Trinity went so wrong.

I also compared the state's 2016 forecast for 2020 with the April 1, 2020 Census count. The forecast was too high for 38 of the 58 counties, and the typical miss was 2.7%. That number is not clean yet. The forecast is for July 1 and the count is for April 1, and I haven't separated out the pandemic. The results are in `data/results/` if you want to look, but I wouldn't quote that number.

### What this doesn't show

- It's one measure out of three. I don't know yet whether unemployment and jobs look the same.
- It doesn't include 2010, because I couldn't find the Census Bureau's county file for that release.
- It stops at 2019. The estimates from 2020 on don't have a final number to compare with yet.
- "Final" means the best number available today. It isn't a promise that it will never change.
- I haven't built the trust ranges or tested them on years I left out.

## How it's built

- `config/sources.toml` lists every data source, with its address. I checked that each one responds. The tests check the list.
- The downloader tries again when a download fails, and writes a receipt for every file: where it came from, when, and a SHA-256 fingerprint. The receipts for the population files are in `data/receipts/`.
- `src/ledger/population.py` does the first comparison. The raw files stay out of the repository. The results are in `data/results/`.
- There are 16 tests, and they run on GitHub for every change. Two of them read the real files, so they run on my computer and skip on GitHub. One recomputes Alameda County by hand. Another checks that the 58 counties add up to California's 2020 Census total.
- A snapshot command that saves the current QCEW file for all 58 counties is written, but I've only tried it on made-up data. The schedule in `.github/workflows/snapshot.yml` is turned off, so nothing is being saved yet.

The build plan is in [docs/build_plan.md](docs/build_plan.md), the sources in [docs/sources.md](docs/sources.md), and my definitions of the three numbers in [docs/definitions.md](docs/definitions.md).

## Things I don't know yet

- Whether the pattern holds for unemployment and jobs, and with more years.
- Where to find the Census Bureau's 2010 county file.
- Whether earlier versions of the state's population forecast can be recovered. I have one saved copy, from the Internet Archive.
- How far back I can rebuild first-published jobs and unemployment numbers. The record for those starts when the snapshots start.

## Running it

You need Python 3.11 or newer.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev,analysis]"
pytest -q
```

To redo the first result, run these three. The first downloads about 23 MB from the Census Bureau and the Internet Archive.

```powershell
python -m ledger.population_download
python -m ledger.population
python scripts/make_first_result_chart.py
```

BLS asks for a contact address when you download from it, so copy `.env.example` to `.env` and fill it in. The population files don't need it. Nothing in `.env` goes into the repository.

## License

The code is MIT. The data comes from the Census Bureau, BLS, the St. Louis Fed and the California Department of Finance, which publish it for public use.
