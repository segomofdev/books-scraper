"""Central configuration."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    # Public sandbox e-commerce site built for scraping practice.
    base_url: str = "https://books.toscrape.com/"
    start_path: str = "catalogue/page-1.html"

    # HTTP behaviour
    timeout: int = 15
    max_retries: int = 3
    request_delay: float = 0.5  # polite pause between requests (seconds)

    user_agent: str = (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )

    output_dir: Path = Path("output")


settings = Settings()
