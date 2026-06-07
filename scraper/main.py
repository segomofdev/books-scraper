"""Entry point: crawl the full catalogue, export to Excel/CSV, track price changes.

Usage:
    python -m scraper.main
"""
from __future__ import annotations

import logging
import time
from urllib.parse import urljoin

from .config import settings
from .exporter import to_csv, to_excel
from .fetcher import build_session, get
from .models import Product
from .parser import next_page_url, parse_listing
from .tracker import detect_changes, save_snapshot

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("scraper")


def scrape_catalogue() -> list[Product]:
    session = build_session()
    url: str | None = urljoin(settings.base_url, settings.start_path)
    products: list[Product] = []
    page = 1

    while url:
        html = get(session, url)
        products.extend(parse_listing(html, url))
        url = next_page_url(html, url)
        page += 1
        if url:
            time.sleep(settings.request_delay)

    log.info("Scraped %d products across %d page(s).", len(products), page - 1)
    return products


def main() -> None:
    out = settings.output_dir
    products = scrape_catalogue()

    to_excel(products, out / "products.xlsx")
    to_csv(products, out / "products.csv")

    # Price monitoring: compare to the previous run, then update the baseline.
    detect_changes(products, out / "snapshot.json")
    save_snapshot(products, out / "snapshot.json")


if __name__ == "__main__":
    main()
