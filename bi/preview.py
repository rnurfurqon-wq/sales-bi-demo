"""A small static HTML preview of the main pages (no Power BI needed)."""
from __future__ import annotations

import html

from . import measures as m


def _fmt(v) -> str:
    if v is None:
        return ""
    if isinstance(v, float) and v < 1:
        return f"{v:.1%}".replace(".", ",")
    return f"{v:,.0f}".replace(",", ".")


def _table(title: str, cols: list[str], rows: list[list], styles: list[list] | None = None) -> str:
    h = [f"<h2>{html.escape(title)}</h2><table><tr>"]
    h += [f"<th>{html.escape(c)}</th>" for c in cols]
    h.append("</tr>")
    for i, row in enumerate(rows):
        h.append("<tr>")
        for j, v in enumerate(row):
            st = styles[i][j] if styles else ""
            h.append(f'<td style="{st}">{html.escape(_fmt(v) if not isinstance(v, str) else v)}</td>')
        h.append("</tr>")
    h.append("</table>")
    return "".join(h)


def summary_heatmap(sales: list[dict], metric: str = "Qty", year: str = "2026") -> str:
    rows = m.select(sales, Tahun=year)
    months = sorted({r["Bulan Key"] for r in rows})
    prods = sorted(m.by_product(rows, metric).items(), key=lambda x: -x[1])
    cell = {}
    for r in rows:
        k = (r["Produk"], r["Bulan Key"])
        cell[k] = cell.get(k, 0) + r[m.METRIC_COLUMN[metric]]
    mx = max(cell.values())
    ranks = m.rank_skip(dict(prods))
    n_month = m.jumlah_bulan(rows)
    body, styles = [], []
    for p, total in prods:
        vals = [cell.get((p, mo)) for mo in months]
        body.append([str(ranks[p]), p, *vals, total, total / n_month])
        styles.append(["", ""] + [
            f"background:{m.heatmap_bg(v, mx) or '#fff'};color:{m.heatmap_font(v, mx)}" for v in vals
        ] + ["font-weight:600", ""])
    return _table(f"Summary | Semua Entitas | {metric} | {year}",
                  ["Rank", "Produk", *months, "Total", "Avg/Month"], body, styles)


def return_rate_table(status: list[dict], products: list[str]) -> str:
    body, styles = [], []
    for p in products:
        d, r = m.order_counts(status, Produk=p)
        rr = m.rr_valid(status, Produk=p)
        body.append([p, d, r, rr if rr is not None else "(< 100 order)"])
        styles.append(["", "", "", f"background:{m.rr_heat_bg(rr) or '#fff'}"])
    return _table("Return Rate (min. 100 order)", ["Produk", "Delivered", "Returned", "Return Rate"],
                  body, styles)


def top_provinces(sales: list[dict], metric: str = "Revenue") -> str:
    top = m.top_n(m.by_product(sales, metric, key="Provinsi"), 10)
    return _table(f"Top 10 Provinsi | {metric}", ["Provinsi", metric],
                  [[k, v] for k, v in top.items()])


def page(sales: list[dict], status: list[dict], products: list[str]) -> str:
    css = ("body{font-family:Segoe UI,Arial,sans-serif;margin:24px;color:#1b1b1b}"
           "table{border-collapse:collapse;font-size:12px;margin-bottom:24px}"
           "th{background:#1F5A2E;color:#fff;padding:4px 6px}"
           "td{border:1px solid #e5e5e5;padding:3px 6px;text-align:right}"
           "td:nth-child(2),td:first-child{text-align:left}")
    total = m.nilai(sales, "Revenue")
    return (f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>Sales BI demo</title>"
            f"<style>{css}</style></head><body><h1>Sales BI demo (fictional data)</h1>"
            f"<p>Total revenue delivered: <b>{m.revenue_teks(total)}</b></p>"
            + summary_heatmap(sales) + top_provinces(sales) + return_rate_table(status, products)
            + "</body></html>")
