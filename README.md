# E-Commerce Catalogue Scraper → Excel (Python · requests · BeautifulSoup)

A fast, production-style scraper that crawls a full e-commerce catalogue,
exports it to a **formatted Excel workbook** (and CSV), and **tracks price
changes** between runs — the core of any price-monitoring workflow.

Built **without a browser**, on `requests` + `BeautifulSoup`, because the
target serves plain HTML. Choosing the right tool per page is deliberate:
no-browser scraping is far faster and lighter, and the browser comes out only
when a page actually needs JavaScript. (For a Selenium-based JS-rendering
example, see my companion project.)

---

## Features

- **Full catalogue crawl** — follows pagination to the last page
- **Clean, formatted Excel output** — styled header, frozen top row,
  auto-sized columns, plus a **Summary sheet with live formulas**
  (count, average/min/max price, in-stock count, average rating)
- **CSV export** alongside the workbook
- **Price-change tracking** — compares each run to the previous snapshot and
  reports what went up or down (price monitoring out of the box)
- **Robust HTTP** — session with automatic retries and exponential back-off
  on transient errors (429/5xx)
- **Polite crawling** — configurable delay between requests
- **Separation of concerns** — fetching, parsing, exporting, and tracking are
  isolated modules, so a site change touches only the parser
- **Dockerized** and **CI/CD-ready** (GitHub Actions: daily run + artifact)

---

## Tech stack

`Python 3.12` · `requests` · `BeautifulSoup4` · `openpyxl` · `Docker` · `GitHub Actions`

---

## Project structure

```
books-scraper/
├── scraper/
│   ├── main.py        # orchestration / entry point
│   ├── config.py      # all tunable settings
│   ├── models.py      # typed Product model
│   ├── fetcher.py     # requests session with retries & back-off
│   ├── parser.py      # BeautifulSoup parsing (all selectors live here)
│   ├── exporter.py    # formatted Excel + CSV
│   └── tracker.py     # price-change detection between runs
├── .github/workflows/scrape.yml   # CI: scheduled run + artifact upload
├── Dockerfile
├── requirements.txt
└── output/            # results land here (Excel, CSV, snapshot)
```

---

## Quick start

### Local

```bash
git clone https://github.com/segomofdev/books-scraper.git
cd books-scraper
pip install -r requirements.txt
python -m scraper.main
```

Outputs land in `output/`:
- `products.xlsx` — formatted workbook with a Summary sheet
- `products.csv` — same data as CSV
- `snapshot.json` — baseline used to detect price changes next run

Run it again later and the log reports any price changes since the last run.

### Docker

```bash
docker build -t books-scraper .
docker run --rm -v "$(pwd)/output:/app/output" books-scraper
```

---

## Example output

See `output/products.sample.xlsx` and `output/products.sample.csv` for a sample
of the deliverable. The Excel `Summary` sheet computes everything with live
formulas, so it updates if the data is edited:

| Metric          | Value  |
|-----------------|--------|
| Total products  | =COUNTA(...) |
| Average price   | =AVERAGE(...) |
| In stock        | =COUNTIF(...,"Yes") |

---

## Adapting to another site

Point it at a different catalogue by editing **one file** — `scraper/parser.py`
— to update the selectors (product card, title, price, rating, availability,
next-page link). The HTTP layer, Excel/CSV export, and price tracking are
site-agnostic and stay as-is.

---

## Notes

This targets [`books.toscrape.com`](https://books.toscrape.com/), a public
sandbox built specifically for practicing web scraping. Always review a site's
Terms of Service and `robots.txt` before scraping, and crawl respectfully
(rate limiting is built in).
