from bi import measures as m


def test_metric_switch(sales):
    assert m.nilai(sales, "Qty") == sum(r["Qty"] for r in sales)
    assert m.nilai(sales, "Revenue") == sum(r["Revenue"] for r in sales)
    assert m.nilai(sales, "DPP") == sum(r["DPP"] for r in sales)
    assert m.nilai(sales, "unknown") == m.nilai(sales, "Qty")   # default is Qty


def test_months_count_only_months_with_data(sales):
    assert m.jumlah_bulan(sales) == 22                 # Jan 2025 .. Oct 2026
    assert m.jumlah_bulan(sales, Tahun="2026") == 10   # not 12
    # product filter is ignored: a product launched in Oct 2025 is divided
    # by the same months as the others, so the table is fair to compare
    assert m.jumlah_bulan(sales, Produk="ProBiota") == 22


def test_avg_per_month(sales):
    total = m.nilai(sales, "Qty", Produk="FiberMax", Tahun="2026")
    assert m.avg_per_month(sales, "Qty", Produk="FiberMax", Tahun="2026") == total / 10


def test_rank_with_ties_skips():
    vals = {"A": 50, "B": 80, "C": 80, "D": 10, "E": 0}
    assert m.rank_skip(vals) == {"B": 1, "C": 1, "A": 3, "D": 4}   # E is blank


def test_top_n_keeps_ties():
    vals = {f"P{i}": 100 - i for i in range(12)}
    vals["X"] = vals["P9"]            # tie at place 10
    top = m.top_n(vals, 10)
    assert len(top) == 11 and "X" in top and "P10" not in top


def test_return_rate_matches_raw(lines, status):
    orders = {}
    for l in lines:
        if l["item_code"] == "SlimTea":
            orders[l["sale_order"]] = l["status_transport"]
    d = sum(1 for s in orders.values() if s == "delivered")
    r = sum(1 for s in orders.values() if s in ("returned", "returning"))
    assert m.return_rate(status, Produk="SlimTea") == r / (d + r)


def test_small_product_has_no_return_rate(status):
    d, r = m.order_counts(status, Produk="SampleKit")
    assert 0 < d + r < 100
    assert m.return_rate(status, Produk="SampleKit") > 0.3     # looks scary...
    assert m.rr_valid(status, Produk="SampleKit") is None      # ...but is hidden


def test_rr_top10_excludes_small_products(status, conn):
    from bi import model
    top = m.rr_top10(status, model.dim_produk(conn))
    assert "SampleKit" not in top
    assert len(top) == 10
    assert list(top)[0] == "LiverDetox"    # the product with the highest planted return chance


def test_heatmap_bands():
    assert m.heatmap_bg(80, 100) == "#1F5A2E"
    assert m.heatmap_bg(79, 100) == "#3D8A44"
    assert m.heatmap_bg(40, 100) == "#A6CF8B"
    assert m.heatmap_bg(20, 100) == "#E3F1D8"
    assert m.heatmap_bg(1, 100) == "#F6FBF2"
    assert m.heatmap_bg(None, 100) is None
    assert m.heatmap_font(60, 100) == "#FFFFFF"
    assert m.heatmap_font(59, 100) == "#1B1B1B"


def test_rr_heat_bands():
    assert m.rr_heat_bg(0.35) == "#B03A2E"
    assert m.rr_heat_bg(0.25) == "#E6786B"
    assert m.rr_heat_bg(0.15) == "#F5B7B1"
    assert m.rr_heat_bg(0.05) == "#FDF2F1"
    assert m.rr_heat_bg(None) is None


def test_revenue_text_indonesian_format():
    assert m.revenue_teks(12_345_678_901) == "Rp 12,35 miliar"
    assert m.revenue_teks(1_234_500_000_000) == "Rp 1.234,50 miliar"
