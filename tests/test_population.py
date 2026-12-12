"""Tests for the population comparison. The last two run only if the raw files have been downloaded."""

import pytest

from ledger import population as pop
from ledger.registry import load_counties

HAVE_FILES = (pop.RAW_DIR / pop.INTERCENSAL_FILE).exists() and (pop.RAW_DIR / "co-est2019-alldata.csv").exists()


def test_error_is_positive_when_first_number_was_too_high():
    assert pop.pct_error(110, 100) == pytest.approx(10.0)
    assert pop.pct_error(90, 100) == pytest.approx(-10.0)
    assert pop.pct_error(100, 100) == 0


def test_size_groups_cover_every_size_once():
    assert pop.size_group(1_200) == "under 50,000"
    assert pop.size_group(50_000) == "50,000 to 249,999"
    assert pop.size_group(249_999) == "50,000 to 249,999"
    assert pop.size_group(250_000) == "250,000 to 999,999"
    assert pop.size_group(1_000_000) == "1,000,000 or more"
    assert pop.size_group(10_000_000) == "1,000,000 or more"


def test_county_names_are_cleaned():
    assert pop._clean_name(".Alameda County, California") == "Alameda"
    assert pop._clean_name("Alameda County") == "Alameda"
    assert pop._clean_name("San Luis Obispo County") == "San Luis Obispo"


def test_summary_reports_typical_miss_and_worst_case():
    rows = [
        {"fips": "06001", "size_group": "under 50,000", "error_pct": e} for e in (-1.0, 1.0, -2.0, 2.0, 10.0)
    ]
    (summary,) = pop.summarise(rows)
    assert summary["typical_miss_pct"] == 2.0
    assert summary["worst_case_pct"] == 10.0
    assert summary["numbers_checked"] == 5
    assert summary["counties"] == 1


def test_percentile_of_one_to_five():
    assert pop._percentile([1, 2, 3, 4, 5], 0.5) == 3
    assert pop._percentile([1, 2, 3, 4, 5], 1.0) == 5


@pytest.mark.skipif(not HAVE_FILES, reason="raw files not downloaded")
def test_every_county_and_year_is_present_and_totals_match_the_state():
    rows = pop.first_vs_later()
    assert len(rows) == 58 * len(pop.VINTAGE_YEARS)
    assert {r["fips"] for r in rows} == {c["fips"] for c in load_counties()}
    # The 58 final April 1, 2020 Census counts add up to California's published total.
    names = {c["name"]: c["fips"] for c in load_counties()}
    final = pop.read_intercensal(pop.RAW_DIR / pop.INTERCENSAL_FILE, names)
    assert sum(v["census_2020"] for v in final.values()) == 39_538_265


@pytest.mark.skipif(not HAVE_FILES, reason="raw files not downloaded")
def test_a_known_number_is_recomputed_by_hand():
    # Alameda County, Vintage 2019 estimate for July 1, 2019 against the final July 1, 2019 number.
    rows = pop.first_vs_later()
    (alameda,) = [r for r in rows if r["county"] == "Alameda" and r["year"] == 2019]
    assert alameda["first_published"] == 1_671_329
    assert alameda["later_final"] == 1_683_879
    assert alameda["error_pct"] == pytest.approx((1_671_329 - 1_683_879) / 1_683_879 * 100, abs=0.001)
