from pathlib import Path
import sqlite3
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import LineChart, Reference

ROOT = Path(__file__).resolve().parents[1]
con = sqlite3.connect(ROOT / "data" / "processed" / "secom.db")

for query in (ROOT / "sql" / "yield.sql").read_text().split(";"):
    if query.strip():
        print(pd.read_sql(query, con).to_string(index=False), "\n")

data = pd.read_sql("""
    SELECT f.unit_id, d.week_start, d.month, f.passed
    FROM fact_test_result f JOIN dim_date d ON d.date_id = f.date_id
    ORDER BY f.test_time""", con)
con.close()
data["week_start"] = pd.to_datetime(data["week_start"]).dt.date

wb = Workbook()
raw = wb.active
raw.title = "Data"
raw.append(list(data.columns))
for row in data.values.tolist():
    raw.append(row)

summary = wb.create_sheet("Summary")
last = len(data) + 1
summary.append(["Units", f"=COUNT(Data!A2:A{last})"])
summary.append(["Passes", f"=SUM(Data!D2:D{last})"])
summary.append(["Yield", "=B2/B1"])
summary["B3"].number_format = "0.00%"

weekly = wb.create_sheet("Weekly")
weekly.append(["week_start", "units", "passes", "yield"])
for r, week in enumerate(sorted(data["week_start"].unique()), start=2):
    weekly.append([week,
                   f"=COUNTIFS(Data!$B:$B,A{r})",
                   f"=SUMIFS(Data!$D:$D,Data!$B:$B,A{r})",
                   f"=C{r}/B{r}"])
    weekly[f"A{r}"].number_format = "yyyy-mm-dd"
    weekly[f"D{r}"].number_format = "0.0%"
weekly.column_dimensions["A"].width = 14

chart = LineChart()
chart.title = "Weekly yield"
chart.add_data(Reference(weekly, min_col=4, min_row=1, max_row=weekly.max_row),
               titles_from_data=True)
chart.set_categories(Reference(weekly, min_col=1, min_row=2,
                               max_row=weekly.max_row))
chart.x_axis.delete = False
chart.y_axis.delete = False
weekly.add_chart(chart, "F2")

wb.save(ROOT / "reports" / "yield_workbook.xlsx")
print("Workbook saved")
