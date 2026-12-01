"""
Global Sales Performance & Profitability Dashboard
Steps 1-3 of the brief in Python (data generation, cleaning, KPI check)
plus a static preview of the Tableau dashboard layout (Step 5).
"""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)
OUT = "/mnt/user-data/outputs/"

# ---------------- STEP 1: DATA COLLECTION (500 sample records) ----------------
geo = {
    "North America": ["United States", "Canada", "Mexico"],
    "Europe": ["United Kingdom", "Germany", "France", "Spain"],
    "Asia Pacific": ["India", "China", "Japan", "Australia"],
    "Latin America": ["Brazil", "Argentina", "Chile"],
    "Middle East & Africa": ["UAE", "South Africa", "Egypt"],
}
products = {
    "Technology": [("Laptop", 900, .20), ("Smartphone", 650, .22), ("Wireless Headphones", 120, .30), ("Monitor", 280, .24)],
    "Furniture": [("Office Chair", 220, .14), ("Standing Desk", 480, .16), ("Bookcase", 190, .09), ("Filing Cabinet", 150, .12)],
    "Office Supplies": [("Printer Paper", 35, .32), ("Notebook Set", 25, .34), ("Binder Pack", 18, .28), ("Marker Set", 14, .31)],
}
segments = ["Consumer", "Corporate", "Home Office"]
region_w = [0.28, 0.24, 0.26, 0.12, 0.10]

rows = []
for i in range(505):
    region = rng.choice(list(geo), p=region_w)
    country = rng.choice(geo[region])
    cat = rng.choice(list(products), p=[.35, .30, .35])
    pname, price, margin = products[cat][rng.integers(len(products[cat]))]
    qty = int(rng.integers(1, 9))
    disc = float(rng.choice([0, 0, 0, 0.05, 0.10, 0.15, 0.20, 0.30], p=[.2,.15,.15,.15,.15,.1,.07,.03]))
    sales = round(price * qty * (1 - disc), 2)
    profit = round(sales * (margin - disc * 0.6 + rng.normal(0, 0.03)), 2)
    yr = int(rng.choice([2023, 2024, 2025], p=[.27, .33, .40]))
    date = pd.Timestamp(f"{yr}-01-01") + pd.Timedelta(days=int(rng.integers(0, 365)))
    rows.append([f"ORD-{10001 + i}", date.strftime("%d-%m-%Y"), region, country, cat, pname,
                 sales, profit, qty, disc, rng.choice(segments, p=[.5, .3, .2])])

cols = ["Order_ID", "Order_Date", "Region", "Country", "Product_Category", "Product_Name",
        "Sales", "Profit", "Quantity", "Discount", "Customer_Segment"]
raw = pd.DataFrame(rows, columns=cols)

# add realistic "dirt" so Step 2 has something to clean: 6 duplicates, 4 blanks, 2 text numbers
dups = raw.drop(index=[10, 85, 200, 301, 40, 7, 120]).sample(6, random_state=1)
raw = pd.concat([raw, dups], ignore_index=True)
raw.loc[[10, 85, 200, 301], "Product_Name"] = ["", None, "", None]
raw.loc[[40], "Region"] = None
raw["Sales"] = raw["Sales"].astype(object)
raw.loc[[7, 120], "Sales"] = [f"{raw.loc[7, 'Sales']}", f"{raw.loc[120, 'Sales']}"]
raw.to_csv(OUT + "Global_Sales_Raw.csv", index=False)
print("Raw rows:", len(raw))

# ---------------- STEP 2: DATA PREPARATION & CLEANING ----------------
df = pd.read_csv(OUT + "Global_Sales_Raw.csv")
n0 = len(df)
df = df.drop_duplicates(subset="Order_ID")
n_dup = n0 - len(df)
df["Product_Name"] = df["Product_Name"].replace("", np.nan)
before = len(df)
df = df.dropna(subset=["Product_Name", "Region"])
n_blank = before - len(df)
for c in ["Sales", "Profit"]:
    df[c] = pd.to_numeric(df[c], errors="coerce")
df = df.dropna(subset=["Sales", "Profit"])
df["Order_Date"] = pd.to_datetime(df["Order_Date"], format="%d-%m-%Y")
df["Year"] = df["Order_Date"].dt.year
df["Quarter"] = "Q" + df["Order_Date"].dt.quarter.astype(str)
df["Month"] = df["Order_Date"].dt.month_name()
df["Month_Num"] = df["Order_Date"].dt.month
df["Profit_Margin_Pct"] = (df["Profit"] / df["Sales"]).round(4)
df = df.sort_values("Order_Date").reset_index(drop=True)
df["Order_Date"] = df["Order_Date"].dt.strftime("%Y-%m-%d")
print(f"Removed {n_dup} duplicates, {n_blank} rows with blanks. Clean rows: {len(df)}")
df.to_csv(OUT + "Global_Sales_Clean.csv", index=False)
with pd.ExcelWriter(OUT + "Global_Sales_Clean.xlsx") as xw:
    df.to_excel(xw, sheet_name="Sales_Data", index=False)

# ---------------- STEP 3: KPI CHECK (matches Tableau calculated fields) ----------------
tot_s, tot_p = df.Sales.sum(), df.Profit.sum()
aov = tot_s / df.Order_ID.nunique()
yearly = df.groupby("Year").Sales.sum()
yoy = yearly.pct_change() * 100
reg = df.groupby("Region").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
reg["Margin"] = reg.Profit / reg.Sales * 100
cat = df.groupby("Product_Category").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
cat["Share"] = cat.Sales / tot_s * 100
cat["Margin"] = cat.Profit / cat.Sales * 100
ctry = df.groupby("Country").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
ctry["Margin"] = ctry.Profit / ctry.Sales * 100
seg = df.groupby("Customer_Segment").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
disc = df.groupby("Discount").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
disc["Margin"] = disc.Profit / disc.Sales * 100

summary = {
    "rows": len(df), "dups": n_dup, "blanks": n_blank,
    "total_sales": tot_s, "total_profit": tot_p, "margin": tot_p / tot_s * 100, "aov": aov,
    "yearly": yearly.to_dict(), "yoy": yoy.dropna().to_dict(),
}
print(summary)
print(reg.round(1)); print(cat.round(1)); print(ctry.sort_values("Margin").round(1)); print(seg.round(0)); print(disc.round(1))

# Step 6: Adjusted Profit scenario at 5/10/15/20% extra discount
scen = {p: float((df.Profit - p / 100 * df.Sales).sum()) for p in (0, 5, 10, 15, 20)}
print("Adjusted profit scenarios:", scen)

import json
json.dump({
    "summary": summary,
    "region": reg.round(2).reset_index().to_dict("records"),
    "category": cat.round(2).reset_index().to_dict("records"),
    "country": ctry.round(2).reset_index().to_dict("records"),
    "segment": seg.round(2).reset_index().to_dict("records"),
    "discount": disc.round(2).reset_index().to_dict("records"),
    "scenario": scen,
}, open("/home/claude/proj/insights.json", "w"), default=float, indent=1)

# ---------------- STEP 5: DASHBOARD PREVIEW (layout as per brief) ----------------
plt.rcParams.update({"font.family": "DejaVu Sans"})
NAVY, TEAL, ORANGE, GREY = "#1F3A5F", "#2A9D8F", "#E76F51", "#F4F6F8"
fig = plt.figure(figsize=(16, 10), facecolor="white")
fig.suptitle("Global Sales Performance & Profitability Dashboard", fontsize=20, fontweight="bold", color=NAVY, y=0.975)
gs = fig.add_gridspec(3, 4, height_ratios=[0.55, 2.2, 2.2], hspace=0.45, wspace=0.35, left=0.1, right=0.97, top=0.9, bottom=0.07)

kpis = [("Total Sales", f"${tot_s/1e3:,.0f}K"), ("Total Profit", f"${tot_p/1e3:,.0f}K"),
        ("Profit Margin %", f"{tot_p/tot_s*100:.1f}%"), ("Avg Order Value", f"${aov:,.0f}")]
for k, (t, v) in enumerate(kpis):
    ax = fig.add_subplot(gs[0, k]); ax.set_facecolor(GREY); ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_visible(False)
    ax.text(.5, .66, v, ha="center", va="center", fontsize=22, fontweight="bold", color=NAVY)
    ax.text(.5, .22, t, ha="center", va="center", fontsize=11, color="#555")

# map substitute: bubble chart of countries by margin (Tableau will draw the real filled map)
ax = fig.add_subplot(gs[1, :2])
c2 = ctry.sort_values("Sales")
colors = plt.cm.RdYlGn((c2.Margin - c2.Margin.min()) / (c2.Margin.max() - c2.Margin.min()))
ax.barh(c2.index, c2.Sales / 1e3, color=colors)
ax.set_title("Sales by Country (colour = Profit Margin %)  [Map in Tableau]", fontsize=11, color=NAVY, loc="left")
ax.set_xlabel("Sales ($K)"); ax.tick_params(labelsize=8)

ax = fig.add_subplot(gs[1, 2:])
r2 = reg.sort_values("Sales")
ax.barh(r2.index, r2.Sales / 1e3, color=TEAL)
for y, v in enumerate(r2.Sales / 1e3): ax.text(v, y, f" {v:,.0f}K", va="center", fontsize=9)
ax.set_title("Sales by Region", fontsize=11, color=NAVY, loc="left"); ax.set_xlabel("Sales ($K)")

ax = fig.add_subplot(gs[2, :2])
cs = cat.sort_values("Sales", ascending=False)
ax.bar(cs.index, cs.Share, color=[NAVY, TEAL, ORANGE])
for x, (s, m) in enumerate(zip(cs.Share, cs.Margin)): ax.text(x, s + 0.6, f"{s:.0f}% | margin {m:.0f}%", ha="center", fontsize=9)
ax.set_title("Product Category Contribution to Sales  [TreeMap in Tableau]", fontsize=11, color=NAVY, loc="left")
ax.set_ylabel("% of total sales"); ax.set_ylim(0, cs.Share.max() + 8)

ax = fig.add_subplot(gs[2, 2:])
m = df.assign(ym=pd.to_datetime(df.Order_Date).dt.to_period("M")).groupby("ym").Sales.sum()
ax.plot(m.index.to_timestamp(), m.values / 1e3, color=ORANGE, lw=2, marker="o", ms=3)
ax.set_title("Monthly Sales Trend", fontsize=11, color=NAVY, loc="left"); ax.set_ylabel("Sales ($K)")
ax.tick_params(axis="x", labelsize=8)

fig.text(.05, .02, "Filters in Tableau: Year | Region | Product Category | Customer Segment  ·  Parameter: Discount_Adjustment (0%-20%)",
         fontsize=10, color="#666")
fig.savefig(OUT + "Dashboard_Layout_Preview.png", dpi=130)

# scatter: sales vs profit by segment (Step 4)
fig2, ax = plt.subplots(figsize=(8, 5.5))
for s_, col in zip(segments, [NAVY, TEAL, ORANGE]):
    d = df[df.Customer_Segment == s_]
    ax.scatter(d.Sales, d.Profit, s=16, alpha=.6, label=s_, color=col)
ax.axhline(0, color="#999", lw=.8); ax.legend(); ax.set_xlabel("Sales ($)"); ax.set_ylabel("Profit ($)")
ax.set_title("Sales vs Profit by Customer Segment", color=NAVY)
fig2.tight_layout(); fig2.savefig("/home/claude/proj/scatter.png", dpi=130)
print("done")
