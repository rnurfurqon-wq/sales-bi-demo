-- Source table in the operational database (SQL Server).
-- One row per sales order line. Column names are simplified for the demo.
CREATE TABLE dbo.sales_order_lines (
    sale_order      VARCHAR(30)    NOT NULL,   -- one order can have many lines
    entity          VARCHAR(20)    NOT NULL,   -- company in the group
    create_date     DATE           NOT NULL,   -- when the order was made
    rev_date        DATE           NULL,       -- when revenue is recognised (delivered)
    item_code       VARCHAR(40)    NOT NULL,   -- item name from the accounting system
    region          VARCHAR(40)    NULL,
    province        VARCHAR(60)    NULL,
    channel_group   VARCHAR(40)    NULL,       -- marketplace, social commerce, ...
    pay_method      VARCHAR(20)    NULL,       -- COD, transfer, e-wallet
    status_transport VARCHAR(20)   NOT NULL,   -- delivered / returned / returning / on_process
    qty             INT            NOT NULL,
    revenue         DECIMAL(18,2)  NOT NULL,   -- incl. VAT
    rev_final       DECIMAL(18,2)  NOT NULL,   -- DPP (tax base)
    vat_final       DECIMAL(18,2)  NOT NULL
);
