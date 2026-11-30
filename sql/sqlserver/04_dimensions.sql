-- Small dimension tables, one per filter. One slicer then filters BOTH fact
-- tables (Fact_Sales and Fact_Status) on every page.
SELECT DISTINCT entity        AS Entity  FROM dbo.sales_order_lines WHERE entity IS NOT NULL AND LTRIM(RTRIM(entity)) <> '';
SELECT DISTINCT region        AS Region  FROM dbo.sales_order_lines WHERE region IS NOT NULL AND LTRIM(RTRIM(region)) <> '';
SELECT DISTINCT channel_group AS Channel FROM dbo.sales_order_lines WHERE channel_group IS NOT NULL AND LTRIM(RTRIM(channel_group)) <> '';
SELECT DISTINCT CASE WHEN item_code = 'VITABOOST' THEN 'VitaBoost' ELSE item_code END AS Produk
FROM dbo.sales_order_lines;
