"""Offline tests. None of these touch the internet."""

import urllib.request
from datetime import date

import pytest

from ledger import fetch, receipts, registry, snapshot


def test_sources_file_is_valid():
    assert registry.check_sources(registry.load_sources()) == []


def test_every_measure_has_sources():
    measures = {s["measure"] for s in registry.load_sources()}
    assert measures == {"population", "unemployment", "jobs"}


def test_bad_source_is_caught():
    bad = [{"id": "x", "measure": "weather", "kind": "vintage", "access": "open", "url": "http://x", "label": ""}]
    problems = registry.check_sources(bad)
    assert len(problems) == 3
    assert any("measure" in p for p in problems)
    assert any("https" in p for p in problems)
    assert any("label" in p for p in problems)


def test_58_california_counties():
    counties = registry.load_counties()
    assert len(counties) == 58
    assert len({c["fips"] for c in counties}) == 58
    assert all(c["fips"].startswith("06") and len(c["fips"]) == 5 for c in counties)


def test_fingerprint_is_the_known_sha256():
    assert receipts.sha256_bytes(b"abc") == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"


def test_contact_source_needs_an_address():
    with pytest.raises(RuntimeError):
        fetch.user_agent("contact", environ={})
    assert "me@example.com" in fetch.user_agent("contact", environ={"BLS_CONTACT_EMAIL": "me@example.com"})
    assert "@" not in fetch.user_agent("open", environ={})


def test_fetch_saves_file_and_receipt(tmp_path):
    source = {"id": "demo", "access": "open"}
    seen = {}

    def fake_opener(request: urllib.request.Request) -> bytes:
        seen["agent"] = request.get_header("User-agent")
        return b"hello"

    out = fetch.fetch_to_file(source, "https://example.org/a.csv", tmp_path / "a.csv", tmp_path / "r.jsonl", opener=fake_opener)
    assert (tmp_path / "a.csv").read_bytes() == b"hello"
    assert out["sha256"] == receipts.sha256_bytes(b"hello")
    assert (tmp_path / "r.jsonl").read_text().count("\n") == 1
    assert "county-accuracy-ledger" in seen["agent"]


def test_fetch_retries_then_gives_up(tmp_path):
    calls = {"n": 0}

    def always_fails(request):
        calls["n"] += 1
        raise OSError("nope")

    with pytest.raises(RuntimeError):
        fetch.fetch_to_file({"id": "demo", "access": "open"}, "https://example.org/a", tmp_path / "a", tmp_path / "r.jsonl",
                            opener=always_fails, tries=3, wait_seconds=0)
    assert calls["n"] == 3


def test_snapshot_saves_one_file_per_county(tmp_path):
    def fake_fetcher(source, url, dest, receipts_file):
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(url)
        return {"url": url, "saved_as": str(dest)}

    out = snapshot.snapshot_qcew(2026, 2, tmp_path, fetcher=fake_fetcher, today=date(2026, 12, 11))
    assert len(out) == 58
    assert (tmp_path / "qcew" / "2026q2" / "2026-12-11" / "06001.csv").exists()
    assert "/area/06115.csv" in out[-1]["url"]
