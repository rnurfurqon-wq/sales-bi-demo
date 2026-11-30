"""Dashboard 2: combine many intercompany Excel files into one Fact_Sales table.

Problems in the real files that this handles:
- one file per year, one sheet per month
- 2 or 3 title rows above the header (the header row moves)
- a TOTAL row and empty rows at the bottom
- the same product typed in different ways ("VITABOOST 30 CAPS", "Vita Boost 30s")

Every output row keeps Sumber_File, Sumber_Sheet and Baris_Excel, so any
number on the dashboard can be traced back to one cell in one file.
"""
from __future__ import annotations

from datetime import date, datetime
from pathlib import Path

from .generate import CUSTOMERS, ITEM_VARIANTS, MONTHS_ID

UNMAPPED = "(belum dipetakan)"
HEADER_FIRST_CELL = "Invoice Date"

# Dim_Produk: raw item name -> clean product name
DIM_PRODUK = {raw: prod for prod, raws in ITEM_VARIANTS.items() for raw in raws}
# Dim_Customer: code -> (name, group)
DIM_CUSTOMER = dict(CUSTOMERS)


def _norm(s: str) -> str:
    return " ".join(str(s).split()).upper()


_PRODUK_NORM = {_norm(k): v for k, v in DIM_PRODUK.items()}


def map_item(raw: str) -> str:
    return _PRODUK_NORM.get(_norm(raw), UNMAPPED)


def read_file(path: Path) -> list[dict]:
    from openpyxl import load_workbook

    wb = load_workbook(path, read_only=True, data_only=True)
    out: list[dict] = []
    for ws in wb.worksheets:
        header = None
        for i, row in enumerate(ws.iter_rows(values_only=True), start=1):
            if header is None:
                if row and row[0] == HEADER_FIRST_CELL:
                    header = [str(c).strip() if c else "" for c in row]
                continue
            rec = dict(zip(header, row))
            inv_date = rec.get("Invoice Date")
            if not isinstance(inv_date, (date, datetime)):
                continue  # empty row, TOTAL row, notes
            if isinstance(inv_date, datetime):
                inv_date = inv_date.date()
            gross = rec.get("Gross Amount") or 0
            disc = rec.get("Discount") or 0
            out.append({
                "Tahun": inv_date.year,
                "Bulan_No": inv_date.month,
                "Bulan": MONTHS_ID[inv_date.month - 1],
                "Periode": f"{inv_date:%Y-%m}",
                "Invoice_Date": inv_date,
                "Customer": rec.get("Customer"),
                "PO": rec.get("PO"),
                "SO_No": rec.get("SO No"),
                "Invoice_No": rec.get("Invoice No"),
                "Delivery_No": rec.get("Delivery No"),
                "Item_Raw": rec.get("Item"),
                "Produk": map_item(rec.get("Item") or ""),
                "Qty": rec.get("Qty") or 0,
                "Unit_Price": rec.get("Unit Price") or 0,
                "Gross_Amount": gross,
                "Discount": disc,
                "DPP": gross - disc,
                "Sumber_File": path.name,
                "Sumber_Sheet": ws.title,
                "Baris_Excel": i,
            })
    wb.close()
    return out


def consolidate(folder: str | Path) -> list[dict]:
    rows: list[dict] = []
    for path in sorted(Path(folder).glob("*.xlsx")):
        rows.extend(read_file(path))
    for r in rows:
        name, group = DIM_CUSTOMER.get(r["Customer"], (r["Customer"], "Lainnya"))
        r["Nama_Customer"] = name
        r["Grup_Customer"] = group
        r["Bulan Key"] = r["Periode"]
    return rows


def unmapped_items(rows: list[dict]) -> list[dict]:
    """Rows whose item name is not in Dim_Produk yet: fix the mapping, not the data."""
    return [r for r in rows if r["Produk"] == UNMAPPED]


# Dashboard 2 measures --------------------------------------------------------
def harga_satuan(rows: list[dict], produk: str) -> float | None:
    """[Harga Satuan]: unit price on the latest invoice of this product."""
    rs = [r for r in rows if r["Produk"] == produk]
    if not rs:
        return None
    latest = max(r["Invoice_Date"] for r in rs)
    return max(r["Unit_Price"] for r in rs if r["Invoice_Date"] == latest)


def jumlah_so(rows: list[dict]) -> int:
    """[Jumlah SO]: one SO = one Customer + PO pair."""
    return len({(r["Customer"], r["PO"]) for r in rows})
