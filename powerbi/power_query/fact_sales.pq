// Fact_Sales (dashboard 1). Server and database are parameters, never hard-coded.
let
    Source = Sql.Database(SqlServer, SqlDatabase, [Query = SalesQuery]),   // SalesQuery = sql/sqlserver/02_fact_sales.sql
    #"Changed Type" = Table.TransformColumnTypes(Source, {{"Tanggal", type date}})
in
    #"Changed Type"
