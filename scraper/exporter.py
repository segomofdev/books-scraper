"""Export products to a formatted Excel workbook (and CSV).

The Excel file is what most clients actually want: a clean, formatted sheet
they can open and use immediately — plus a summary sheet with live formulas.
"""
from __future__ import annotations

import csv
import logging
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from .models import Product

log = logging.getLogger(__name__)

_HEADER_FILL = PatternFill("solid", fgColor="1F2937")
_HEADER_FONT = Font(name="Arial", bold=True, color="FFFFFF", size=11)
_BODY_FONT = Font(name="Arial", size=10)
_COLUMNS = ["Title", "Price", "Currency", "Rating (1-5)", "In stock", "URL"]


def to_excel(products: list[Product], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()

    # --- Data sheet ---
    ws = wb.active
    ws.title = "Products"
    ws.append(_COLUMNS)
    for c in range(1, len(_COLUMNS) + 1):
        cell = ws.cell(row=1, column=c)
        cell.fill = _HEADER_FILL
        cell.font = _HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center")

    for p in products:
        ws.append([p.title, p.price, p.currency, p.rating,
                   "Yes" if p.in_stock else "No", p.url])

    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.font = _BODY_FONT
    ws["B1"].comment = None
    for cell in ws["B"][1:]:
        cell.number_format = "#,##0.00"

    widths = [52, 10, 10, 12, 10, 60]
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"

    # --- Summary sheet (live formulas, not hardcoded) ---
    s = wb.create_sheet("Summary")
    n = len(products)
    last = n + 1  # last data row on Products sheet
    s["A1"] = "Metric"; s["B1"] = "Value"
    for c in ("A1", "B1"):
        s[c].fill = _HEADER_FILL
        s[c].font = _HEADER_FONT
    rows = [
        ("Total products", f"=COUNTA(Products!A2:A{last})"),
        ("Average price", f"=AVERAGE(Products!B2:B{last})"),
        ("Min price", f"=MIN(Products!B2:B{last})"),
        ("Max price", f"=MAX(Products!B2:B{last})"),
        ("In stock", f'=COUNTIF(Products!E2:E{last},"Yes")'),
        ("Avg rating", f"=AVERAGE(Products!D2:D{last})"),
    ]
    for i, (label, formula) in enumerate(rows, start=2):
        s.cell(row=i, column=1, value=label).font = _BODY_FONT
        cell = s.cell(row=i, column=2, value=formula)
        cell.font = _BODY_FONT
        if "price" in label.lower():
            cell.number_format = "#,##0.00"
        elif "rating" in label.lower():
            cell.number_format = "0.0"
    s.column_dimensions["A"].width = 18
    s.column_dimensions["B"].width = 16

    wb.save(path)
    log.info("Wrote %d products to %s", n, path)


def to_csv(products: list[Product], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(_COLUMNS)
        for p in products:
            w.writerow([p.title, p.price, p.currency, p.rating,
                        "Yes" if p.in_stock else "No", p.url])
    log.info("Wrote %d products to %s", len(products), path)
