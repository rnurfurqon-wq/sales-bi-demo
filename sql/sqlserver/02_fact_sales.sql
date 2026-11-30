-- Fact_Sales: delivered orders only, by revenue date.
-- Pre-aggregated in SQL so Power BI imports thousands of rows, not millions.
-- Item codes are cleaned here once (one item was stored in upper case in
-- the source), so every page uses the same product name.
SELECT
    r.entity                                        AS Entity,
    r.rev_date                                      AS Tanggal,
    CASE WHEN r.item_code = 'VITABOOST' THEN 'VitaBoost'
         ELSE r.item_code END                       AS Produk,
    r.region                                        AS Region,
    r.province                                      AS Provinsi,
    r.channel_group                                 AS Channel,
    r.pay_method                                    AS Metode_Bayar,
    COUNT(DISTINCT r.sale_order)                    AS Jumlah_Order,
    SUM(r.qty)                                      AS Qty,
    SUM(r.revenue)                                  AS Revenue,
    SUM(r.rev_final)                                AS DPP,
    SUM(r.vat_final)                                AS PPN
FROM dbo.sales_order_lines r
WHERE r.status_transport = 'delivered'
  AND r.rev_date IS NOT NULL
GROUP BY r.entity, r.rev_date,
         CASE WHEN r.item_code = 'VITABOOST' THEN 'VitaBoost' ELSE r.item_code END,
         r.region, r.province, r.channel_group, r.pay_method;
