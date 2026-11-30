-- Fact_Status: every order by the MONTH IT WAS CREATED, with its final status.
-- Return rate must use the order month, not the revenue month: a return that
-- happens in March for an order from February belongs to February.
SELECT
    r.entity                                                   AS Entity,
    DATEFROMPARTS(YEAR(r.create_date), MONTH(r.create_date), 1) AS Bulan_Order,
    CASE WHEN r.item_code = 'VITABOOST' THEN 'VitaBoost'
         ELSE r.item_code END                                  AS Produk,
    r.region                                                   AS Region,
    r.channel_group                                            AS Channel,
    CASE WHEN r.status_transport = 'delivered'                THEN 'Delivered'
         WHEN r.status_transport IN ('returned', 'returning') THEN 'Returned'
         ELSE 'Lainnya' END                                    AS Status,
    COUNT(DISTINCT r.sale_order)                               AS Jumlah_Order,
    SUM(r.qty)                                                 AS Qty,
    SUM(r.revenue)                                             AS Revenue
FROM dbo.sales_order_lines r
WHERE r.create_date IS NOT NULL
GROUP BY r.entity,
         DATEFROMPARTS(YEAR(r.create_date), MONTH(r.create_date), 1),
         CASE WHEN r.item_code = 'VITABOOST' THEN 'VitaBoost' ELSE r.item_code END,
         r.region, r.channel_group,
         CASE WHEN r.status_transport = 'delivered' THEN 'Delivered'
              WHEN r.status_transport IN ('returned', 'returning') THEN 'Returned'
              ELSE 'Lainnya' END;
