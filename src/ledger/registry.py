"""Reads the list of data sources and California counties, and checks they make sense."""

from __future__ import annotations

import csv
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCES_FILE = ROOT / "config" / "sources.toml"
COUNTIES_FILE = ROOT / "config" / "ca_counties.csv"

MEASURES = {"population", "unemployment", "jobs"}
KINDS = {"vintage", "truth", "forecast", "live"}
ACCESS = {"open", "contact", "key"}


def load_sources(path: Path = SOURCES_FILE) -> list[dict]:
    with open(path, "rb") as f:
        sources = tomllib.load(f)["source"]
    problems = check_sources(sources)
    if problems:
        raise ValueError("Bad sources file:\n" + "\n".join(problems))
    return sources


def check_sources(sources: list[dict]) -> list[str]:
    """Return a list of plain-language problems. An empty list means the file is fine."""
    problems: list[str] = []
    seen: set[str] = set()
    for s in sources:
        sid = s.get("id", "<missing id>")
        if sid in seen:
            problems.append(f"{sid}: id is used twice")
        seen.add(sid)
        if s.get("measure") not in MEASURES:
            problems.append(f"{sid}: measure must be one of {sorted(MEASURES)}")
        if s.get("kind") not in KINDS:
            problems.append(f"{sid}: kind must be one of {sorted(KINDS)}")
        if s.get("access") not in ACCESS:
            problems.append(f"{sid}: access must be one of {sorted(ACCESS)}")
        if not str(s.get("url", "")).startswith("https://"):
            problems.append(f"{sid}: url must start with https://")
        if not s.get("label"):
            problems.append(f"{sid}: needs a label")
    return problems


def load_counties(path: Path = COUNTIES_FILE) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))
