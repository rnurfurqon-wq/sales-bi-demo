"""Run the whole demo: make fictional data, build the tables, print the results.

    python run_demo.py

Output goes to out/ (CSV files for Power BI + preview.html).
"""
from __future__ import annotations

import csv
from pathlib import Path

from bi import consolidate as c
from bi import generate, measures as m, model, preview

OUT = Path(__file__).parent / "out"


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    OUT.mkdir(exist_ok=True)

    # ---- Dashboard 1: B2C sales from the "SQL" source --------------------
    lines = generate.make_order_lines()
    conn = generate.load_sqlite(lines, OUT / "sales_demo.db")
    sales = model.fact_sales(conn)
    status = model.fact_status(conn)
    products = model.dim_produk(conn)
    write_csv(OUT / "fact_sales.csv", sales)
    write_csv(OUT / "fact_status.csv", status)

    print("=== Dashboard 1: Sales ===")
    print(f"order lines in source : {len(lines):,}")
    print(f"Fact_Sales rows       : {len(sales):,}  (pre-aggregated)")
    print(f"revenue delivered     : {m.revenue_teks(m.nilai(sales, 'Revenue'))}")
    print(f"months in 2026        : {m.jumlah_bulan(sales, Tahun='2026')} (data until Oct)")
    print("Top 5 products by Qty, 2026:")
    top = m.top_n(m.by_product(sales, 'Qty', Tahun='2026'), 5)
    for p, v in top.items():
        avg = m.avg_per_month(sales, 'Qty', Produk=p, Tahun='2026')
        print(f"  {p:<13} {v:>7,.0f}  avg/month {avg:>6,.0f}")
    print("Return rate (only products with >= 100 orders):")
    for p, v in m.rr_top10(status, products).items():
        print(f"  {p:<13} {v:6.1%}")
    d, r = m.order_counts(status, Produk="SampleKit")
    print(f"  SampleKit     hidden ({d + r} orders < 100)")

    # ---- Dashboard 2: intercompany sales from Excel ----------------------
    xdir = OUT / "interco_excel"
    generate.make_interco_excel(xdir)
    fact = c.consolidate(xdir)
    write_csv(OUT / "interco_fact_sales.csv", fact)
    print("\n=== Dashboard 2: Intercompany ===")
    print(f"Excel files           : {len(list(xdir.glob('*.xlsx')))}")
    print(f"invoice lines         : {len(fact):,}")
    print(f"sales orders (SO)     : {c.jumlah_so(fact)}")
    print(f"DPP total             : {m.revenue_teks(m.nilai(fact, 'DPP'))}")
    for r in c.unmapped_items(fact):
        print(f"  UNMAPPED item '{r['Item_Raw']}' -> {r['Sumber_File']} / "
              f"{r['Sumber_Sheet']} / row {r['Baris_Excel']}")

    (OUT / "preview.html").write_text(preview.page(sales, status, products), encoding="utf-8")
    print(f"\npreview: {OUT / 'preview.html'}")


if __name__ == "__main__":
    main()
