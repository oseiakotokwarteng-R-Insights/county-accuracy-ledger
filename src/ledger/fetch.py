"""Downloads one file, saves it, and writes a receipt.

BLS refuses requests without a real contact address, and the St. Louis Fed needs a free key.
Both come from environment variables, so nothing personal is stored in the repository.
"""

from __future__ import annotations

import os
import time
import urllib.request
from collections.abc import Callable
from pathlib import Path

from .receipts import write_receipt

Opener = Callable[[urllib.request.Request], bytes]


def _default_opener(request: urllib.request.Request) -> bytes:
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def user_agent(access: str, environ: dict | None = None) -> str:
    """Build the User-Agent. Sources that need a contact address stop if it is missing."""
    env = os.environ if environ is None else environ
    base = "county-accuracy-ledger (public research project)"
    if access == "contact":
        email = env.get("BLS_CONTACT_EMAIL", "").strip()
        if not email:
            raise RuntimeError("This source needs BLS_CONTACT_EMAIL set (see .env.example).")
        return f"{base}; {email}"
    return base


def fetch_to_file(
    source: dict,
    url: str,
    dest: Path,
    receipts_file: Path,
    *,
    opener: Opener = _default_opener,
    tries: int = 3,
    wait_seconds: float = 2.0,
    environ: dict | None = None,
) -> dict:
    """Download url to dest, retrying on failure, and write a receipt."""
    request = urllib.request.Request(url, headers={"User-Agent": user_agent(source["access"], environ)})
    last_error: Exception | None = None
    for attempt in range(1, tries + 1):
        try:
            data = opener(request)
            break
        except Exception as error:  # noqa: BLE001 - we retry on any download problem
            last_error = error
            if attempt < tries:
                time.sleep(wait_seconds * attempt)
    else:
        raise RuntimeError(f"Could not download {url} after {tries} tries: {last_error}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    return write_receipt(receipts_file, source_id=source["id"], url=url, saved_as=dest, data=data)
