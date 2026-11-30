// Dim_Date: Indonesian month names, month key for sorting, week label.
let
    StartDate = #date(2025, 1, 1),
    EndDate   = #date(Date.Year(DateTime.LocalNow()), 12, 31),
    Dates = List.Dates(StartDate, Duration.Days(EndDate - StartDate) + 1, #duration(1, 0, 0, 0)),
    T0 = Table.FromList(Dates, Splitter.SplitByNothing(), {"Date"}),
    T1 = Table.TransformColumnTypes(T0, {{"Date", type date}}),
    T2 = Table.AddColumn(T1, "Tahun", each Date.Year([Date]), Int64.Type),
    T3 = Table.AddColumn(T2, "Bulan_No", each Date.Month([Date]), Int64.Type),
    T4 = Table.AddColumn(T3, "Bulan", each {"Januari","Februari","Maret","April","Mei","Juni","Juli",
                                            "Agustus","September","Oktober","November","Desember"}{[Bulan_No] - 1}, type text),
    T5 = Table.AddColumn(T4, "Bulan Key", each [Tahun] * 100 + [Bulan_No], Int64.Type),
    T6 = Table.AddColumn(T5, "Bulan Tahun", each Text.Start([Bulan], 3) & " " & Text.From([Tahun]), type text),
    T7 = Table.AddColumn(T6, "Minggu Key", each [Tahun] * 100 + Date.WeekOfYear([Date], Day.Monday), Int64.Type),
    T8 = Table.AddColumn(T7, "Minggu", each "W" & Text.PadStart(Text.From(Date.WeekOfYear([Date], Day.Monday)), 2, "0")
                                            & " " & Text.From([Tahun]), type text)
in
    T8
