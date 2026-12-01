"""Build the Alfido Tech Task 2 Sales Performance Analysis Jupyter Notebook."""

from pathlib import Path
import nbformat as nbf


def build_notebook() -> Path:
    nb = nbf.v4.new_notebook()
    cells = []

    def md(text: str) -> None:
        cells.append(nbf.v4.new_markdown_cell(text.strip()))

    def code(src: str) -> None:
        cells.append(nbf.v4.new_code_cell(src.strip()))

    md(
        """
# Alfido Tech — Task 2: Sales Performance Analysis

**Dataset:** [Kaggle — Superstore Sales (`superstore_final_dataset.csv`)](https://www.kaggle.com/datasets/bhanupratapbiswas/superstore-sales)  
**Goal:** Analyze sales performance across regions, categories, customer segments, and time; identify best/worst performing products and seasonality; and deliver **5 tactical improvements** for Alfido Tech.

### KPI Scope & Data Availability Audit
Before analysis, we inspect which required KPIs exist in `superstore_final_dataset.csv` (`9,800` rows × `18` columns):
- **Available Metrics:** Total Revenue (`Sales`), Order Volume (`Order_ID`), Line Items (`Row_ID`), Average Order Value (`AOV`), Mean Line-Item Value, Items per Order, Customer Repeat Purchase Rate (`Customer_ID`), Shipping Lead Time (`Ship_Date - Order_Date`), and ABC/Pareto Product Concentration.
- **Not Present in Dataset (Documented Gap):** `Profit`, `COGS`, `Discount`, `Quantity`, and `Web/Funnel Conversion Metrics` (sessions/clicks/cart abandonment) are absent from this CSV. Rather than fabricating margins or conversion rates, we flag this instrumentation gap directly in our KPI table and tactical roadmap.
"""
    )

    code(
        """
import json
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns

warnings.filterwarnings("ignore")

sns.set_theme(style="whitegrid", context="notebook")
PALETTE = {
    "navy": "#1B365D",
    "sky": "#2563EB",
    "teal": "#0D9488",
    "amber": "#D97706",
    "coral": "#DC2626",
    "emerald": "#059669",
    "slate": "#64748B",
    "bg": "#F8FAFC",
}
plt.rcParams.update({
    "figure.dpi": 140,
    "savefig.dpi": 220,
    "axes.titlesize": 12,
    "axes.titleweight": "bold",
    "axes.labelsize": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "text.parse_math": False,
})

DATA_PATH = Path("data/superstore_final_dataset.csv")
OUT_DIR = Path("outputs")
OUT_DIR.mkdir(parents=True, exist_ok=True)
"""
    )

    md(
        """
---
## 1. Data Ingestion, Cleaning & Anomaly Audit

Our ingestion audit uncovered five critical data-engineering nuances:
1. **Character Encoding:** File requires `latin1` / `cp1252` encoding (contains non-breaking spaces such as `Imation\\xa0Secure+`).
2. **European Date Format (`DD/MM/YYYY`):** Both `Order_Date` and `Ship_Date` use `%d/%m/%Y`. Parsing with `dayfirst=True` yields zero negative shipping durations (`0` to `7` days lead time).
3. **1 Exact Duplicate Line Item (`Row_ID 3407`):** Out of 8 `Order_ID + Product_ID` pairs, 7 represent distinct split charges on the same order, while `Row_ID 3406` & `3407` (`US-2015-150119`, `FUR-CH-10002965`, `$281.372`) are 100% identical across all 17 non-ID columns. We remove this 1 true duplicate (`9,800 -> 9,799` clean rows).
4. **11 Missing `Postal_Code` Values:** All 11 rows belong exclusively to **Burlington, Vermont (`East`)**. Caution: other records named *Burlington* belong to North Carolina (`27217`) and Iowa (`52601`), so naive city-level mode imputation would corrupt geography! We preserve a `Postal_Missing_Flag` and assign Burlington, VT's verified ZIP (`05401`) as clean string `Postal_Code_Clean`.
5. **Product ID vs. Product Name Cardinality:** `1,861` unique `Product_ID`s map to `1,849` unique `Product_Name`s (`12` names span multiple SKU IDs), so product rankings aggregate by `Product_ID` (keeping canonical `Product_Name`).
"""
    )

    code(
        """
df_raw = pd.read_csv(DATA_PATH, encoding="latin1")
raw_rows = len(df_raw)
raw_sales = float(df_raw["Sales"].sum())

# 1. Exact duplicate audit (ignoring Row_ID)
non_id_cols = [c for c in df_raw.columns if c != "Row_ID"]
exact_dup_count = int(df_raw.duplicated(subset=non_id_cols).sum())
df = df_raw.drop_duplicates(subset=non_id_cols, keep="first").copy()

# 2. Strict DD/MM/YYYY date parsing & shipping lead time
df["Order_Date_dt"] = pd.to_datetime(df["Order_Date"], format="%d/%m/%Y")
df["Ship_Date_dt"] = pd.to_datetime(df["Ship_Date"], format="%d/%m/%Y")
df["Lead_Days"] = (df["Ship_Date_dt"] - df["Order_Date_dt"]).dt.days
assert (df["Lead_Days"] >= 0).all(), "Negative shipping lead days detected!"

# 3. Calendar & seasonality features
df["Year"] = df["Order_Date_dt"].dt.year
df["Quarter"] = df["Order_Date_dt"].dt.quarter
df["Month"] = df["Order_Date_dt"].dt.month
df["Month_Name"] = df["Order_Date_dt"].dt.strftime("%b")
df["YearMonth"] = df["Order_Date_dt"].dt.to_period("M").dt.to_timestamp()
df["DayOfWeek"] = df["Order_Date_dt"].dt.day_name()

# 4. Postal code remediation (11 Burlington, VT rows)
missing_postal_count = int(df["Postal_Code"].isnull().sum())
df["Postal_Missing_Flag"] = df["Postal_Code"].isnull().astype(int)
df["Postal_Code_Clean"] = (
    df["Postal_Code"]
    .fillna(5401)
    .astype(int)
    .astype(str)
    .str.zfill(5)
)

# 5. Clean non-breaking spaces in Product_Name
df["Product_Name"] = df["Product_Name"].str.replace("\\xa0", " ", regex=False).str.strip()

print(f"Raw rows: {raw_rows:,} (${raw_sales:,.2f}) | Exact duplicates dropped: {exact_dup_count} | Clean rows: {len(df):,} (${df['Sales'].sum():,.2f})")
print(f"Missing Postal_Code fixed (Burlington, VT -> 05401): {missing_postal_count}")
print(f"Order Date range: {df['Order_Date_dt'].min().date()} to {df['Order_Date_dt'].max().date()}")
print(f"Shipping Lead Time (days): min={df['Lead_Days'].min()}, median={df['Lead_Days'].median()}, mean={df['Lead_Days'].mean():.2f}, max={df['Lead_Days'].max()}")
"""
    )

    md(
        """
---
## 2. Core Sales KPIs & Multi-Year Growth / AOV Compression (2015–2018)
"""
    )

    code(
        """
total_revenue = float(df["Sales"].sum())
total_orders = int(df["Order_ID"].nunique())
total_lines = int(len(df))
unique_customers = int(df["Customer_ID"].nunique())
unique_products = int(df["Product_ID"].nunique())

order_totals = df.groupby("Order_ID")["Sales"].sum()
aov_mean = float(order_totals.mean())
aov_median = float(order_totals.median())
line_mean = float(df["Sales"].mean())
line_median = float(df["Sales"].median())
items_per_order = total_lines / total_orders

cust_order_counts = df.groupby("Customer_ID")["Order_ID"].nunique()
repeat_cust_pct = float((cust_order_counts > 1).mean() * 100)
mean_orders_per_cust = float(cust_order_counts.mean())

kpi_table = pd.DataFrame([
    {"KPI": "Total Gross Revenue (Clean)", "Value": f"${total_revenue:,.2f}", "Notes": "After removing 1 exact duplicate ($281.37)"},
    {"KPI": "Total Orders / Line Items", "Value": f"{total_orders:,} / {total_lines:,}", "Notes": f"{items_per_order:.2f} avg line items per order"},
    {"KPI": "Average Order Value (Mean / Median)", "Value": f"${aov_mean:,.2f} / ${aov_median:,.2f}", "Notes": "Strong right skew (max order $23,661.23)"},
    {"KPI": "Mean Line-Item Revenue", "Value": f"${line_mean:,.2f}", "Notes": f"Median line item: ${line_median:,.2f}"},
    {"KPI": "Unique Customers & Repeat Share", "Value": f"{unique_customers:,} ({repeat_cust_pct:.2f}% repeat)", "Notes": f"Mean {mean_orders_per_cust:.2f} orders/customer"},
    {"KPI": "Average Shipping Lead Time", "Value": f"{df['Lead_Days'].mean():.2f} days", "Notes": f"Median {df['Lead_Days'].median():.0f} days (range 0-7d)"},
    {"KPI": "Profit Margin & Funnel Conversion", "Value": "Not in Dataset", "Notes": "No Profit/COGS/Discount/Session columns present"},
])
display(kpi_table)

yoy_df = df.groupby("Year").agg(
    Revenue=("Sales", "sum"),
    Orders=("Order_ID", "nunique"),
    Line_Items=("Row_ID", "count"),
    Customers=("Customer_ID", "nunique"),
)
yoy_df["AOV"] = yoy_df["Revenue"] / yoy_df["Orders"]
yoy_df["Rev_YoY_%"] = yoy_df["Revenue"].pct_change() * 100
yoy_df["Ord_YoY_%"] = yoy_df["Orders"].pct_change() * 100
yoy_df["AOV_YoY_%"] = yoy_df["AOV"].pct_change() * 100
display(yoy_df.round(2))
"""
    )

    md(
        """
**Growth vs. Basket Compression Finding:** Order volume expanded every single year (**947 -> 1,019 -> 1,295 -> 1,661**, a **+75.4%** increase from 2015 to 2018), driving a **+50.6%** revenue rise (**$479.6K -> $722.1K**). However, **Average Order Value fell -14.2%** from **$506.41 (2015)** to **$434.71 (2018)**—including a **-4.20%** revenue dip in 2016 despite +7.6% order growth—showing that customer acquisition shifted toward smaller-basket transactions.

---
## 3. Time-Series Trends & Hyper-Seasonality (2015–2018)
"""
    )

    code(
        """
monthly_ts = (
    df.groupby("YearMonth")
    .agg(Revenue=("Sales", "sum"), Orders=("Order_ID", "nunique"))
    .sort_index()
)
month_season = (
    df.groupby("Month")
    .agg(Revenue=("Sales", "sum"), Orders=("Order_ID", "nunique"))
)
month_season["Rev_Share_%"] = month_season["Revenue"] / total_revenue * 100
month_labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
month_season["Month_Name"] = month_labels

yq_pivot = pd.pivot_table(df, values="Sales", index="Year", columns="Quarter", aggfunc="sum")
q4_share_pct = float(df[df["Quarter"] == 4]["Sales"].sum() / total_revenue * 100)
sep_dec_share_pct = float(df[df["Month"].isin([9, 10, 11, 12])]["Sales"].sum() / total_revenue * 100)
print(f"Q4 (Oct-Dec) Share of 4-Year Revenue: {q4_share_pct:.2f}% | Sep-Dec Share: {sep_dec_share_pct:.2f}%")

fig, axes = plt.subplots(1, 3, figsize=(18, 5.2))
fig.suptitle("Sales Performance Trends & Seasonal Concentration (2015-2018)", fontsize=14, fontweight="bold", y=1.03)

# 1. Monthly Time Series + 3-Month Rolling Mean
ax1 = axes[0]
ax1.plot(monthly_ts.index, monthly_ts["Revenue"] / 1e3, color=PALETTE["sky"], alpha=0.55, linewidth=1.6, label="Monthly Revenue")
ax1.plot(monthly_ts.index, monthly_ts["Revenue"].rolling(3).mean() / 1e3, color=PALETTE["navy"], linewidth=2.4, label="3-Month Rolling Avg")
peak_dt = monthly_ts["Revenue"].idxmax()
peak_val = monthly_ts["Revenue"].max() / 1e3
ax1.scatter([peak_dt], [peak_val], color=PALETTE["coral"], s=45, zorder=5)
ax1.annotate(
    f"Peak: {peak_dt.strftime('%b %Y')}\\n(${peak_val:,.1f}K)",
    xy=(peak_dt, peak_val), xytext=(pd.Timestamp("2016-06-01"), peak_val * 0.92),
    arrowprops=dict(arrowstyle="->", color=PALETTE["coral"], lw=1.2),
    fontsize=8.5, fontweight="bold", color=PALETTE["coral"],
    bbox=dict(boxstyle="round,pad=0.25", fc="#FEF2F2", ec=PALETTE["coral"], alpha=0.9)
)
ax1.set_title("Monthly Revenue Trajectory (48 Months)")
ax1.set_ylabel("Revenue ($ Thousands)")
ax1.tick_params(axis="x", rotation=25)
ax1.legend(loc="upper left", fontsize=8.5, frameon=True)

# 2. Seasonal Monthly Profile (Cumulative 2015-2018)
ax2 = axes[1]
bar_colors = [PALETTE["coral"] if m in [9, 11, 12] else (PALETTE["amber"] if m == 10 else PALETTE["teal"]) for m in month_season.index]
bars_m = ax2.bar(month_labels, month_season["Revenue"] / 1e3, color=bar_colors, width=0.62)
ax2.set_title(f"Seasonal Revenue Profile (Sep-Dec = {sep_dec_share_pct:.1f}%)")
ax2.set_ylabel("4-Year Cumulative Revenue ($ Thousands)")
ax2.set_ylim(0, month_season["Revenue"].max() / 1e3 * 1.18)
for b, v in zip(bars_m, month_season["Revenue"] / 1e3):
    ax2.text(b.get_x() + b.get_width() / 2, v + 5, f"${v:,.0f}K", ha="center", va="bottom", fontsize=7.5, fontweight="bold")

# 3. Year x Quarter Revenue Heatmap
ax3 = axes[2]
sns.heatmap(yq_pivot / 1e3, annot=True, fmt=".1f", cmap="YlGnBu", cbar_kws={"label": "Revenue ($K)"}, linewidths=0.8, ax=ax3)
ax3.set_title("Year x Quarter Revenue Matrix ($K)")
ax3.set_xlabel("Quarter")
ax3.set_xticklabels(["Q1", "Q2", "Q3", "Q4"])
ax3.set_yticklabels(yq_pivot.index, rotation=0)

plt.tight_layout()
plt.savefig(OUT_DIR / "01_trends_seasonality.png", bbox_inches="tight")
plt.show()
"""
    )

    md(
        """
---
## 4. Regional, State, Customer Segment & Fulfillment Performance
"""
    )

    code(
        """
region_df = df.groupby("Region").agg(
    Revenue=("Sales", "sum"),
    Orders=("Order_ID", "nunique"),
    Line_Items=("Row_ID", "count"),
    Customers=("Customer_ID", "nunique"),
    Avg_Lead_Days=("Lead_Days", "mean"),
).sort_values("Revenue", ascending=False)
region_df["Rev_Share_%"] = region_df["Revenue"] / total_revenue * 100
region_df["AOV"] = region_df["Revenue"] / region_df["Orders"]
display(region_df.round(2))

state_df = df.groupby(["Region", "State"]).agg(
    Revenue=("Sales", "sum"),
    Orders=("Order_ID", "nunique"),
).sort_values("Revenue", ascending=False).reset_index()
state_df["Rev_Share_%"] = state_df["Revenue"] / total_revenue * 100
top10_states = state_df.head(10)
bot10_states = state_df.tail(10).sort_values("Revenue", ascending=True)
top3_states_share = float(state_df.head(3)["Rev_Share_%"].sum())
print(f"Top 3 States (CA, NY, TX) Revenue Share: {top3_states_share:.2f}% | Bottom 10 States Combined: ${bot10_states['Revenue'].sum():,.2f}")

seg_df = df.groupby("Segment").agg(
    Revenue=("Sales", "sum"),
    Orders=("Order_ID", "nunique"),
    Customers=("Customer_ID", "nunique"),
).sort_values("Revenue", ascending=False)
seg_df["Rev_Share_%"] = seg_df["Revenue"] / total_revenue * 100
seg_df["AOV"] = seg_df["Revenue"] / seg_df["Orders"]
display(seg_df.round(2))

ship_df = df.groupby("Ship_Mode").agg(
    Revenue=("Sales", "sum"),
    Orders=("Order_ID", "nunique"),
    Avg_Lead_Days=("Lead_Days", "mean"),
).sort_values("Revenue", ascending=False)
ship_df["Order_Share_%"] = ship_df["Orders"] / total_orders * 100
display(ship_df.round(2))

reg_cat_pivot = pd.pivot_table(df, values="Sales", index="Region", columns="Category", aggfunc="sum").loc[region_df.index]

fig, axes = plt.subplots(1, 3, figsize=(18, 5.4))
fig.suptitle("Regional Concentration, State Outliers & Customer Segment Mix", fontsize=14, fontweight="bold", y=1.03)

# 1. Region x Category Heatmap
ax1 = axes[0]
sns.heatmap(reg_cat_pivot / 1e3, annot=True, fmt=".1f", cmap="Blues", cbar_kws={"label": "Revenue ($K)"}, linewidths=0.8, ax=ax1)
ax1.set_title("Region x Category Revenue ($K)")
ax1.set_yticklabels(reg_cat_pivot.index, rotation=0)

# 2. Top 10 States vs Bottom 5 callout
ax2 = axes[1]
y_st = np.arange(len(top10_states))
bars_st = ax2.barh(y_st, top10_states["Revenue"] / 1e3, color=[PALETTE["navy"] if i < 3 else PALETTE["sky"] for i in range(10)])
ax2.set_yticks(y_st)
ax2.set_yticklabels(top10_states["State"], fontsize=9)
ax2.invert_yaxis()
ax2.set_xlabel("Revenue ($ Thousands)")
ax2.set_xlim(0, 530)
ax2.set_title(f"Top 10 States (CA+NY+TX = {top3_states_share:.1f}% of US Sales)")
for b, (_, r) in zip(bars_st, top10_states.iterrows()):
    ax2.text(b.get_width() + 6, b.get_y() + b.get_height() / 2, f"${r['Revenue']/1e3:,.1f}K ({r['Rev_Share_%']:.1f}%)", va="center", fontsize=8)

# 3. Segment Revenue & Ship Mode SLA Summary
ax3 = axes[2]
bars_seg = ax3.bar(seg_df.index, seg_df["Revenue"] / 1e3, color=[PALETTE["navy"], PALETTE["teal"], PALETTE["amber"]], width=0.52)
ax3.set_title("Revenue & AOV by Customer Segment")
ax3.set_ylabel("Revenue ($ Thousands)")
ax3.set_ylim(0, seg_df["Revenue"].max() / 1e3 * 1.22)
for b, (seg, r) in zip(bars_seg, seg_df.iterrows()):
    ax3.text(b.get_x() + b.get_width() / 2, b.get_height() + 18, f"${r['Revenue']/1e3:,.1f}K ({r['Rev_Share_%']:.1f}%)\\nAOV: ${r['AOV']:,.0f}", ha="center", va="bottom", fontsize=8.5, fontweight="bold")

plt.tight_layout()
plt.savefig(OUT_DIR / "02_regional_segment_performance.png", bbox_inches="tight")
plt.show()
"""
    )

    md(
        """
---
## 5. Category, Sub-Category, Best/Worst Products & Pareto (ABC) Analysis
"""
    )

    code(
        """
cat_df = df.groupby("Category").agg(
    Revenue=("Sales", "sum"),
    Line_Items=("Row_ID", "count"),
    Orders=("Order_ID", "nunique"),
    Mean_Line=("Sales", "mean"),
).sort_values("Revenue", ascending=False)
cat_df["Rev_Share_%"] = cat_df["Revenue"] / total_revenue * 100
display(cat_df.round(2))

sub_df = df.groupby(["Category", "Sub_Category"]).agg(
    Revenue=("Sales", "sum"),
    Line_Items=("Row_ID", "count"),
    Mean_Line=("Sales", "mean"),
).sort_values("Revenue", ascending=False).reset_index()
sub_df["Rev_Share_%"] = sub_df["Revenue"] / total_revenue * 100
display(sub_df.round(2))

# Product ranking by Product_ID
prod_df = (
    df.groupby("Product_ID")
    .agg(
        Product_Name=("Product_Name", "first"),
        Category=("Category", "first"),
        Sub_Category=("Sub_Category", "first"),
        Revenue=("Sales", "sum"),
        Orders=("Order_ID", "nunique"),
    )
    .sort_values("Revenue", ascending=False)
    .reset_index()
)
prod_df["Rev_Share_%"] = prod_df["Revenue"] / total_revenue * 100
prod_df["Cum_Rev_Share_%"] = prod_df["Rev_Share_%"].cumsum()
prod_df["SKU_Rank_%"] = (np.arange(1, len(prod_df) + 1) / len(prod_df)) * 100

n_50_skus = int((prod_df["Cum_Rev_Share_%"] <= 50.0).sum() + 1)
n_80_skus = int((prod_df["Cum_Rev_Share_%"] <= 80.0).sum() + 1)
print(f"Pareto ABC: Top {n_50_skus} SKUs ({n_50_skus/len(prod_df)*100:.1f}%) drive 50% of sales; Top {n_80_skus} SKUs ({n_80_skus/len(prod_df)*100:.1f}%) drive 80% of sales.")

top10_products = prod_df.head(10).copy()
bot10_products = prod_df.tail(10).sort_values("Revenue", ascending=True).copy()
print("Top 10 Products:")
display(top10_products[["Product_ID", "Product_Name", "Category", "Sub_Category", "Revenue", "Orders", "Rev_Share_%"]].round(2))
print("Bottom 10 Products:")
display(bot10_products[["Product_ID", "Product_Name", "Category", "Sub_Category", "Revenue", "Orders"]].round(2))

fig, axes = plt.subplots(1, 3, figsize=(18.5, 5.8))
fig.suptitle("Sub-Category Rankings, Top/Bottom SKUs & Pareto Concentration", fontsize=14, fontweight="bold", y=1.02)

# 1. All 17 Sub-Categories horizontal bar
ax1 = axes[0]
cat_color_map = {"Technology": PALETTE["navy"], "Furniture": PALETTE["amber"], "Office Supplies": PALETTE["teal"]}
y_sub = np.arange(len(sub_df))
ax1.barh(y_sub, sub_df["Revenue"] / 1e3, color=[cat_color_map[c] for c in sub_df["Category"]])
ax1.set_yticks(y_sub)
ax1.set_yticklabels(sub_df["Sub_Category"], fontsize=8.5)
ax1.invert_yaxis()
ax1.set_xlabel("Revenue ($ Thousands)")
ax1.set_xlim(0, 395)
ax1.set_title("17 Sub-Categories Ranked by Revenue")
for b_i, r in sub_df.iterrows():
    ax1.text(r["Revenue"] / 1e3 + 4, b_i, f"${r['Revenue']/1e3:,.1f}K", va="center", fontsize=7.5)
from matplotlib.patches import Patch
ax1.legend(handles=[Patch(color=v, label=k) for k, v in cat_color_map.items()], loc="lower right", fontsize=8, frameon=True)

# 2. Top 10 Products (Shortened clean labels)
ax2 = axes[1]
short_names = [n[:32] + "..." if len(n) > 35 else n for n in top10_products["Product_Name"]]
y_p = np.arange(len(top10_products))
bars_p = ax2.barh(y_p, top10_products["Revenue"] / 1e3, color=[cat_color_map[c] for c in top10_products["Category"]])
ax2.set_yticks(y_p)
ax2.set_yticklabels(short_names, fontsize=8)
ax2.invert_yaxis()
ax2.set_xlabel("Revenue ($ Thousands)")
ax2.set_xlim(0, 74)
ax2.set_title("Top 10 Revenue-Generating SKUs")
for b, v in zip(bars_p, top10_products["Revenue"] / 1e3):
    ax2.text(v + 0.9, b.get_y() + b.get_height() / 2, f"${v:,.1f}K", va="center", fontsize=8, fontweight="bold")

# 3. Pareto Curve
ax3 = axes[2]
ax3.plot(prod_df["SKU_Rank_%"], prod_df["Cum_Rev_Share_%"], color=PALETTE["navy"], linewidth=2.4, label="Cumulative Revenue Curve")
ax3.plot([0, 100], [0, 100], color=PALETTE["slate"], linestyle=":", linewidth=1.3, label="Equal Distribution Line")
pct80_x = n_80_skus / len(prod_df) * 100
ax3.axvline(pct80_x, color=PALETTE["coral"], linestyle="--", linewidth=1.5)
ax3.axhline(80, color=PALETTE["coral"], linestyle="--", linewidth=1.5)
ax3.scatter([pct80_x], [80], color=PALETTE["coral"], s=50, zorder=5)
ax3.annotate(
    f"80/20 Cutoff:\\n{n_80_skus} SKUs ({pct80_x:.1f}%)\\ndrive 80% of sales",
    xy=(pct80_x, 80), xytext=(pct80_x + 14, 58),
    arrowprops=dict(arrowstyle="->", color=PALETTE["coral"], lw=1.2),
    fontsize=8.5, fontweight="bold", color=PALETTE["coral"],
    bbox=dict(boxstyle="round,pad=0.3", fc="#FEF2F2", ec=PALETTE["coral"], alpha=0.95)
)
ax3.set_title(f"Pareto ABC Curve ({unique_products:,} SKUs)")
ax3.set_xlabel("Share of Product SKUs Ranked High-to-Low (%)")
ax3.set_ylabel("Cumulative Revenue Share (%)")
ax3.legend(loc="lower right", fontsize=8.5, frameon=True)

plt.tight_layout()
plt.savefig(OUT_DIR / "03_products_pareto_categories.png", bbox_inches="tight")
plt.show()
"""
    )

    md(
        """
---
## 6. Executive Visual Dashboard & 5 Tactical Improvements for Alfido Tech

### 6.1 Consolidated Sales Executive Dashboard
Below we assemble a single-canvas executive dashboard combining KPI tiles, annual trajectory & AOV compression, Q4 seasonality, regional mix, and top sub-categories.
"""
    )

    code(
        """
fig = plt.figure(figsize=(18, 9.8), facecolor="white")
gs = fig.add_gridspec(3, 4, height_ratios=[0.85, 2.1, 2.1], hspace=0.48, wspace=0.58)

fig.suptitle("ALFIDO TECH — SUPERSTORE SALES PERFORMANCE DASHBOARD (2015-2018)", fontsize=15, fontweight="bold", color=PALETTE["navy"], y=0.98)

# Row 0: 4 Executive KPI Cards
kpi_cards = [
    ("TOTAL REVENUE", f"${total_revenue/1e6:.2f}M", f"{total_lines:,} line items (clean)", PALETTE["navy"]),
    ("ORDERS & AOV", f"{total_orders:,}", f"Mean AOV: ${aov_mean:,.2f} (Med ${aov_median:,.0f})", PALETTE["sky"]),
    ("TOP REGION & SEASON", "West (31.4%)", f"Sep-Dec drives {sep_dec_share_pct:.1f}% of sales", PALETTE["teal"]),
    ("PARETO & REPEAT BASE", f"{n_80_skus/len(prod_df)*100:.1f}% SKUs", f"= 80% sales | {repeat_cust_pct:.1f}% repeat buyers", PALETTE["amber"]),
]
for idx, (lbl, big, sub, col) in enumerate(kpi_cards):
    ax_k = fig.add_subplot(gs[0, idx])
    ax_k.set_facecolor("#F8FAFC")
    for sp in ax_k.spines.values():
        sp.set_color("#CBD5E1")
        sp.set_linewidth(1.0)
    ax_k.set_xticks([])
    ax_k.set_yticks([])
    ax_k.text(0.5, 0.78, lbl, ha="center", va="center", fontsize=8.5, fontweight="bold", color=PALETTE["slate"], transform=ax_k.transAxes)
    ax_k.text(0.5, 0.45, big, ha="center", va="center", fontsize=17, fontweight="bold", color=col, transform=ax_k.transAxes)
    ax_k.text(0.5, 0.16, sub, ha="center", va="center", fontsize=8.2, color="#334155", transform=ax_k.transAxes)

# Row 1 Left (2 cols): YoY Revenue Bars + AOV Line
ax_yoy = fig.add_subplot(gs[1, :2])
yrs = yoy_df.index.astype(str)
b_y = ax_yoy.bar(yrs, yoy_df["Revenue"] / 1e3, color=PALETTE["navy"], width=0.48, alpha=0.88, label="Revenue ($K)")
ax_yoy.set_title("Annual Revenue Growth vs. AOV Compression")
ax_yoy.set_ylabel("Revenue ($K)", color=PALETTE["navy"])
ax_yoy.set_ylim(0, 860)
for b, (_, r) in zip(b_y, yoy_df.iterrows()):
    ax_yoy.text(b.get_x() + b.get_width() / 2, b.get_height() + 14, f"${r['Revenue']/1e3:,.0f}K\\n({int(r['Orders']):,} ord)", ha="center", va="bottom", fontsize=8, fontweight="bold", color=PALETTE["navy"])
ax_yoy_t = ax_yoy.twinx()
ax_yoy_t.plot(yrs, yoy_df["AOV"], color=PALETTE["coral"], marker="o", linewidth=2.2, label="AOV ($)")
ax_yoy_t.set_ylabel("Average Order Value ($)", color=PALETTE["coral"])
ax_yoy_t.set_ylim(380, 560)
ax_yoy_t.spines["top"].set_visible(False)

# Row 1 Right (2 cols): Monthly Seasonality Bars
ax_sea = fig.add_subplot(gs[1, 2:])
cols_m = [PALETTE["coral"] if m in [9, 11, 12] else (PALETTE["amber"] if m == 10 else PALETTE["teal"]) for m in month_season.index]
ax_sea.bar(month_labels, month_season["Revenue"] / 1e3, color=cols_m, width=0.62)
ax_sea.set_title(f"Monthly Seasonality (Nov Peak ${month_season.loc[11, 'Revenue']/1e3:,.0f}K vs Feb ${month_season.loc[2, 'Revenue']/1e3:,.0f}K)")
ax_sea.set_ylabel("4-Year Revenue ($K)")

# Row 2 Left (2 cols): Regional Revenue + Lead Time
ax_reg = fig.add_subplot(gs[2, :2])
bars_r = ax_reg.barh(region_df.index, region_df["Revenue"] / 1e3, color=[PALETTE["navy"], PALETTE["sky"], PALETTE["teal"], PALETTE["slate"]], height=0.55)
ax_reg.invert_yaxis()
ax_reg.set_xlim(0, 1080)
ax_reg.set_title("Regional Sales & Average Order Value")
ax_reg.set_xlabel("Revenue ($K)")
for b, (_, r) in zip(bars_r, region_df.iterrows()):
    ax_reg.text(b.get_width() + 12, b.get_y() + b.get_height() / 2, f"${r['Revenue']/1e3:,.1f}K ({r['Rev_Share_%']:.1f}%) | ${r['AOV']:,.0f} AOV", va="center", fontsize=8.2)

# Row 2 Right (2 cols): Top 7 Sub-Categories
ax_topsub = fig.add_subplot(gs[2, 2:])
top7_sub = sub_df.head(7)
bars_ts = ax_topsub.barh(top7_sub["Sub_Category"], top7_sub["Revenue"] / 1e3, color=[cat_color_map[c] for c in top7_sub["Category"]], height=0.58)
ax_topsub.invert_yaxis()
ax_topsub.set_xlim(0, 430)
ax_topsub.set_title(f"Top 7 Sub-Categories ({top7_sub['Rev_Share_%'].sum():.1f}% of Revenue)")
ax_topsub.set_xlabel("Revenue ($K)")
for b, (_, r) in zip(bars_ts, top7_sub.iterrows()):
    ax_topsub.text(b.get_width() + 5, b.get_y() + b.get_height() / 2, f"${r['Revenue']/1e3:,.1f}K ({r['Rev_Share_%']:.1f}%)", va="center", fontsize=8.5)

plt.savefig(OUT_DIR / "04_executive_sales_dashboard.png", bbox_inches="tight")
plt.show()
"""
    )

    md(
        """
### 6.2 5 Tactical Improvements for Alfido Tech's Sales & Offerings

1. **Reverse the -14.2% AOV Slide via Office-to-Tech Cross-Sell Bundles:** While orders surged +75.4% (2015–2018), AOV declined from `$506.41` to `$434.71`, driven by high-volume, low-ticket Office Supplies (`Binders $134`, `Paper $57`, `Fasteners $14`). Bundle top-volume **Office Supplies** items with **Technology** (`Phones`, `Accessories`, `Copiers`) and **Chairs** to pull AOV back above `$480`.
2. **Rationalize Long-Tail SKUs & Spotlight Top Pareto Winners (`22.1%` SKUs = `80%` Revenue):** Out of `1,861` SKUs, just `412` generate `80%` of revenue (and `Canon imageCLASS 2200` alone drives `$61.6K` across 5 orders). Audit slow-moving bottom-tier SKUs (`Fasteners` `$3.0K`, `Labels` `$12.3K`, single-sale items under `$10`) for catalog pruning or minimum-order thresholds while dedicating inventory protection to top 412 A-tier SKUs.
3. **Shift Marketing & Fulfillment Spend Ahead of the Sep–Dec Peak (`51.8%` of Sales) & Smooth Q1 Troughs:** Over half of annual revenue lands in Sep–Dec (`Q4` alone = `38.5%`, peaking in Nov at `$350.2K`), while Jan–Feb drops nearly 6× (`$59.4K` in Feb). Front-load inventory/carrier capacity in August, and deploy **Q1 Corporate Refresh Promotions** targeting `Corporate` (`30.4%`) and `Home Office` (`18.8%`) buyers during Jan–Feb.
4. **Launch Targeted Regional Expansion in Underpenetrated South (`17.2%`) & Mid-Tier States:** `West` (`31.4%`) and `East` (`29.6%`) drive `61.0%` of revenue—heavily reliant on CA, NY, and TX (`40.7%`). Run localized B2B/Corporate outreach in lagging **South** and **Central** metros (excluding zero-scale micro-states like ND/WV/ME unless digitally fulfilled) and shorten Central's `4.07`-day average shipping lead time.
5. **Instrument COGS, Margin, Discount & Funnel Conversion Telemetry:** The current sales export lacks `Profit`, `Discount`, `Quantity`, and `Web Conversion` logs—creating blind spots where high-revenue categories (`Tables $202.8K`, `Bookcases $113.8K`, heavily discounted `Binders`) may erode net profit. Integrate ERP unit-cost & promo fields plus web-analytics conversion events alongside `Postal_Code` validation (`05401` Burlington, VT) and duplicate-order guards (`Row_ID 3407`).
"""
    )

    code(
        """
# Export exact verified Task 2 metrics for PDF & HTML dashboard synchronization
top7_share = float(sub_df.head(7)["Rev_Share_%"].sum())

summary_payload = {
    "dataset": {
        "file": "superstore_final_dataset.csv",
        "encoding": "latin1",
        "raw_rows": raw_rows,
        "exact_duplicates_removed": exact_dup_count,
        "clean_rows": total_lines,
        "columns": int(df_raw.shape[1]),
        "missing_postal_fixed": missing_postal_count,
        "date_min": str(df["Order_Date_dt"].min().date()),
        "date_max": str(df["Order_Date_dt"].max().date()),
        "total_revenue": round(total_revenue, 2),
        "raw_revenue": round(raw_sales, 2),
        "total_orders": total_orders,
        "unique_customers": unique_customers,
        "unique_product_ids": unique_products,
        "unique_product_names": int(df["Product_Name"].nunique()),
        "aov_mean": round(aov_mean, 2),
        "aov_median": round(aov_median, 2),
        "line_mean": round(line_mean, 2),
        "line_median": round(line_median, 2),
        "items_per_order": round(items_per_order, 2),
        "repeat_cust_pct": round(repeat_cust_pct, 2),
        "mean_orders_per_cust": round(mean_orders_per_cust, 2),
        "avg_lead_days": round(float(df["Lead_Days"].mean()), 2),
        "median_lead_days": float(df["Lead_Days"].median()),
        "q4_share_pct": round(q4_share_pct, 2),
        "sep_dec_share_pct": round(sep_dec_share_pct, 2),
        "pareto_50_skus": n_50_skus,
        "pareto_50_pct": round(n_50_skus / len(prod_df) * 100, 1),
        "pareto_80_skus": n_80_skus,
        "pareto_80_pct": round(n_80_skus / len(prod_df) * 100, 1),
        "top3_states_share_pct": round(top3_states_share, 2),
        "top7_subcat_share_pct": round(top7_share, 2),
    },
    "yoy": [
        {
            "year": int(yr),
            "revenue": round(float(r["Revenue"]), 2),
            "orders": int(r["Orders"]),
            "line_items": int(r["Line_Items"]),
            "customers": int(r["Customers"]),
            "aov": round(float(r["AOV"]), 2),
            "rev_yoy_pct": None if pd.isna(r["Rev_YoY_%"]) else round(float(r["Rev_YoY_%"]), 2),
            "ord_yoy_pct": None if pd.isna(r["Ord_YoY_%"]) else round(float(r["Ord_YoY_%"]), 2),
        }
        for yr, r in yoy_df.iterrows()
    ],
    "monthly_seasonality": [
        {
            "month": int(m),
            "month_name": str(r["Month_Name"]),
            "revenue": round(float(r["Revenue"]), 2),
            "orders": int(r["Orders"]),
            "rev_share_pct": round(float(r["Rev_Share_%"]), 2),
        }
        for m, r in month_season.iterrows()
    ],
    "monthly_timeseries": [
        {
            "ym": str(dt.strftime("%Y-%m")),
            "revenue": round(float(r["Revenue"]), 2),
            "orders": int(r["Orders"]),
        }
        for dt, r in monthly_ts.iterrows()
    ],
    "regions": [
        {
            "region": reg,
            "revenue": round(float(r["Revenue"]), 2),
            "rev_share_pct": round(float(r["Rev_Share_%"]), 2),
            "orders": int(r["Orders"]),
            "customers": int(r["Customers"]),
            "aov": round(float(r["AOV"]), 2),
            "avg_lead_days": round(float(r["Avg_Lead_Days"]), 2),
        }
        for reg, r in region_df.iterrows()
    ],
    "segments": [
        {
            "segment": seg,
            "revenue": round(float(r["Revenue"]), 2),
            "rev_share_pct": round(float(r["Rev_Share_%"]), 2),
            "orders": int(r["Orders"]),
            "customers": int(r["Customers"]),
            "aov": round(float(r["AOV"]), 2),
        }
        for seg, r in seg_df.iterrows()
    ],
    "ship_modes": [
        {
            "ship_mode": sm,
            "revenue": round(float(r["Revenue"]), 2),
            "orders": int(r["Orders"]),
            "order_share_pct": round(float(r["Order_Share_%"]), 2),
            "avg_lead_days": round(float(r["Avg_Lead_Days"]), 2),
        }
        for sm, r in ship_df.iterrows()
    ],
    "categories": [
        {
            "category": cat,
            "revenue": round(float(r["Revenue"]), 2),
            "rev_share_pct": round(float(r["Rev_Share_%"]), 2),
            "line_items": int(r["Line_Items"]),
            "orders": int(r["Orders"]),
            "mean_line": round(float(r["Mean_Line"]), 2),
        }
        for cat, r in cat_df.iterrows()
    ],
    "sub_categories": [
        {
            "category": str(r["Category"]),
            "sub_category": str(r["Sub_Category"]),
            "revenue": round(float(r["Revenue"]), 2),
            "rev_share_pct": round(float(r["Rev_Share_%"]), 2),
            "line_items": int(r["Line_Items"]),
            "mean_line": round(float(r["Mean_Line"]), 2),
        }
        for _, r in sub_df.iterrows()
    ],
    "top10_products": top10_products[["Product_ID", "Product_Name", "Category", "Sub_Category", "Revenue", "Orders", "Rev_Share_%"]].round(2).to_dict(orient="records"),
    "bottom10_products": bot10_products[["Product_ID", "Product_Name", "Category", "Sub_Category", "Revenue", "Orders"]].round(2).to_dict(orient="records"),
    "top10_states": top10_states.round(2).to_dict(orient="records"),
    "bottom10_states": bot10_states.round(2).to_dict(orient="records"),
    "region_category_cube": (
        df.groupby(["Year", "Region", "Category", "Segment"])
        .agg(Revenue=("Sales", "sum"), Orders=("Order_ID", "nunique"), Line_Items=("Row_ID", "count"))
        .reset_index()
        .round(2)
        .to_dict(orient="records")
    ),
}

with open(OUT_DIR / "task2_summary.json", "w", encoding="utf-8") as f:
    json.dump(summary_payload, f, indent=2)

print("Saved outputs/task2_summary.json and 4 high-DPI Task 2 visualizations successfully.")
"""
    )

    nb["cells"] = cells
    nb["metadata"]["kernelspec"] = {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3",
    }
    nb_path = Path(__file__).parent / "Alfido_Sales_Performance_Analysis.ipynb"
    with open(nb_path, "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print(f"Wrote notebook: {nb_path} ({len(cells)} cells)")
    return nb_path


if __name__ == "__main__":
    build_notebook()
