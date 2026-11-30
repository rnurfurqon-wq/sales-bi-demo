"""The DAX measures from powerbi/*.dax, written in Python so they can be tested.

Every function takes the fact rows (a list of dicts) and optional filters,
like a slicer: measure(rows, Entity="Entity A", Tahun="2026").
"""
from __future__ import annotations

from collections import defaultdict

METRIC_COLUMN = {"Qty": "Qty", "Revenue": "Revenue", "DPP": "DPP", "DPP (Rp)": "DPP"}
MIN_ORDERS_FOR_RR = 100


def _match(r: dict, filters: dict) -> bool:
    for k, v in filters.items():
        if k == "Tahun":
            key = r.get("Bulan Key", "")
            if key[:4] != str(v):
                return False
        elif isinstance(v, (set, list, tuple)):
            if r.get(k) not in v:
                return False
        elif r.get(k) != v:
            return False
    return True


def select(rows: list[dict], **filters) -> list[dict]:
    return [r for r in rows if _match(r, filters)]


def nilai(rows: list[dict], metric: str = "Qty", **filters) -> float:
    """[Nilai]: one switch for Qty / Revenue / DPP."""
    col = METRIC_COLUMN.get(metric, "Qty")
    return sum(r[col] for r in select(rows, **filters))


def jumlah_bulan(rows: list[dict], **filters) -> int:
    """[Jumlah Bulan]: months with data, ignoring the product filter
    (ALLSELECTED(Dim_Produk)), so all products share one denominator."""
    filters = {k: v for k, v in filters.items() if k != "Produk"}
    return len({r["Bulan Key"] for r in select(rows, **filters)})


def avg_per_month(rows: list[dict], metric: str = "Qty", **filters) -> float | None:
    months = jumlah_bulan(rows, **filters)
    return nilai(rows, metric, **filters) / months if months else None


def by_product(rows: list[dict], metric: str = "Qty", key: str = "Produk", **filters) -> dict:
    out: dict = defaultdict(float)
    col = METRIC_COLUMN.get(metric, "Qty")
    for r in select(rows, **filters):
        out[r[key]] += r[col]
    return dict(out)


def rank_skip(values: dict) -> dict:
    """RANKX(..., DESC, Skip): ties share a rank, the next rank is skipped.
    Blank (None / 0 rows) get no rank."""
    vals = {k: v for k, v in values.items() if v}
    return {k: 1 + sum(1 for o in vals.values() if o > v) for k, v in vals.items()}


def top_n(values: dict, n: int = 10) -> dict:
    """[Nilai Top 10]: keep the value only when rank <= n (ties may give more than n)."""
    ranks = rank_skip(values)
    return {k: values[k] for k, r in sorted(ranks.items(), key=lambda x: x[1]) if r <= n}


# --------------------------------------------------------------------------
# Return rate (from Fact_Status, by ORDER month)
# --------------------------------------------------------------------------
def order_counts(status_rows: list[dict], **filters) -> tuple[int, int]:
    delivered = returned = 0
    for r in select(status_rows, **filters):
        if r["Status"] == "Delivered":
            delivered += r["Jumlah_Order"]
        elif r["Status"] == "Returned":
            returned += r["Jumlah_Order"]
    return delivered, returned


def return_rate(status_rows: list[dict], **filters) -> float | None:
    d, ret = order_counts(status_rows, **filters)
    return ret / (d + ret) if d + ret else None


def rr_valid(status_rows: list[dict], **filters) -> float | None:
    """[RR Valid]: blank when fewer than 100 finished orders."""
    d, ret = order_counts(status_rows, **filters)
    if d + ret < MIN_ORDERS_FOR_RR:
        return None
    return ret / (d + ret)


def rr_top10(status_rows: list[dict], products: list[str], **filters) -> dict:
    vals = {p: rr_valid(status_rows, Produk=p, **filters) for p in products}
    return top_n({p: v for p, v in vals.items() if v is not None}, 10)


# --------------------------------------------------------------------------
# Heatmap colours (conditional formatting by measure)
# --------------------------------------------------------------------------
def heatmap_bg(value: float | None, max_value: float | None) -> str | None:
    if not value or not max_value:
        return None
    r = value / max_value
    if r >= 0.8:
        return "#1F5A2E"
    if r >= 0.6:
        return "#3D8A44"
    if r >= 0.4:
        return "#A6CF8B"
    if r >= 0.2:
        return "#E3F1D8"
    return "#F6FBF2"


def heatmap_font(value: float | None, max_value: float | None) -> str:
    if value and max_value and value / max_value >= 0.6:
        return "#FFFFFF"
    return "#1B1B1B"


def rr_heat_bg(rate: float | None) -> str | None:
    if rate is None:
        return None
    if rate >= 0.35:
        return "#B03A2E"
    if rate >= 0.25:
        return "#E6786B"
    if rate >= 0.15:
        return "#F5B7B1"
    return "#FDF2F1"


def revenue_teks(revenue: float) -> str:
    """[Revenue Teks]: 'Rp 12,34 miliar' (Indonesian decimal comma)."""
    return "Rp " + f"{revenue / 1e9:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".") + " miliar"
