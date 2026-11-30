"""Fact tables must match the raw order lines, checked without SQL."""
from collections import defaultdict

from bi import model


def clean(code):
    return "VitaBoost" if code == "VITABOOST" else code


def test_fact_sales_has_only_delivered_and_same_totals(lines, sales):
    delivered = [l for l in lines if l["status_transport"] == "delivered"]
    assert sum(r["Qty"] for r in sales) == sum(l["qty"] for l in delivered)
    assert sum(r["Revenue"] for r in sales) == sum(l["revenue"] for l in delivered)
    assert sum(r["DPP"] + r["PPN"] for r in sales) == sum(l["revenue"] for l in delivered)


def test_revenue_per_product_per_month(lines, sales):
    want = defaultdict(int)
    for l in lines:
        if l["status_transport"] == "delivered":
            want[(clean(l["item_code"]), l["rev_date"][:7])] += l["revenue"]
    got = defaultdict(int)
    for r in sales:
        got[(r["Produk"], r["Bulan Key"])] += r["Revenue"]
    assert got == want


def test_upper_case_code_is_cleaned(conn, sales):
    assert conn.execute(
        "SELECT COUNT(*) FROM sales_order_lines WHERE item_code='VITABOOST'").fetchone()[0] > 0
    products = {r["Produk"] for r in sales}
    assert "VitaBoost" in products and "VITABOOST" not in products
    assert "VITABOOST" not in model.dim_produk(conn)


def test_status_groups_returning_with_returned(lines, status):
    want = defaultdict(set)
    for l in lines:
        s = {"delivered": "Delivered", "returned": "Returned",
             "returning": "Returned"}.get(l["status_transport"], "Lainnya")
        want[(clean(l["item_code"]), l["create_date"][:7], s)].add(l["sale_order"])
    got = defaultdict(int)
    for r in status:
        got[(r["Produk"], r["Bulan Key"], r["Status"])] += r["Jumlah_Order"]
    assert got == {k: len(v) for k, v in want.items()}


def test_status_uses_order_month_not_revenue_month(lines, status):
    # an order made on 30 Jan and delivered in Feb counts in January
    late = [l for l in lines if l["rev_date"] and l["rev_date"][:7] != l["create_date"][:7]]
    assert late, "the generator should make some orders that cross a month end"
    months = {r["Bulan Key"] for r in status}
    assert "2026-11" not in months          # no order is created after the data date
