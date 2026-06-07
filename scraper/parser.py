"""Parsing layer: turn raw HTML into Product objects.

All site-specific selectors live here, so a markup change touches only this
file — the fetching, exporting, and tracking logic stay untouched.
"""
from __future__ import annotations

import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from .models import Product

_RATING_WORDS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
_PRICE_RE = re.compile(r"([£$€])\s*([\d.,]+)")


def _parse_price(text: str) -> tuple[float, str]:
    m = _PRICE_RE.search(text)
    if not m:
        return 0.0, ""
    currency, amount = m.group(1), m.group(2).replace(",", "")
    return float(amount), currency


def _parse_rating(article) -> int:
    tag = article.select_one("p.star-rating")
    if not tag:
        return 0
    for cls in tag.get("class", []):
        if cls in _RATING_WORDS:
            return _RATING_WORDS[cls]
    return 0


def parse_listing(html: str, page_url: str) -> list[Product]:
    soup = BeautifulSoup(html, "html.parser")
    products: list[Product] = []
    for art in soup.select("article.product_pod"):
        link = art.select_one("h3 a")
        title = link.get("title", "").strip() if link else ""
        price, currency = _parse_price(
            art.select_one("p.price_color").get_text(strip=True)
        )
        in_stock = "in stock" in art.select_one(
            "p.instock.availability"
        ).get_text(strip=True).lower()
        url = urljoin(page_url, link["href"]) if link else page_url
        products.append(Product(title, price, currency,
                                _parse_rating(art), in_stock, url))
    return products


def next_page_url(html: str, page_url: str) -> str | None:
    soup = BeautifulSoup(html, "html.parser")
    nxt = soup.select_one("li.next > a")
    return urljoin(page_url, nxt["href"]) if nxt else None
