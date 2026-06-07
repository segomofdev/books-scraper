"""HTTP layer: a requests session with automatic retries and back-off.

Using requests (no browser) because this site serves plain HTML — it's far
faster and lighter than Selenium. Picking the right tool for the page is the
point: browser only when the content actually needs JavaScript.
"""
from __future__ import annotations

import logging

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .config import settings

log = logging.getLogger(__name__)


def build_session() -> requests.Session:
    session = requests.Session()
    session.headers.update({"User-Agent": settings.user_agent})

    retry = Retry(
        total=settings.max_retries,
        backoff_factor=0.6,                       # 0.6s, 1.2s, 2.4s ...
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset(["GET"]),
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    return session


def get(session: requests.Session, url: str) -> str:
    log.info("GET %s", url)
    resp = session.get(url, timeout=settings.timeout)
    resp.raise_for_status()
    resp.encoding = resp.apparent_encoding  # fix mojibake in prices (£)
    return resp.text
