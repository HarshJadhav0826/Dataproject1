"""Build the Excel workbook: Dashboard (live formulas + charts), Data and Notes."""
from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.table import Table, TableStyleInfo

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data" / "clean_sales.csv", parse_dates=["order_date"])
wb = Workbook(); dash = wb.active; dash.title = "Dashboard"
data = wb.create_sheet("Data"); notes = wb.create_sheet("Notes")
n = len(df) + 1
data.append(list(df.columns))
for i, r in enumerate(df.itertuples(index=False), start=2):
    v = list(r); v[1] = v[1].to_pydatetime().date()
    v[11] = f"=ROUND(H{i}*I{i}*(1-J{i}),2)"; v[12] = f"=ROUND(H{i}*K{i},2)"; v[13] = f"=L{i}-M{i}"
    data.append(v)
    data.cell(i,2).number_format = "yyyy-mm-dd"; data.cell(i,10).number_format = "0%"
    for c in (9,11,12,13,14): data.cell(i,c).number_format = "#,##0;(#,##0);-"
t = Table(displayName="SalesData", ref=f"A1:N{n}")
t.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
data.add_table(t); data.freeze_panes = "A2"
for c in "ABCDEFGHIJKLMN": data.column_dimensions[c].width = 15

rng = lambda c: f"Data!${c}$2:${c}${n}"
head_fill = PatternFill("solid", fgColor="1F4E78")
def header(row, values):
    for j, v in enumerate(values, 1):
        c = dash.cell(row, j, v); c.fill = head_fill; c.font = Font(name="Arial", bold=True, color="FFFFFF")
def put(row, col, value, fmt="#,##0;(#,##0);-"):
    c = dash.cell(row, col, value); c.number_format = fmt; c.font = Font(name="Arial")

dash["A1"] = "Retail Sales Dashboard 2024-2025 (INR, synthetic data)"
dash["A1"].font = Font(name="Arial", bold=True, size=16)
header(3, ["KPI", "Value"])
kpis = [("Total sales", f"=SUM({rng('L')})", "#,##0"), ("Total profit", f"=SUM({rng('N')})", "#,##0"),
        ("Profit margin", "=IF(B4=0,0,B5/B4)", "0.0%"), ("Orders", f"=COUNTA({rng('A')})", "#,##0"),
        ("Average order value", "=IF(B7=0,0,B4/B7)", "#,##0")]
for r, (label, f, fmt) in enumerate(kpis, 4):
    put(r,1,label); put(r,2,f,fmt)

def block(start, title, col, keys):
    header(start, [title, "Sales", "Profit", "Margin"])
    for r, k in enumerate(keys, start+1):
        put(r,1,k)
        put(r,2,f"=SUMIFS({rng('L')},{rng(col)},A{r})")
        put(r,3,f"=SUMIFS({rng('N')},{rng(col)},A{r})")
        put(r,4,f"=IF(B{r}=0,0,C{r}/B{r})","0.0%")
    return start + len(keys)
cat_end = block(11, "Category", "F", sorted(df.category.unique()))
reg_end = block(cat_end+2, "Region", "D", sorted(df.region.unique()))

m0 = reg_end + 2
header(m0, ["Month", "Sales"])
months = pd.date_range("2024-01-01", periods=24, freq="MS")
for r, m in enumerate(months, m0+1):
    put(r,1,m.date(),"mmm-yy")
    put(r,2,f'=SUMIFS({rng("L")},{rng("B")},">="&A{r},{rng("B")},"<"&EDATE(A{r},1))')

def chart(obj, title, first, last, anchor, width=17):
    obj.title = title; obj.width = width; obj.height = 7
    obj.add_data(Reference(dash, min_col=2, min_row=first, max_row=last), titles_from_data=True)
    obj.set_categories(Reference(dash, min_col=1, min_row=first+1, max_row=last))
    obj.legend = None; obj.roundedCorners = False; obj.title.overlay = False
    obj.x_axis.delete = False; obj.y_axis.delete = False
    dash.add_chart(obj, anchor)
chart(BarChart(), "Sales by category", 11, cat_end, "F3")
chart(BarChart(), "Sales by region", cat_end+2, reg_end, "F18")
line = LineChart(); chart(line, "Monthly sales", m0, m0+24, "F33", 24)
line.x_axis.number_format = "mmm-yy"
dash.column_dimensions["A"].width = 24
for c in "BCD": dash.column_dimensions[c].width = 16

for row in [["Note", "Detail"], ["Source", "Synthetic data from python/01_generate_data.py"],
            ["Blank discounts", "Treated as 0% during cleaning"], ["Currency", "INR"],
            ["Formulas", "Data columns L:N and all Dashboard figures recalculate"],
            ["Category/region lists", "Fixed labels; add a row if a new one appears"]]:
    notes.append(row)
notes.column_dimensions["A"].width = 24; notes.column_dimensions["B"].width = 65
for ws in (data, notes):
    for row in ws.iter_rows():
        for c in row: c.font = Font(name="Arial", bold=c.row == 1)
wb.save(ROOT / "excel" / "Retail_Sales_Analysis.xlsx")
print("Excel saved")
