"""Receipts: a record of what was downloaded, when, and a fingerprint of the exact bytes.

Anyone who downloads the same file later can check they got the same one.
"""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_receipt(receipts_file: Path, *, source_id: str, url: str, saved_as: Path, data: bytes) -> dict:
    receipt = {
        "source_id": source_id,
        "url": url,
        "saved_as": str(saved_as),
        "bytes": len(data),
        "sha256": sha256_bytes(data),
        "fetched_at": datetime.now(UTC).isoformat(timespec="seconds"),
    }
    receipts_file.parent.mkdir(parents=True, exist_ok=True)
    with open(receipts_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(receipt) + "\n")
    return receipt
