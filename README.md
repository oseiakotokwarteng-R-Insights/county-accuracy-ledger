# County Accuracy Ledger

Official county numbers get revised later, and forecasts miss. I'm building a free, public record of how far California's county numbers for population, unemployment and jobs landed from what turned out to be true. It's a project from [Managed Analytics](https://managedanalytics.co).

## The plan, in plain words

For each of California's 58 counties, the ledger compares the number officials published first, or a forecast they made, against the number found later:

- **Population:** the Census Bureau's earlier estimates against the later corrected ones and the 2020 Census count, and the state's 2016 forecast for 2020 against what happened.
- **Unemployment:** the first published county rate against the revised rate.
- **Jobs:** the first published QCEW employment figure against the revised one, as net change in jobs in the county.

Counties get grouped by size, so each one can carry a plain "trust range": how far numbers for counties like this one usually land from the later figure.

## Where it stands

One measure has a first look, and the other two have not been started.

**First result (population, 2011 to 2019).** I compared the Census Bureau's first published population estimate for each of the 58 counties and each year with the final number for the same date. That's 522 comparisons. The typical miss was 0.5%, and about 88% landed within 2%. The biggest misses are in the smallest counties: Trinity County's 2019 estimate was 22.8% too low. This is a first look. I haven't yet separated out the pandemic for the state's forecast, added later years, or tested trust ranges on years left out.

![First-published county population estimates against the final number, by county size](docs/first_result.png)

The code is `src/ledger/population.py`, and the results are in `data/results/`. To redo it, run `python -m ledger.population_download`, then `python -m ledger.population`.

What else exists:

- A checked list of every data source I'll use: [docs/sources.md](docs/sources.md). I confirmed each address responds. I've read the Census files for 2011 to 2020, the final 2010 to 2020 table, and the state's saved 2016 projection file, and nothing else yet.
- A downloader that identifies itself properly, retries, and writes a receipt with a SHA-256 fingerprint for every file.
- A snapshot command that saves today's QCEW files for all 58 counties, so first releases can be compared with later ones.
- Offline tests, and tests that run automatically on GitHub.
- The build plan, phase by phase: [docs/build_plan.md](docs/build_plan.md).
- Plain definitions of every term: [docs/definitions.md](docs/definitions.md).

## What I don't know yet

- What the unemployment and jobs comparisons will show.
- Whether the pattern in the population result (the biggest misses in the smallest counties) holds up with more years and for the other two measures.
- Where the Census Vintage 2010 county file is, so 2010 is not scored yet.
- Whether earlier versions of the state's population forecasts can be recovered beyond one saved copy.
- How far back first-published jobs and unemployment numbers can be rebuilt. The saved record for those starts when the snapshots start.

## Running it

You need Python 3.11 or newer.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
pytest -q
```

To fetch from BLS, copy `.env.example` to `.env` and add a contact address. Nothing in `.env` goes into the repository.

## License

MIT for the code. The data comes from the Census Bureau, BLS, the St. Louis Fed and the California Department of Finance, which publish it for public use.
