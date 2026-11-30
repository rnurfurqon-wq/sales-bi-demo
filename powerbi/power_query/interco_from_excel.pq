// Dashboard 2: the consolidated Excel file made by bi/consolidate.py.
// The file path is a parameter, so the report does not depend on one laptop.
let
    Source = Excel.Workbook(File.Contents(IntercoFile), null, true),
    Fact = Source{[Item = "Fact_Sales", Kind = "Table"]}[Data],
    Typed = Table.TransformColumnTypes(Fact, {
        {"Tahun", Int64.Type}, {"Bulan_No", Int64.Type}, {"Periode", type date}, {"Invoice_Date", type date},
        {"Customer", type text}, {"PO", type text}, {"SO_Label", type text}, {"Item_Raw", type text},
        {"Produk", type text}, {"Qty", Int64.Type}, {"Unit_Price", type number}, {"DPP", type number},
        {"Sumber_File", type text}, {"Sumber_Sheet", type text}, {"Baris_Excel", Int64.Type}})
in
    Typed
