"""Make fictional data for the demo.

1. B2C order lines (like an e-commerce / telesales system) -> SQLite table
   `sales_order_lines`, the same shape as sql/sqlserver/01_source_table.sql.
2. Messy intercompany Excel files (one sheet per month, title rows on top,
   different raw item names, a TOTAL row at the bottom).

Nothing here is real: products, companies, prices and numbers are made up.
"""
from __future__ import annotations

import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

START = date(2025, 1, 1)
END = date(2026, 10, 31)  # "data until" date of the demo

ENTITIES = ["Entity A", "Entity B"]

# product -> (price, base return chance, launch date)
PRODUCTS = {
    "VitaBoost":    (189_000, 0.10, START),
    "FiberMax":     (129_000, 0.14, START),
    "SlimTea":      (159_000, 0.24, START),
    "JointCare":    (219_000, 0.12, START),
    "NightCalm":    (149_000, 0.09, START),
    "ImmunoPlus":   (175_000, 0.07, START),
    "KidsGrow":     (99_000,  0.05, START),
    "GlowCollagen": (249_000, 0.18, START),
    "LiverDetox":   (199_000, 0.30, START),
    "OmegaHeart":   (229_000, 0.08, START),
    "EyeVita":      (139_000, 0.11, START),
    "ProBiota":     (169_000, 0.06, date(2025, 10, 1)),  # launched later
    "SampleKit":    (25_000,  0.60, START),              # very few orders
}
# The source system stores one product code in upper case.
RAW_CODE = {"VitaBoost": "VITABOOST"}
# How popular each product is (relative weight)
WEIGHT = {"VitaBoost": 14, "FiberMax": 10, "SlimTea": 9, "JointCare": 8,
          "NightCalm": 7, "ImmunoPlus": 7, "KidsGrow": 6, "GlowCollagen": 6,
          "LiverDetox": 5, "OmegaHeart": 4, "EyeVita": 3, "ProBiota": 8,
          "SampleKit": 0}  # SampleKit is added by hand, see below

REGIONS = {
    "Jawa": ["DKI Jakarta", "Jawa Barat", "Jawa Tengah", "Jawa Timur", "Banten", "DI Yogyakarta"],
    "Sumatera": ["Sumatera Utara", "Sumatera Selatan", "Riau", "Lampung"],
    "Kalimantan": ["Kalimantan Timur", "Kalimantan Barat", "Kalimantan Selatan"],
    "Sulawesi": ["Sulawesi Selatan", "Sulawesi Utara"],
    "Bali & Nusa Tenggara": ["Bali", "Nusa Tenggara Barat"],
    "Maluku & Papua": ["Maluku", "Papua"],
}
REGION_WEIGHT = {"Jawa": 55, "Sumatera": 18, "Kalimantan": 9, "Sulawesi": 8,
                 "Bali & Nusa Tenggara": 6, "Maluku & Papua": 4}
CHANNELS = {"Marketplace": 40, "Social Commerce": 25, "Telesales": 25, "Reseller": 10}
PAY = {"COD": 45, "Transfer": 25, "E-Wallet": 30}

SAMPLEKIT_ORDERS = 40  # below the 100-order rule on purpose


def _pick(rng: random.Random, weights: dict) -> str:
    keys = list(weights)
    return rng.choices(keys, weights=[weights[k] for k in keys])[0]


def make_order_lines(seed: int = 7, orders_per_day: int = 22) -> list[dict]:
    rng = random.Random(seed)
    lines: list[dict] = []
    n = 0
    days = (END - START).days + 1
    sk_days = set(rng.sample(range(days), SAMPLEKIT_ORDERS))
    for d in range(days):
        day = START + timedelta(days=d)
        promo = 1.6 if day.day in (10, 11, 25) else 1.0   # twin-date promos
        k = max(1, int(rng.gauss(orders_per_day * promo, 4)))
        if d in sk_days:
            k += 1
        for i in range(k):
            n += 1
            order = f"SO{day:%y%m}-{n:06d}"
            region = _pick(rng, REGION_WEIGHT)
            prov = rng.choice(REGIONS[region])
            channel = _pick(rng, CHANNELS)
            pay = _pick(rng, PAY)
            entity = rng.choices(ENTITIES, weights=[65, 35])[0]
            if d in sk_days and i == k - 1:
                prods = ["SampleKit"]
            else:
                live = {p: w for p, w in WEIGHT.items() if w and PRODUCTS[p][2] <= day}
                prods = [_pick(rng, live)]
                if rng.random() < 0.2:
                    extra = _pick(rng, live)
                    if extra not in prods:
                        prods.append(extra)
            # one status per order (the whole parcel comes back or not)
            rr = max(PRODUCTS[p][1] for p in prods) * (1.3 if pay == "COD" else 0.7)
            u = rng.random()
            if u < 0.03:
                status = "cancel"
            elif u < 0.03 + rr * 0.85:
                status = "returned"
            elif u < 0.03 + rr:
                status = "returning"
            else:
                status = "delivered"
            rev_date = None
            if status == "delivered":
                rev = day + timedelta(days=rng.randint(2, 7))
                if rev > END:
                    status = "in_transit"
                else:
                    rev_date = rev
            for p in prods:
                qty = rng.choices([1, 2, 3, 4], weights=[60, 25, 10, 5])[0]
                revenue = qty * PRODUCTS[p][0]
                dpp = round(revenue / 1.11)
                lines.append({
                    "sale_order": order, "entity": entity,
                    "create_date": day.isoformat(),
                    "rev_date": rev_date.isoformat() if rev_date else None,
                    "item_code": RAW_CODE.get(p, p),
                    "region": region, "province": prov,
                    "channel_group": channel, "pay_method": pay,
                    "status_transport": status, "qty": qty,
                    "revenue": revenue, "rev_final": dpp, "vat_final": revenue - dpp,
                })
    return lines


COLUMNS = ["sale_order", "entity", "create_date", "rev_date", "item_code", "region",
           "province", "channel_group", "pay_method", "status_transport", "qty",
           "revenue", "rev_final", "vat_final"]


def load_sqlite(lines: list[dict], db_path: str | Path = ":memory:") -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path))
    conn.execute("DROP TABLE IF EXISTS sales_order_lines")
    conn.execute("""CREATE TABLE sales_order_lines (
        sale_order TEXT, entity TEXT, create_date TEXT, rev_date TEXT,
        item_code TEXT, region TEXT, province TEXT, channel_group TEXT,
        pay_method TEXT, status_transport TEXT, qty INTEGER,
        revenue INTEGER, rev_final INTEGER, vat_final INTEGER)""")
    conn.executemany(
        f"INSERT INTO sales_order_lines VALUES ({','.join('?' * len(COLUMNS))})",
        [tuple(r[c] for c in COLUMNS) for r in lines])
    conn.commit()
    return conn


# ---------------------------------------------------------------------------
# Intercompany Excel files
# ---------------------------------------------------------------------------
# Sister companies (fictional) and their group
CUSTOMERS = {
    "SAS": ("PT Sinar Abadi Sentosa", "Grup Retail"),
    "MJU": ("PT Maju Jaya Utama", "Grup Retail"),
    "KSM": ("PT Klinik Sehat Mandiri", "Grup Klinik"),
    "APN": ("PT Apotek Prima Nusantara", "Grup Apotek"),
}
# raw item names typed by different admins -> one clean product name
ITEM_VARIANTS = {
    "VitaBoost": ["VITABOOST 30 CAPS", "Vita Boost 30s", "VITABOOST-30"],
    "FiberMax": ["FIBERMAX SACHET 10", "Fiber Max 10 sch"],
    "JointCare": ["JOINTCARE 60 TAB", "Joint Care 60s"],
    "ImmunoPlus": ["IMMUNO PLUS 30", "IMMUNOPLUS 30 CAPS"],
    "GlowCollagen": ["GLOW COLLAGEN 15 SCH"],
}
UNMAPPED_ITEM = "TRIAL ITEM X-01"   # a new code nobody mapped yet
INTERCO_PRICE = {"VitaBoost": 120_000, "FiberMax": 80_000, "JointCare": 140_000,
                 "ImmunoPlus": 110_000, "GlowCollagen": 160_000}
MONTHS_ID = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


def make_interco_excel(folder: str | Path, seed: int = 11) -> list[dict]:
    """Write one Excel file per year (2024, 2025, 2026), one sheet per month.

    Returns the ground truth: every invoice line with the file, sheet and
    Excel row where it was written. Tests use this to check consolidation.
    """
    from openpyxl import Workbook

    rng = random.Random(seed)
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    truth: list[dict] = []
    inv = 0
    for year in (2024, 2025, 2026):
        wb = Workbook()
        wb.remove(wb.active)
        fname = f"Interco_Sales_{year}.xlsx"
        last_month = 10 if year == 2026 else 12
        for m in range(1, last_month + 1):
            sheet = f"{MONTHS_ID[m - 1]} {str(year)[2:]}"
            ws = wb.create_sheet(sheet)
            # title rows: 2 or 3 lines of text above the real header
            ws.append([f"LAPORAN PENJUALAN INTERCO - {sheet.upper()}"])
            ws.append(["Dicetak oleh: admin"])
            if m % 3 == 0:
                ws.append([])
            ws.append(["Invoice Date", "Customer", "PO", "SO No", "Invoice No",
                       "Delivery No", "Item", "Qty", "Unit Price", "Gross Amount", "Discount"])
            total = 0
            for po_i in range(rng.randint(3, 6)):
                cust = rng.choice(list(CUSTOMERS))
                po = f"PO/{cust}/{year}{m:02d}/{po_i + 1:02d}"
                so = f"SO-{year}{m:02d}{po_i + 1:02d}"
                d = date(year, m, rng.randint(1, 28))
                inv += 1
                prods = rng.sample(list(ITEM_VARIANTS), rng.randint(1, 3))
                for p in prods:
                    raw = rng.choice(ITEM_VARIANTS[p])
                    qty = rng.choice([50, 100, 150, 200, 300])
                    price = INTERCO_PRICE[p] + (5_000 if year == 2026 else 0)
                    gross = qty * price
                    disc = round(gross * rng.choice([0, 0, 0.02, 0.05]))
                    ws.append([d, cust, po, so, f"INV/{year}/{inv:05d}", f"DO/{year}/{inv:05d}",
                               raw, qty, price, gross, disc])
                    truth.append({"file": fname, "sheet": sheet, "row": ws.max_row,
                                  "produk": p, "item_raw": raw, "customer": cust,
                                  "po": po, "qty": qty, "gross": gross, "discount": disc,
                                  "invoice_date": d})
                    total += gross
            if year == 2025 and m == 6:   # one unmapped item, must be flagged
                ws.append([date(2025, 6, 30), "KSM", "PO/KSM/202506/99", "SO-20250699",
                           "INV/2025/99999", "DO/2025/99999", UNMAPPED_ITEM, 10, 50_000, 500_000, 0])
                truth.append({"file": fname, "sheet": sheet, "row": ws.max_row,
                              "produk": None, "item_raw": UNMAPPED_ITEM, "customer": "KSM",
                              "po": "PO/KSM/202506/99", "qty": 10, "gross": 500_000,
                              "discount": 0, "invoice_date": date(2025, 6, 30)})
                total += 500_000
            ws.append([])
            ws.append([None, "TOTAL", None, None, None, None, None, None, None, total, None])
        wb.save(folder / fname)
    return truth
