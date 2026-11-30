from openpyxl import load_workbook

from bi import consolidate as c


def test_every_invoice_line_is_read_once(interco):
    folder, truth = interco
    rows = c.consolidate(folder)
    assert len(rows) == len(truth)
    assert sum(r["Gross_Amount"] for r in rows) == sum(t["gross"] for t in truth)
    # title rows and TOTAL rows are not data
    assert all(r["Customer"] != "TOTAL" for r in rows)


def test_every_row_traces_back_to_its_cell(interco):
    folder, truth = interco
    rows = c.consolidate(folder)
    got = {(r["Sumber_File"], r["Sumber_Sheet"], r["Baris_Excel"]) for r in rows}
    assert got == {(t["file"], t["sheet"], t["row"]) for t in truth}
    # open the file and check a few rows really hold that number
    for r in rows[::40]:
        ws = load_workbook(folder / r["Sumber_File"])[r["Sumber_Sheet"]]
        assert ws.cell(r["Baris_Excel"], 10).value == r["Gross_Amount"]


def test_raw_item_names_map_to_one_product(interco):
    folder, truth = interco
    rows = c.consolidate(folder)
    by_cell = {(t["file"], t["sheet"], t["row"]): t for t in truth}
    for r in rows:
        t = by_cell[(r["Sumber_File"], r["Sumber_Sheet"], r["Baris_Excel"])]
        assert r["Produk"] == (t["produk"] or c.UNMAPPED)
    raws = {r["Item_Raw"] for r in rows if r["Produk"] == "VitaBoost"}
    assert len(raws) > 1          # typed in different ways, one product
    assert c.map_item("  vita   boost 30S ") == "VitaBoost"


def test_unmapped_item_is_flagged_with_location(interco):
    folder, _ = interco
    bad = c.unmapped_items(c.consolidate(folder))
    assert len(bad) == 1
    assert bad[0]["Item_Raw"] == "TRIAL ITEM X-01"
    assert (bad[0]["Sumber_File"], bad[0]["Sumber_Sheet"]) == ("Interco_Sales_2025.xlsx", "Jun 25")


def test_dpp_and_customer_group(interco):
    folder, _ = interco
    for r in c.consolidate(folder):
        assert r["DPP"] == r["Gross_Amount"] - r["Discount"]
        assert r["Grup_Customer"] in {"Grup Retail", "Grup Klinik", "Grup Apotek"}


def test_latest_unit_price_and_so_count(interco):
    folder, truth = interco
    rows = c.consolidate(folder)
    assert c.harga_satuan(rows, "VitaBoost") == 125_000       # 2026 price
    assert c.harga_satuan(rows, "Unknown") is None
    assert c.jumlah_so(rows) == len({(t["customer"], t["po"]) for t in truth})
