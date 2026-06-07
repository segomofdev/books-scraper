"""Price-change tracking.

Compares the current run against the previous snapshot and reports what
changed — the core of any price-monitoring use case. Snapshots are stored as
JSON keyed by product URL.
"""
from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from pathlib import Path

from .models import Product

log = logging.getLogger(__name__)


@dataclass
class PriceChange:
    title: str
    old_price: float
    new_price: float
    url: str

    @property
    def delta(self) -> float:
        return round(self.new_price - self.old_price, 2)


def _load_snapshot(path: Path) -> dict[str, dict]:
    if not path.exists():
        return {}
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def save_snapshot(products: list[Product], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {p.url: {"title": p.title, "price": p.price} for p in products}
    with path.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)


def detect_changes(products: list[Product], snapshot_path: Path) -> list[PriceChange]:
    previous = _load_snapshot(snapshot_path)
    if not previous:
        log.info("No previous snapshot — establishing baseline.")
        return []

    changes: list[PriceChange] = []
    for p in products:
        old = previous.get(p.url)
        if old and old["price"] != p.price:
            changes.append(PriceChange(p.title, old["price"], p.price, p.url))

    if changes:
        log.info("Detected %d price change(s):", len(changes))
        for c in changes:
            sign = "+" if c.delta > 0 else ""
            log.info("  %s: %.2f -> %.2f (%s%.2f)",
                     c.title, c.old_price, c.new_price, sign, c.delta)
    else:
        log.info("No price changes since last run.")
    return changes
