"""Build the Power BI tables from the source table (SQLite version).

The SQL Server queries are in sql/sqlserver/. These are the same queries
written for SQLite, so the logic can be tested without a server.
"""
from __future__ import annotations

import sqlite3

CLEAN_PRODUCT = "CASE WHEN item_code = 'VITABOOST' THEN 'VitaBoost' ELSE item_code END"

FACT_SALES_SQL = f"""
SELECT entity AS Entity, rev_date AS Tanggal, {CLEAN_PRODUCT} AS Produk,
       region AS Region, province AS Provinsi, channel_group AS Channel,
       pay_method AS Metode_Bayar,
       COUNT(DISTINCT sale_order) AS Jumlah_Order,
       SUM(qty) AS Qty, SUM(revenue) AS Revenue,
       SUM(rev_final) AS DPP, SUM(vat_final) AS PPN
FROM sales_order_lines
WHERE status_transport = 'delivered' AND rev_date IS NOT NULL
GROUP BY entity, rev_date, {CLEAN_PRODUCT}, region, province, channel_group, pay_method
"""

STATUS_CASE = """CASE WHEN status_transport = 'delivered' THEN 'Delivered'
     WHEN status_transport IN ('returned', 'returning') THEN 'Returned'
     ELSE 'Lainnya' END"""

FACT_STATUS_SQL = f"""
SELECT entity AS Entity, strftime('%Y-%m-01', create_date) AS Bulan_Order,
       {CLEAN_PRODUCT} AS Produk, region AS Region, channel_group AS Channel,
       {STATUS_CASE} AS Status,
       COUNT(DISTINCT sale_order) AS Jumlah_Order,
       SUM(qty) AS Qty, SUM(revenue) AS Revenue
FROM sales_order_lines
WHERE create_date IS NOT NULL
GROUP BY entity, strftime('%Y-%m-01', create_date), {CLEAN_PRODUCT},
         region, channel_group, {STATUS_CASE}
"""


def _rows(conn: sqlite3.Connection, sql: str) -> list[dict]:
    cur = conn.execute(sql)
    cols = [c[0] for c in cur.description]
    return [dict(zip(cols, r)) for r in cur.fetchall()]


def fact_sales(conn: sqlite3.Connection) -> list[dict]:
    rows = _rows(conn, FACT_SALES_SQL)
    for r in rows:   # helper columns that Dim_Date gives in Power BI
        r["Bulan Key"] = r["Tanggal"][:7]
    return rows


def fact_status(conn: sqlite3.Connection) -> list[dict]:
    rows = _rows(conn, FACT_STATUS_SQL)
    for r in rows:
        r["Bulan Key"] = r["Bulan_Order"][:7]
    return rows


def dim_produk(conn: sqlite3.Connection) -> list[str]:
    return [r[0] for r in conn.execute(
        f"SELECT DISTINCT {CLEAN_PRODUCT} FROM sales_order_lines ORDER BY 1")]
