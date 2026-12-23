// Home > Transform data > New Source > Blank Query > Advanced Editor. Name the query: Sales
// Change FilePath to the location of clean_sales.csv on your computer.
let
    FilePath = "C:\retail-sales-analysis\data\clean_sales.csv",
    Source = Csv.Document(File.Contents(FilePath), [Delimiter=",", Encoding=65001]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"order_id", type text}, {"order_date", type date}, {"customer_id", type text},
        {"region", type text}, {"city", type text}, {"category", type text}, {"product", type text},
        {"quantity", Int64.Type}, {"unit_price", type number}, {"discount", type number},
        {"unit_cost", type number}, {"sales", type number}, {"cost", type number},
        {"profit", type number}}, "en-US")
in
    Typed
