"""Typed data model for a scraped product."""
from __future__ import annotations

from dataclasses import dataclass, asdict


@dataclass
class Product:
    title: str
    price: float
    currency: str
    rating: int          # 1-5
    in_stock: bool
    url: str

    def as_dict(self) -> dict:
        return asdict(self)
