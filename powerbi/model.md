# Power BI model

## Dashboard 1 — Sales (from SQL Server)

Star schema. One slicer filters both fact tables on every page.

```mermaid
erDiagram
    Dim_Date    ||--o{ Fact_Sales  : "Date = Tanggal"
    Dim_Date    ||--o{ Fact_Status : "Date = Bulan_Order"
    Dim_Produk  ||--o{ Fact_Sales  : Produk
    Dim_Produk  ||--o{ Fact_Status : Produk
    Dim_Region  ||--o{ Fact_Sales  : Region
    Dim_Region  ||--o{ Fact_Status : Region
    Dim_Channel ||--o{ Fact_Sales  : Channel
    Dim_Channel ||--o{ Fact_Status : Channel
    Dim_Entity  ||--o{ Fact_Sales  : Entity
    Dim_Entity  ||--o{ Fact_Status : Entity
```

`Metrik` is a disconnected table (Qty / Revenue / DPP) used by the metric switch.

| Page | Business question |
|---|---|
| Summary | Which products sell, month by month? Top 10, average per month, rank |
| Per Minggu | Same, week by week (spot promo effects) |
| Per Wilayah | Which regions and provinces buy which products? Top 10 provinces |
| Channel & Bayar | Which sales channel and payment method (COD, transfer, e-wallet)? |
| Return Rate | Which products come back, by order month? (min. 100 orders) |
| Data Export | Flat table for other teams |

## Dashboard 2 — Intercompany sales (from Excel)

`Fact_Sales` (consolidated from many Excel files) → `Dim_Produk` (raw item name → clean product name) and `Dim_Customer` (customer → customer group).

| Page | Business question |
|---|---|
| Summary | What did each sister company buy, month by month? |
| Detail SO | Product × sales order heatmap, latest unit price, number of SOs |
| Data Export | Flat table with source file, sheet and row for every number |
