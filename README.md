# Sales BI demo

[![tests](https://github.com/rnurfurqon-wq/sales-bi-demo/actions/workflows/tests.yml/badge.svg)](https://github.com/rnurfurqon-wq/sales-bi-demo/actions/workflows/tests.yml)

A demo of two Power BI sales dashboards that I built at work:

1. **Sales dashboard (B2C)**: data from SQL Server. Sales by product, month, week, region, channel and payment method, plus return rate.
2. **Intercompany sales dashboard**: data from many messy Excel files, combined into one clean table.

> The real `.pbip` files and the real data stay private.
> This repo has the **same logic** (SQL, DAX, Power Query) with **fictional data**:
> made-up products, companies, entities and numbers. No real client, brand, sales person or figure is here.

## What problem it solves

Before the dashboards, sales numbers came from manual Excel recaps. Each team counted a bit differently, and nobody could say where a number came from.

The dashboards give one source of truth:

- one star schema, so one slicer filters every page
- one **metric switch** (Qty / Revenue / DPP) for all visuals
- **dynamic titles**, so a screenshot always says which entity, metric, month and year it shows
- a **return rate** that is only shown when there are enough orders (min. 100)
- every intercompany number can be traced back to **file, sheet and row** in Excel

## The 9 pages

| Dashboard | Page | Question it answers |
|---|---|---|
| Sales | Summary | Which products sell, month by month? Rank, top 10, average per month |
| Sales | Per Minggu | Same, week by week (to see promo effects) |
| Sales | Per Wilayah | Which regions and provinces buy what? Top 10 provinces |
| Sales | Channel & Bayar | Which channel (marketplace, telesales, ...) and payment (COD, transfer, e-wallet)? |
| Sales | Return Rate | Which products come back, by order month? |
| Sales | Data Export | Flat table for other teams |
| Intercompany | Summary | What did each sister company buy, month by month? |
| Intercompany | Detail SO | Product x sales order heatmap, latest unit price, number of SOs |
| Intercompany | Data Export | Flat table with source file, sheet and row |

Model diagram and details: [powerbi/model.md](powerbi/model.md)

## What is in this repo

```
sql/sqlserver/          SQL that feeds Power BI (fact + dimension tables)
powerbi/
  measures_sales.dax    DAX measures, dashboard 1
  measures_interco.dax  DAX measures, dashboard 2
  power_query/          Power Query (M) with parameters, no hard-coded server or path
  theme_sales_green.json
  model.md              star schema + page list
bi/                     the same logic in Python, so it can be tested
  generate.py           fictional orders + messy Excel files
  model.py              fact tables (SQLite version of the SQL)
  measures.py           the DAX measures in Python
  consolidate.py        many Excel files -> one fact table
  preview.py            small HTML preview of the main pages
tests/                  22 tests
run_demo.py
```

## Run it

```bash
pip install -r requirements.txt
python run_demo.py
pytest -q
```

`run_demo.py` makes the data, builds the tables and writes `out/` (CSV files you can load into Power BI, and `out/preview.html`). Part of the output:

```
=== Dashboard 1: Sales ===
order lines in source : 18,244
revenue delivered     : Rp 4,19 miliar
months in 2026        : 10 (data until Oct)
Return rate (only products with >= 100 orders):
  LiverDetox     29.1%
  SlimTea        23.2%
  ...
  SampleKit     hidden (39 orders < 100)

=== Dashboard 2: Intercompany ===
invoice lines         : 324
  UNMAPPED item 'TRIAL ITEM X-01' -> Interco_Sales_2025.xlsx / Jun 25 / row 19
```

## Design choices

- **Pre-aggregate in SQL.** Power BI imports grouped rows, not every order line. The model stays small and fast.
- **Return rate by order month, not revenue month.** A return in March for an order from February belongs to February.
- **"Returning" counts as returned.** The parcel is already on its way back.
- **Min. 100 orders for return rate.** A product with 2 orders and 1 return would show 50% and scare people for no reason.
- **Average per month = total / months with data.** For 2026 (data until October) it divides by 10, not 12. All products use the same number of months, so they can be compared.
- **Rank with ties.** Two products with the same value get the same rank (RANKX ... Skip), so a "top 10" can show 11 rows.
- **Clean names once, at the source.** One product code is stored in upper case in the source system. It is fixed in SQL, so every page shows the same name.
- **Mapping table for raw item names.** Admins type the same product in different ways. A mapping table (`Dim_Produk`) fixes this. A new unknown name is flagged with its file, sheet and row, so you fix the mapping, not the data.
- **Parameters in Power Query.** Server, database and file path are parameters, not hard-coded.

## What the tests check

- fact tables give the same totals as the raw order lines (checked without SQL)
- the upper-case product code is cleaned
- status uses the order month, and "returning" goes with "returned"
- months count, average per month, rank with ties, top 10 with ties
- return rate matches a count from raw data, and is hidden under 100 orders
- heatmap colour bands at each boundary
- every Excel invoice line is read once; title rows and TOTAL rows are skipped
- every row points to the right Excel cell (the test opens the file and checks)
- unknown item names are flagged with their location

## Tools

Power BI (DAX, Power Query, PBIP), SQL Server, Excel. Python 3.12 + openpyxl + pytest for the demo and tests.
