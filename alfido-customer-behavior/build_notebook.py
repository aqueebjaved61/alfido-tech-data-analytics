"""Build the Alfido Tech Customer Behavior Analysis Jupyter Notebook."""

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
# Alfido Tech — Customer Behavior Analysis (Beginner Level Tasks + Task 1)

**Dataset:** [Kaggle — Customer Behavior Analysis](https://www.kaggle.com/datasets/bhanupratapbiswas/customer-behavior-analysis)  
**Deliverables Covered:**
1. **Beginner Level Tasks:** Dataset ingestion & schema inspection, descriptive summary statistics (`mean`, `median`, `mode`, missing values, data types), **core visualizations** (bar chart, line chart, histogram, pie/donut chart), and a **one-page executive summary with 3 actionable insights**.
2. **Task 1 — Customer Behavior Analysis:** Data cleaning & anomaly audit, feature engineering, **RFM Scoring + K-Means Customer Segmentation**, purchase pattern & cohort retention analysis, churn/dormancy risk quantification, and **5 actionable business recommendations** for Alfido Tech.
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
import seaborn as sns
from scipy import stats
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

warnings.filterwarnings("ignore")

sns.set_theme(style="whitegrid", context="notebook")
PALETTE = {
    "navy": "#1B365D",
    "teal": "#008080",
    "amber": "#D97706",
    "coral": "#DC2626",
    "slate": "#64748B",
    "sky": "#2563EB",
    "emerald": "#059669",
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
})

DATA_DIR = Path("data")
OUT_DIR = Path("outputs")
OUT_DIR.mkdir(parents=True, exist_ok=True)
"""
    )

    md(
        """
---
## Part 1: Beginner Level Tasks — Dataset Audit, Summary Statistics & Core Visualizations

### 1.1 Dual-File Comparison & Dataset Selection
The Kaggle archive contains two 250,000-row transaction CSVs:
- `ecommerce_customer_data_custom_ratios.csv` (250,000 rows × 13 columns)
- `ecommerce_customer_data_large.csv` (250,000 rows × 13 columns)

Below we audit both files side-by-side to document why `ecommerce_customer_data_custom_ratios.csv` is selected as the primary analytical dataset.
"""
    )

    code(
        """
file_audit_rows = []
datasets = {}
for fname in ["ecommerce_customer_data_custom_ratios.csv", "ecommerce_customer_data_large.csv"]:
    fpath = DATA_DIR / fname
    temp = pd.read_csv(fpath)
    datasets[fname] = temp
    cat_shares = (temp["Product Category"].value_counts(normalize=True) * 100).round(1).to_dict()
    pay_shares = (temp["Payment Method"].value_counts(normalize=True) * 100).round(1).to_dict()
    file_audit_rows.append({
        "File": fname,
        "Rows": len(temp),
        "Columns": temp.shape[1],
        "Unique_Customers": int(temp["Customer ID"].nunique()),
        "Missing_Returns": int(temp["Returns"].isnull().sum()),
        "Duplicate_Rows": int(temp.duplicated().sum()),
        "Payment_Methods": ", ".join(f"{k} ({v}%)" for k, v in pay_shares.items()),
        "Category_Mix": ", ".join(f"{k} ({v}%)" for k, v in cat_shares.items()),
    })

file_audit_df = pd.DataFrame(file_audit_rows)
display(file_audit_df)

df_raw = datasets["ecommerce_customer_data_custom_ratios.csv"].copy()
print(f"Primary dataset loaded: {df_raw.shape[0]:,} transactions x {df_raw.shape[1]} columns")
"""
    )

    md(
        """
**Selection Rationale:** `ecommerce_customer_data_large.csv` uses an artificial uniform split (~25% per category, ~33.3% per payment method across 3 methods). `ecommerce_customer_data_custom_ratios.csv` models realistic business skew (**Clothing 30.0%, Books 30.0%, Electronics 20.1%, Home 19.9%**) and includes four payment rails (**Credit Card 40.2%, PayPal 29.9%, Cash 20.0%, Crypto 9.9%**), making it far richer for business segmentation.

### 1.2 Beginner Summary Statistics (Data Types, Mean, Median, Mode & Missing Values)
"""
    )

    code(
        """
summary_rows = []
for col in df_raw.columns:
    s = df_raw[col]
    missing_cnt = int(s.isnull().sum())
    missing_pct = round(missing_cnt / len(df_raw) * 100, 2)
    mode_val = s.mode(dropna=True).iloc[0] if not s.mode(dropna=True).empty else None
    is_num = pd.api.types.is_numeric_dtype(s)
    summary_rows.append({
        "Column": col,
        "Dtype": str(s.dtype),
        "Non_Null": int(s.notnull().sum()),
        "Missing_Count": missing_cnt,
        "Missing_%": missing_pct,
        "Unique_Values": int(s.nunique(dropna=True)),
        "Mean": round(float(s.mean()), 2) if is_num else "N/A",
        "Median": round(float(s.median()), 2) if is_num else "N/A",
        "Mode": str(mode_val),
        "Min": round(float(s.min()), 2) if is_num else str(s.min()),
        "Max": round(float(s.max()), 2) if is_num else str(s.max()),
    })

beginner_stats_df = pd.DataFrame(summary_rows)
display(beginner_stats_df)
"""
    )

    md(
        """
### 1.3 Beginner Level Visualizations (Bar Chart, Line Chart, Histogram & Pie/Donut Chart)
Below we generate four foundational visual summaries covering Product Category volume/revenue (Bar), Monthly Revenue Trend (Line, flagging the partial Sept 1–15, 2023 cutoff), Total Purchase Amount Distribution (Histogram), and Payment Method Share (Donut/Pie).
"""
    )

    code(
        """
df_viz = df_raw.copy()
df_viz["Purchase Date"] = pd.to_datetime(df_viz["Purchase Date"])
df_viz["YearMonth"] = df_viz["Purchase Date"].dt.to_period("M").dt.to_timestamp()

fig, axes = plt.subplots(2, 2, figsize=(15, 10))
fig.suptitle("Beginner Level EDA: Core Dataset Overview (250,000 Transactions)", fontsize=15, fontweight="bold", y=0.98)

# 1. Bar Chart: Product Category Revenue & Order Count
ax = axes[0, 0]
cat_summary = (
    df_viz.groupby("Product Category")
    .agg(Orders=("Customer ID", "count"), Revenue=("Total Purchase Amount", "sum"))
    .sort_values("Revenue", ascending=False)
)
bars = ax.bar(cat_summary.index, cat_summary["Revenue"] / 1e6, color=[PALETTE["navy"], PALETTE["sky"], PALETTE["teal"], PALETTE["amber"]], width=0.58)
ax.set_title("Bar Chart: Total Revenue & Orders by Product Category")
ax.set_ylabel("Total Revenue ($ Millions)")
ax.set_ylim(0, cat_summary["Revenue"].max() / 1e6 * 1.22)
for bar, (cat, row) in zip(bars, cat_summary.iterrows()):
    ax.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + 3,
        f"${row['Revenue']/1e6:.1f}M\\n({row['Orders']:,} orders)",
        ha="center", va="bottom", fontsize=9, fontweight="bold", color="#1E293B"
    )

# 2. Line Chart: Monthly Revenue Trend (Flagging partial Sept 2023)
ax = axes[0, 1]
monthly = (
    df_viz.groupby("YearMonth")
    .agg(Orders=("Customer ID", "count"), Revenue=("Total Purchase Amount", "sum"))
    .sort_index()
)
full_months = monthly.iloc[:-1]
partial_month = monthly.iloc[-2:]
ax.plot(full_months.index, full_months["Revenue"] / 1e6, color=PALETTE["navy"], linewidth=2.2, marker="o", markersize=3.5, label="Full Months (Jan 2020 - Aug 2023)")
ax.plot(partial_month.index, partial_month["Revenue"] / 1e6, color=PALETTE["coral"], linewidth=2.2, linestyle="--", marker="o", markersize=5, label="Partial Month (Sep 1-15, 2023)")
ax.annotate(
    "Sep 2023 partial cutoff\\n(15 days: $7.38M)",
    xy=(monthly.index[-1], monthly["Revenue"].iloc[-1] / 1e6),
    xytext=(pd.Timestamp("2022-05-01"), 9.3),
    arrowprops=dict(arrowstyle="->", color=PALETTE["coral"], lw=1.3),
    fontsize=8.5, fontweight="bold", color=PALETTE["coral"],
    bbox=dict(boxstyle="round,pad=0.3", fc="#FEF2F2", ec=PALETTE["coral"], alpha=0.95)
)
ax.set_title("Line Chart: Monthly Revenue Trend (2020-2023)")
ax.set_ylabel("Monthly Revenue ($ Millions)")
ax.set_ylim(5, 18.5)
ax.legend(loc="lower left", fontsize=8.5, frameon=True)

# 3. Histogram: Total Purchase Amount Distribution
ax = axes[1, 0]
sns.histplot(df_viz["Total Purchase Amount"], bins=35, kde=True, color=PALETTE["teal"], edgecolor="white", alpha=0.75, ax=ax)
mean_amt = df_viz["Total Purchase Amount"].mean()
med_amt = df_viz["Total Purchase Amount"].median()
ax.axvline(mean_amt, color=PALETTE["coral"], linestyle="--", linewidth=1.8, label=f"Mean: ${mean_amt:,.0f}")
ax.axvline(med_amt, color=PALETTE["amber"], linestyle=":", linewidth=2.2, label=f"Median: ${med_amt:,.0f}")
ax.set_title("Histogram: Order Total Purchase Amount Distribution")
ax.set_xlabel("Total Purchase Amount ($)")
ax.set_ylabel("Transaction Count")
ax.legend(fontsize=9)

# 4. Pie / Donut Chart: Payment Method Distribution
ax = axes[1, 1]
pay_counts = df_viz["Payment Method"].value_counts()
colors_pie = [PALETTE["navy"], PALETTE["sky"], PALETTE["teal"], PALETTE["amber"]]
wedges, texts, autotexts = ax.pie(
    pay_counts.values,
    labels=pay_counts.index,
    autopct="%1.1f%%",
    startangle=140,
    colors=colors_pie,
    pctdistance=0.78,
    wedgeprops=dict(width=0.45, edgecolor="white", linewidth=2),
)
for autotext in autotexts:
    autotext.set_color("white")
    autotext.set_fontweight("bold")
    autotext.set_fontsize(9)
ax.set_title("Donut Chart: Payment Method Share (250k Orders)")

plt.tight_layout(rect=[0, 0, 1, 0.95])
plt.savefig(OUT_DIR / "01_beginner_eda_summary.png", bbox_inches="tight")
plt.show()
"""
    )

    md(
        """
### 1.4 Beginner Level One-Page Summary — 3 Actionable Insights for Alfido Tech
1. **Focus Merchandising & Inventory on Clothing & Books (~60% of Revenue):** Together, Clothing (`30.02%`, `$204.53M`) and Books (`29.96%`, `$204.94M`) generate `$409.47M` (`60.10%` of total `$681.34M` revenue), while Electronics (`20.07%`) and Home (`19.94%`) trail evenly. Expanding cross-category bundles between Clothing/Books and higher-ticket Electronics/Home can lift basket breadth.
2. **Optimize Digital Checkout & Track Crypto Niche Behavior:** Credit Card (`40.19%`) and PayPal (`29.93%`) handle **70.12%** of all transactions, while Cash (`19.96%`) and Crypto (`9.91%`) remain significant. Prioritizing 1-click PayPal/Card checkout speed and targeted Crypto-user perks protects top-line conversion.
3. **Fix Order-Total & Return Telemetry Gaps Before Modeling:** `Customer Age` and `Age` are 100% duplicate columns, `Returns` is missing in **47,596 rows (19.04%)**, and `Total Purchase Amount` (`$100–$5,350`, mean `$2,725`) matches `Product Price × Quantity` in only `48` out of `250,000` rows. Enforcing line-item reconciliation and mandatory return status logging eliminates critical blind spots.
"""
    )

    md(
        """
---
## Part 2: Task 1 — Data Cleaning, Anomaly Audit & Feature Engineering

### 2.1 Rigorous Data Cleaning Pipeline
Let's run systematic quality checks and fix schema anomalies without distorting real business signals:
1. Convert `Purchase Date` from `object` to `datetime64[ns]` and verify zero out-of-range timestamps.
2. Verify `Age == Customer Age` (`0` mismatches across 250,000 rows) and drop the redundant `Customer Age` column.
3. Audit `Total Purchase Amount` vs `Product Price * Quantity`: document that only `48` rows match `Price * Qty`, confirming `Total Purchase Amount` represents an independent order-level basket total rather than single SKU `Price * Qty`. Keep `Total Purchase Amount` intact as true revenue and compute `Line_Item_Value = Product Price * Quantity` for audit transparency.
4. Handle `47,596` missing values (`19.04%`) in `Returns`: because observed non-null returns split almost `50/50` (`0.0`: 101,635; `1.0`: 100,769), imputing `0` would artificially depress return rates by ~10 percentage points. Instead, we create `Return_Status` (`No Return`, `Returned`, `Unknown`) and `Return_Missing_Flag` (`1` if null, else `0`), preserving exact missingness.
5. Validate customer-level attribute consistency (`Gender`, `Age`, `Customer Name`, `Churn` per `Customer ID`).
"""
    )

    code(
        """
df = df_raw.copy()

# 1. Timestamp conversion & temporal features
df["Purchase Date"] = pd.to_datetime(df["Purchase Date"])
df["Year"] = df["Purchase Date"].dt.year
df["Month"] = df["Purchase Date"].dt.month
df["YearMonth"] = df["Purchase Date"].dt.to_period("M").astype(str)
df["DayOfWeek"] = df["Purchase Date"].dt.day_name()
df["Quarter"] = df["Purchase Date"].dt.to_period("Q").astype(str)

# 2. Verify and remove exact duplicate Age column
age_mismatches = int((df["Age"] != df["Customer Age"]).sum())
print(f"Age vs Customer Age mismatches: {age_mismatches}")
df = df.drop(columns=["Customer Age"])

# 3. Audit Price * Quantity vs Total Purchase Amount
df["Line_Item_Value"] = df["Product Price"] * df["Quantity"]
exact_price_qty_matches = int((df["Total Purchase Amount"] == df["Line_Item_Value"]).sum())
print(f"Exact matches (Total Purchase Amount == Product Price * Quantity): {exact_price_qty_matches} / {len(df):,}")

# 4. Preserve Returns missingness explicitly
df["Return_Missing_Flag"] = df["Returns"].isnull().astype(int)
df["Return_Status"] = df["Returns"].map({0.0: "No Return", 1.0: "Returned"}).fillna("Unknown")

# 5. Customer-level consistency check
cust_consistency = df.groupby("Customer ID").agg(
    n_churn=("Churn", "nunique"),
    n_gender=("Gender", "nunique"),
    n_age=("Age", "nunique"),
    n_name=("Customer Name", "nunique"),
)
print("Max unique attributes per Customer ID (should all be 1):")
print(cust_consistency.max().to_dict())
print(f"Cleaned dataset shape: {df.shape[0]:,} rows x {df.shape[1]} columns")
"""
    )

    md(
        """
### 2.2 Customer-Level Feature Engineering (RFM + Behavioral & Risk Signals)
We aggregate the 250,000 transactions into **49,673 unique customer profiles** using vectorized operations:
- **Recency (`Recency`):** Days from a customer's last purchase to the snapshot reference date (`max(Purchase Date) + 1 day = 2023-09-16`).
- **Frequency (`Frequency`):** Total completed transactions per customer (`1` to `17`).
- **Monetary (`Monetary`):** Cumulative Lifetime Spend (`$110` to `$55,339`).
- **Behavioral Extras:** `AvgOrderValue`, `TenureDays`, `MeanInterPurchaseDays`, `ObservedReturnRate` (across known return rows), `MissingReturnShare`, `CategoryDiversity`, `FavoriteCategory`, `FavoritePayment`, `AgeBand`, and `Dormant_365_Flag` (`Recency > 365 days`).
"""
    )

    code(
        """
ref_date = df["Purchase Date"].max() + pd.Timedelta(days=1)

# Inter-purchase gaps (vectorized)
df_sorted = df.sort_values(["Customer ID", "Purchase Date"]).copy()
df_sorted["InterPurchaseDays"] = (
    df_sorted.groupby("Customer ID")["Purchase Date"].diff().dt.total_seconds() / 86400.0
)

# Dominant category & payment per customer (vectorized mode)
fav_cat = (
    df.groupby(["Customer ID", "Product Category"]).size()
    .reset_index(name="cnt")
    .sort_values(["Customer ID", "cnt", "Product Category"], ascending=[True, False, True])
    .drop_duplicates("Customer ID")
    .set_index("Customer ID")["Product Category"]
    .rename("FavoriteCategory")
)
fav_pay = (
    df.groupby(["Customer ID", "Payment Method"]).size()
    .reset_index(name="cnt")
    .sort_values(["Customer ID", "cnt", "Payment Method"], ascending=[True, False, True])
    .drop_duplicates("Customer ID")
    .set_index("Customer ID")["Payment Method"]
    .rename("FavoritePayment")
)

cust_df = df_sorted.groupby("Customer ID").agg(
    CustomerName=("Customer Name", "first"),
    Gender=("Gender", "first"),
    Age=("Age", "first"),
    Churn=("Churn", "first"),
    FirstPurchase=("Purchase Date", "min"),
    LastPurchase=("Purchase Date", "max"),
    Frequency=("Purchase Date", "count"),
    Monetary=("Total Purchase Amount", "sum"),
    AvgOrderValue=("Total Purchase Amount", "mean"),
    AvgUnitPrice=("Product Price", "mean"),
    TotalUnits=("Quantity", "sum"),
    ObservedReturnRate=("Returns", "mean"),
    MissingReturnShare=("Return_Missing_Flag", "mean"),
    CategoryDiversity=("Product Category", "nunique"),
    MeanInterPurchaseDays=("InterPurchaseDays", "mean"),
)

cust_df["Recency"] = (ref_date - cust_df["LastPurchase"]).dt.days
cust_df["TenureDays"] = (cust_df["LastPurchase"] - cust_df["FirstPurchase"]).dt.days
cust_df["Dormant_365_Flag"] = (cust_df["Recency"] > 365).astype(int)
cust_df["Churned_Monetary"] = cust_df["Monetary"] * cust_df["Churn"]
cust_df["AgeBand"] = pd.cut(
    cust_df["Age"],
    bins=[17, 25, 35, 45, 55, 70],
    labels=["18-25", "26-35", "36-45", "46-55", "56-70"],
)
cust_df = cust_df.join(fav_cat).join(fav_pay).reset_index()

print(f"Engineered customer table: {cust_df.shape[0]:,} customers x {cust_df.shape[1]} features")
display(cust_df[["Recency", "Frequency", "Monetary", "AvgOrderValue", "TenureDays", "ObservedReturnRate", "Age", "Churn"]].describe().round(2))
"""
    )

    md(
        """
### 2.3 Demographic, Return & Channel Drivers Audit
Before segmenting customers, we test which demographic and behavioral variables statistically differentiate spend, returns, and churn.
"""
    )

    code(
        """
r_age_amt, p_age_amt = stats.pearsonr(df["Age"], df["Total Purchase Amount"])
ct_gender_churn = pd.crosstab(cust_df["Gender"], cust_df["Churn"])
chi2_g, p_g, _, _ = stats.chi2_contingency(ct_gender_churn)
ct_age_churn = pd.crosstab(cust_df["AgeBand"], cust_df["Churn"])
chi2_a, p_a, _, _ = stats.chi2_contingency(ct_age_churn)

age_summary = (
    cust_df.groupby("AgeBand", observed=False)
    .agg(
        Customers=("Customer ID", "count"),
        Mean_LTV=("Monetary", "mean"),
        Mean_AOV=("AvgOrderValue", "mean"),
        Mean_Freq=("Frequency", "mean"),
        Churn_Rate=("Churn", "mean"),
    )
    .round(4)
)
display(age_summary)
print(f"Age vs Total Purchase Amount (order level): r = {r_age_amt:.4f}, p = {p_age_amt:.2e}")
print(f"Gender vs Churn (customer level): chi2 = {chi2_g:.3f}, p = {p_g:.4f}")
print(f"AgeBand vs Churn (customer level): chi2 = {chi2_a:.3f}, p = {p_a:.4f}")

fig, axes = plt.subplots(1, 3, figsize=(16.5, 5.2))
fig.suptitle("Demographic Spend Lift, Return Telemetry & Channel Stability (2020-2023)", fontsize=14, fontweight="bold", y=1.03)

# Plot 1: Age Band vs Mean AOV & Churn Rate
ax1 = axes[0]
x_pos = np.arange(len(age_summary))
bars = ax1.bar(x_pos, age_summary["Mean_AOV"], color=PALETTE["navy"], width=0.52, alpha=0.88, label="Mean Order Value ($)")
ax1.set_xticks(x_pos)
ax1.set_xticklabels(age_summary.index)
ax1.set_ylabel("Mean Order Value ($)", color=PALETTE["navy"])
ax1.set_ylim(2400, 2960)
ax1.set_title("Age Band: Order Spend vs. Churn Rate")
for b, v in zip(bars, age_summary["Mean_AOV"]):
    ax1.text(b.get_x() + b.get_width() / 2, v + 14, f"${v:,.0f}", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=PALETTE["navy"])

ax1_twin = ax1.twinx()
ax1_twin.plot(x_pos, age_summary["Churn_Rate"] * 100, color=PALETTE["coral"], marker="o", linewidth=2.2, label="Churn Rate (%)")
ax1_twin.set_ylabel("Churn Rate (%)", color=PALETTE["coral"])
ax1_twin.set_ylim(18.0, 22.8)
ax1_twin.spines["top"].set_visible(False)

# Plot 2: Return Status Breakdown & Churn Rate
ax2 = axes[1]
ret_summary = df.groupby("Return_Status").agg(Orders=("Customer ID", "count"), Churn_Rate=("Churn", "mean")).reindex(["No Return", "Returned", "Unknown"])
bars2 = ax2.bar(ret_summary.index, ret_summary["Orders"] / 1e3, color=[PALETTE["emerald"], PALETTE["amber"], PALETTE["slate"]], width=0.55)
ax2.set_title("Return Telemetry Audit (19.0% Missing)")
ax2.set_ylabel("Transactions (Thousands)")
ax2.set_ylim(0, 128)
for b, (status, row) in zip(bars2, ret_summary.iterrows()):
    pct = row["Orders"] / len(df) * 100
    ax2.text(b.get_x() + b.get_width() / 2, b.get_height() + 2, f"{int(row['Orders']):,}\\n({pct:.1f}% | Churn {row['Churn_Rate']*100:.1f}%)", ha="center", va="bottom", fontsize=8.5)

# Plot 3: Yearly Payment Method Stability (%)
ax3 = axes[2]
pay_yr = pd.crosstab(df["Year"], df["Payment Method"], normalize="index") * 100
pay_yr[["Credit Card", "PayPal", "Cash", "Crypto"]].plot(
    kind="bar", stacked=True, ax=ax3,
    color=[PALETTE["navy"], PALETTE["sky"], PALETTE["teal"], PALETTE["amber"]],
    width=0.58
)
ax3.set_title("Payment Method Mix Stability (2020-2023)")
ax3.set_ylabel("Share of Orders (%)")
ax3.set_xlabel("Year")
ax3.set_ylim(0, 115)
ax3.legend(loc="upper center", ncol=2, fontsize=8, frameon=True)
ax3.tick_params(axis="x", rotation=0)

plt.tight_layout()
plt.savefig(OUT_DIR / "02_demographic_return_drivers.png", bbox_inches="tight")
plt.show()
"""
    )

    md(
        """
**Key Takeaways from Feature Audit:**
- **Age–Spend Gradient (`p = 2.32e-148`):** Average order value rises monotonically with age from **`$2,614` (`18–25`)** to **`$2,817` (`56–70`)**, creating a **+7.55% Lifetime Spend gap** (`$13,183` vs `$14,178`) even though purchase frequency is virtually flat (`~5.03` orders) across all cohorts. Meanwhile, `18–25` exhibits the highest churn rate (**20.92%** vs **19.75%** for `26–35`).
- **Missing Return Telemetry:** `19.04%` of orders lack return outcomes (`47,596` rows), while observed orders show a `49.79%` return rate.
- **Stable Channel Mix:** Payment preferences (Credit Card ~40%, PayPal ~30%, Cash ~20%, Crypto ~10%) remain remarkably steady from 2020 through 2023.

---
## Part 3: Customer Segmentation (RFM Scoring + K-Means Clustering)

### 3.1 RFM Quintile Scoring & K-Means Model Selection (`k = 2..6`)
We implement **both** classic business **RFM Quintile Scoring (1–5 scale)** and unsupervised **K-Means Clustering** on `log1p`-transformed, standardized `[Recency, Frequency, Monetary]`:
- `log1p` dampens right-skew in Recency and Monetary spend before Z-score standardization.
- We evaluate `k = 2..6` using Inertia (Elbow method) and Silhouette Score (`sample_size=10,000`, `random_state=42`).
"""
    )

    code(
        """
# 1. Rule-based RFM Quintile Scoring (1-5)
cust_df["R_Score"] = pd.qcut(cust_df["Recency"], q=5, labels=[5, 4, 3, 2, 1]).astype(int)
cust_df["F_Score"] = pd.qcut(cust_df["Frequency"].rank(method="first"), q=5, labels=[1, 2, 3, 4, 5]).astype(int)
cust_df["M_Score"] = pd.qcut(cust_df["Monetary"].rank(method="first"), q=5, labels=[1, 2, 3, 4, 5]).astype(int)
cust_df["RFM_Total"] = cust_df["R_Score"] + cust_df["F_Score"] + cust_df["M_Score"]

def assign_rfm_tier(row):
    r, f, m = row["R_Score"], row["F_Score"], row["M_Score"]
    if r >= 4 and f >= 4 and m >= 4:
        return "Champions"
    if f >= 4 and m >= 3:
        return "Loyal Customers"
    if r >= 4 and f <= 3:
        return "Recent / Potential Loyalists"
    if r <= 2 and (f >= 3 or m >= 3):
        return "At-Risk Value Buyers"
    return "Hibernating / Low Engagement"

cust_df["RFM_Tier"] = cust_df.apply(assign_rfm_tier, axis=1)

# 2. K-Means Clustering on log1p(RFM)
X_rfm = np.log1p(cust_df[["Recency", "Frequency", "Monetary"]].values)
X_scaled = StandardScaler().fit_transform(X_rfm)

eval_rows = []
for k in range(2, 7):
    km_tmp = KMeans(n_clusters=k, random_state=42, n_init=10)
    labels_tmp = km_tmp.fit_predict(X_scaled)
    sil_tmp = silhouette_score(X_scaled, labels_tmp, sample_size=10000, random_state=42)
    eval_rows.append({"k": k, "Inertia": round(float(km_tmp.inertia_), 1), "Silhouette": round(float(sil_tmp), 4)})

kmeans_eval_df = pd.DataFrame(eval_rows)
display(kmeans_eval_df)

# Fit k=4 for crisp 4-quadrant operational targeting
km4 = KMeans(n_clusters=4, random_state=42, n_init=10)
cust_df["Cluster_ID"] = km4.fit_predict(X_scaled)

raw_prof = cust_df.groupby("Cluster_ID")[["Recency", "Frequency", "Monetary"]].mean()
cluster_name_map = {}
for cid, row in raw_prof.iterrows():
    if row["Monetary"] == raw_prof["Monetary"].max():
        cluster_name_map[cid] = "High-Value Loyalists"
    elif row["Recency"] == raw_prof["Recency"].min():
        cluster_name_map[cid] = "Active Recent Champions"
    elif row["Monetary"] == raw_prof["Monetary"].min():
        cluster_name_map[cid] = "Dormant Low-Engagement"
    else:
        cluster_name_map[cid] = "Moderate Lapsing Core"

cust_df["Segment"] = cust_df["Cluster_ID"].map(cluster_name_map)
SEG_ORDER = ["High-Value Loyalists", "Active Recent Champions", "Moderate Lapsing Core", "Dormant Low-Engagement"]

segment_profile = (
    cust_df.groupby("Segment")
    .agg(
        Customers=("Customer ID", "count"),
        Mean_Recency=("Recency", "mean"),
        Median_Recency=("Recency", "median"),
        Mean_Freq=("Frequency", "mean"),
        Mean_Monetary=("Monetary", "mean"),
        Total_Revenue=("Monetary", "sum"),
        Mean_Age=("Age", "mean"),
        Observed_Return_Rate=("ObservedReturnRate", "mean"),
        Churn_Rate=("Churn", "mean"),
        Revenue_At_Risk=("Churned_Monetary", "sum"),
    )
    .reindex(SEG_ORDER)
)
segment_profile["Customer_Share_%"] = segment_profile["Customers"] / len(cust_df) * 100
segment_profile["Revenue_Share_%"] = segment_profile["Total_Revenue"] / segment_profile["Total_Revenue"].sum() * 100

display(segment_profile.round(2))
print("\\nCross-Tab: K-Means Segments vs. Rule-Based RFM Tiers (% within K-Means Segment):")
display((pd.crosstab(cust_df["Segment"], cust_df["RFM_Tier"], normalize="index") * 100).round(1))
"""
    )

    code(
        """
fig, axes = plt.subplots(1, 3, figsize=(17.5, 5.4))
fig.suptitle("Customer Segmentation: K-Means Selection, RFM Cluster Map & Revenue Concentration", fontsize=14, fontweight="bold", y=1.03)

# 1. Elbow + Silhouette dual axis
ax1 = axes[0]
ax1.plot(kmeans_eval_df["k"], kmeans_eval_df["Inertia"] / 1000, marker="o", color=PALETTE["navy"], linewidth=2.2, label="Inertia (Thousands)")
ax1.set_xlabel("Number of Clusters (k)")
ax1.set_ylabel("Inertia (Thousands)", color=PALETTE["navy"])
ax1.set_xticks(kmeans_eval_df["k"])
ax1.set_title("Elbow & Silhouette Evaluation (k = 2..6)")
ax1_t = ax1.twinx()
ax1_t.plot(kmeans_eval_df["k"], kmeans_eval_df["Silhouette"], marker="s", linestyle="--", color=PALETTE["amber"], linewidth=2.0, label="Silhouette Score")
ax1_t.set_ylabel("Silhouette Score", color=PALETTE["amber"])
ax1_t.axvline(4, color=PALETTE["coral"], linestyle=":", linewidth=1.6)
sil_k4 = float(kmeans_eval_df.loc[kmeans_eval_df["k"] == 4, "Silhouette"].iloc[0])
ax1_t.annotate(
    f"Selected: k=4\\n(Sil={sil_k4:.3f}, 4 action tiers)",
    xy=(4, sil_k4),
    xytext=(4.15, sil_k4 + 0.03),
    arrowprops=dict(arrowstyle="->", color=PALETTE["coral"], lw=1.2),
    fontsize=8.5, color=PALETTE["coral"], fontweight="bold",
    bbox=dict(boxstyle="round,pad=0.25", fc="#FEF2F2", ec=PALETTE["coral"], alpha=0.9)
)
ax1_t.spines["top"].set_visible(False)

# 2. Cluster Scatter (sampled 6,000 points for readability)
ax2 = axes[1]
sample_cust = cust_df.sample(6000, random_state=42)
seg_colors = {
    "High-Value Loyalists": PALETTE["navy"],
    "Active Recent Champions": PALETTE["emerald"],
    "Moderate Lapsing Core": PALETTE["amber"],
    "Dormant Low-Engagement": PALETTE["coral"],
}
for seg in SEG_ORDER:
    sub = sample_cust[sample_cust["Segment"] == seg]
    ax2.scatter(sub["Recency"], sub["Monetary"] / 1000, s=14, alpha=0.45, color=seg_colors[seg], label=seg)
ax2.set_title("Cluster Projection: Recency vs. Lifetime Spend")
ax2.set_xlabel("Recency (Days Since Last Purchase)")
ax2.set_ylabel("Lifetime Monetary Spend ($ Thousands)")
ax2.legend(fontsize=8, loc="upper right", frameon=True, markerscale=1.6)

# 3. Customer Share vs Revenue Share by Segment
ax3 = axes[2]
prof_plot = segment_profile.reindex(SEG_ORDER)
y_idx = np.arange(len(SEG_ORDER))
h = 0.36
ax3.barh(y_idx - h / 2, prof_plot["Customer_Share_%"], height=h, color=PALETTE["sky"], label="Customer Share (%)")
ax3.barh(y_idx + h / 2, prof_plot["Revenue_Share_%"], height=h, color=PALETTE["navy"], label="Revenue Share (%)")
ax3.set_yticks(y_idx)
ax3.set_yticklabels(SEG_ORDER, fontsize=9)
ax3.invert_yaxis()
ax3.set_xlabel("Share (%)")
ax3.set_xlim(0, 58)
ax3.set_title("Segment Headcount vs. Revenue Contribution")
for i, (c_sh, r_sh) in enumerate(zip(prof_plot["Customer_Share_%"], prof_plot["Revenue_Share_%"])):
    ax3.text(c_sh + 0.8, i - h / 2, f"{c_sh:.1f}%", va="center", fontsize=8.5, color=PALETTE["sky"], fontweight="bold")
    ax3.text(r_sh + 0.8, i + h / 2, f"{r_sh:.1f}%", va="center", fontsize=8.5, color=PALETTE["navy"], fontweight="bold")
ax3.legend(fontsize=8.5, loc="lower right", frameon=True)

plt.tight_layout()
plt.savefig(OUT_DIR / "03_rfm_kmeans_segments.png", bbox_inches="tight")
plt.show()
"""
    )

    md(
        """
### 3.2 Segment Profiles
- **High-Value Loyalists (`15,716` customers, `31.64%`):** Generate **`$315.38M` (`46.29%` of revenue)** with `7.10` avg orders and `$20,067` avg LTV. However, they carry a `19.89%` churn rate, putting **`$62.78M`** in revenue directly at risk.
- **Active Recent Champions (`8,936` customers, `17.99%`):** Generate **`$140.93M` (`20.68%` of revenue)** with ultra-fresh engagement (`29.1` avg days / `27` median days since last order) and `5.82` avg orders. Together with High-Value Loyalists, these top two tiers deliver **`66.98%` of all company revenue** from `49.63%` of customers.
- **Moderate Lapsing Core (`18,156` customers, `36.55%`):** Largest headcount segment (`$194.63M`, `28.57%` of revenue) averaging `4.03` orders and `333` days since last purchase — ideal for automated replenishment & win-back journeys.
- **Dormant Low-Engagement (`6,865` customers, `13.82%`):** Contribute only `4.46%` of revenue (`$30.40M`), averaging `1.95` orders and `510` days of inactivity.

---
## Part 4: Purchase Patterns, Cohort Retention & Churn/Dormancy Risk

### 4.1 Repeat Frequency, Inter-Purchase Timing & Cohort Retention Matrix
"""
    )

    code(
        """
first_year = df.groupby("Customer ID")["Year"].min().rename("CohortYear")
df_cohort = df.join(first_year, on="Customer ID")
cohort_counts = df_cohort.groupby(["CohortYear", "Year"])["Customer ID"].nunique().unstack(fill_value=0)
cohort_sizes = pd.Series({yr: cohort_counts.loc[yr, yr] for yr in cohort_counts.index})
cohort_retention = cohort_counts.div(cohort_sizes, axis=0) * 100

mask_lower = np.zeros_like(cohort_retention, dtype=bool)
for i in range(len(cohort_retention)):
    for j in range(i):
        mask_lower[i, j] = True

gaps_all = df_sorted["InterPurchaseDays"].dropna()
one_time_cnt = int((cust_df["Frequency"] == 1).sum())
one_time_pct = one_time_cnt / len(cust_df) * 100
print(f"One-time buyers (Freq=1): {one_time_cnt:,} ({one_time_pct:.2f}%), Repeat buyers (Freq>=2): {len(cust_df)-one_time_cnt:,} ({100-one_time_pct:.2f}%)")
print(f"Inter-purchase gap (days): mean={gaps_all.mean():.1f}, median={gaps_all.median():.1f}, IQR=[{gaps_all.quantile(0.25):.1f}, {gaps_all.quantile(0.75):.1f}]")

fig, axes = plt.subplots(1, 3, figsize=(17.5, 5.2))
fig.suptitle("Purchase Patterns & Multi-Year Retention Trends", fontsize=14, fontweight="bold", y=1.03)

# 1. Cohort Retention Heatmap
ax1 = axes[0]
sns.heatmap(
    cohort_retention, annot=True, fmt=".1f", cmap="YlGnBu", mask=mask_lower,
    cbar_kws={"label": "Active Retention (%)"}, vmin=0, vmax=100, linewidths=0.8, ax=ax1
)
ax1.set_title("Annual Cohort Retention (% Active Customers)\\n(2023 YTD = Jan 1 - Sep 15)")
ax1.set_ylabel("Acquisition Cohort Year (Cohort Size)")
ax1.set_yticklabels([f"{yr} (n={cohort_sizes[yr]:,})" for yr in cohort_retention.index], rotation=0)
ax1.set_xlabel("Purchase Activity Year")

# 2. Order Frequency Distribution
ax2 = axes[1]
freq_counts = cust_df["Frequency"].value_counts().sort_index()
ax2.bar(freq_counts.index, freq_counts.values, color=PALETTE["teal"], edgecolor="white")
ax2.axvline(cust_df["Frequency"].mean(), color=PALETTE["coral"], linestyle="--", linewidth=1.8, label=f"Mean: {cust_df['Frequency'].mean():.2f} orders")
ax2.set_title("Orders per Customer Distribution (96.6% Repeat)")
ax2.set_xlabel("Total Orders per Customer")
ax2.set_ylabel("Customer Count")
ax2.legend(fontsize=9)

# 3. Inter-Purchase Gap Histogram
ax3 = axes[2]
sns.histplot(gaps_all, bins=40, color=PALETTE["sky"], edgecolor="white", alpha=0.8, ax=ax3)
ax3.axvline(gaps_all.median(), color=PALETTE["amber"], linestyle="--", linewidth=2.0, label=f"Median Gap: {gaps_all.median():.1f} days")
ax3.axvline(gaps_all.mean(), color=PALETTE["coral"], linestyle=":", linewidth=2.0, label=f"Mean Gap: {gaps_all.mean():.1f} days")
ax3.set_title("Inter-Purchase Time Interval Distribution")
ax3.set_xlabel("Days Between Consecutive Orders")
ax3.set_ylabel("Order Transitions")
ax3.legend(fontsize=9)

plt.tight_layout()
plt.savefig(OUT_DIR / "04_purchase_patterns_retention.png", bbox_inches="tight")
plt.show()
"""
    )

    md(
        """
### 4.2 Decoupled Churn Audit & Two-Dimensional Retention Risk Matrix
A critical analytical discovery: customer-level correlations between the explicit `Churn` flag (`19.95%` transaction share / `20.02%` customer share) and `Recency` (`r = -0.0038`), `Frequency` (`r = -0.0037`), `Monetary` (`r = -0.0025`), and `ObservedReturnRate` (`r = 0.0045`) are near zero.

**Why this matters operationally:** Simple "inactivity-only" churn rules miss **7,436 recently active customers (`Recency <= 365 days`) who already carry `Churn = 1`** (representing **`$110.69M`** in spend!), while relying only on the `Churn` label misses **10,068 silent dormant buyers (`Recency > 365 days`, `Churn = 0`)** worth **`$102.98M`**. Combining both dimensions creates a practical **2×2 Churn & Dormancy Risk Matrix**.
"""
    )

    code(
        """
rfm_corr = cust_df[["Recency", "Frequency", "Monetary", "AvgOrderValue", "ObservedReturnRate", "Age", "Churn"]].corr()["Churn"].drop("Churn").round(4)
print("Customer-level Pearson correlation with Churn flag:")
print(rfm_corr)

cust_df["Risk_Quadrant"] = np.select(
    [
        (cust_df["Churn"] == 0) & (cust_df["Dormant_365_Flag"] == 0),
        (cust_df["Churn"] == 0) & (cust_df["Dormant_365_Flag"] == 1),
        (cust_df["Churn"] == 1) & (cust_df["Dormant_365_Flag"] == 0),
        (cust_df["Churn"] == 1) & (cust_df["Dormant_365_Flag"] == 1),
    ],
    [
        "Healthy Retained",
        "Silent Dormant (>365d, Churn=0)",
        "Active Churned Risk (<=365d, Churn=1)",
        "Dual-Risk Lost (>365d, Churn=1)",
    ],
    default="Unknown",
)

risk_matrix_df = (
    cust_df.groupby("Risk_Quadrant")
    .agg(
        Customers=("Customer ID", "count"),
        Revenue=("Monetary", "sum"),
        Mean_LTV=("Monetary", "mean"),
        Mean_Recency=("Recency", "mean"),
        Mean_Freq=("Frequency", "mean"),
    )
    .reindex([
        "Healthy Retained",
        "Silent Dormant (>365d, Churn=0)",
        "Active Churned Risk (<=365d, Churn=1)",
        "Dual-Risk Lost (>365d, Churn=1)",
    ])
)
risk_matrix_df["Customer_%"] = risk_matrix_df["Customers"] / len(cust_df) * 100
risk_matrix_df["Revenue_%"] = risk_matrix_df["Revenue"] / risk_matrix_df["Revenue"].sum() * 100
display(risk_matrix_df.round(2))

fig, axes = plt.subplots(1, 2, figsize=(15.5, 5.4))
fig.suptitle("Two-Dimensional Churn & Dormancy Risk Analysis", fontsize=14, fontweight="bold", y=1.03)

# Left: 2x2 Risk Quadrant Bar (Customers & Revenue $M)
ax1 = axes[0]
labels_q = ["Healthy\\nRetained", "Silent Dormant\\n(>365d, Churn=0)", "Active Churned\\n(<=365d, Churn=1)", "Dual-Risk Lost\\n(>365d, Churn=1)"]
colors_q = [PALETTE["emerald"], PALETTE["amber"], PALETTE["coral"], "#7F1D1D"]
bars_q = ax1.bar(labels_q, risk_matrix_df["Revenue"] / 1e6, color=colors_q, width=0.55)
ax1.set_title("Revenue Distribution Across 2x2 Churn & Dormancy Matrix")
ax1.set_ylabel("Historical Revenue ($ Millions)")
ax1.set_ylim(0, risk_matrix_df["Revenue"].max() / 1e6 * 1.22)
for b, (_, row) in zip(bars_q, risk_matrix_df.iterrows()):
    ax1.text(
        b.get_x() + b.get_width() / 2, b.get_height() + 8,
        f"${row['Revenue']/1e6:.1f}M ({row['Revenue_%']:.1f}%)\\n{int(row['Customers']):,} cust ({row['Customer_%']:.1f}%)",
        ha="center", va="bottom", fontsize=8.5, fontweight="bold"
    )

# Right: Revenue at Risk (Churn=1) vs Retained Revenue by K-Means Segment
ax2 = axes[1]
seg_risk = segment_profile.reindex(SEG_ORDER).copy()
seg_risk["Retained_Rev_M"] = (seg_risk["Total_Revenue"] - seg_risk["Revenue_At_Risk"]) / 1e6
seg_risk["Risk_Rev_M"] = seg_risk["Revenue_At_Risk"] / 1e6
y_s = np.arange(len(SEG_ORDER))
ax2.barh(y_s, seg_risk["Retained_Rev_M"], color=PALETTE["navy"], label="Retained Revenue (Churn=0)")
ax2.barh(y_s, seg_risk["Risk_Rev_M"], left=seg_risk["Retained_Rev_M"], color=PALETTE["coral"], label="Exposed Revenue (Churn=1)")
ax2.set_yticks(y_s)
ax2.set_yticklabels(SEG_ORDER, fontsize=9)
ax2.invert_yaxis()
ax2.set_xlabel("Revenue ($ Millions)")
ax2.set_xlim(0, 415)
ax2.set_title("Exposed Revenue (Churn=1) by Customer Segment")
for i, (tot_m, rsk_m) in enumerate(zip(seg_risk["Total_Revenue"] / 1e6, seg_risk["Risk_Rev_M"])):
    ax2.text(tot_m + 5, i, f"${rsk_m:.1f}M at risk ({rsk_m/tot_m*100:.1f}%)", va="center", fontsize=8.5, fontweight="bold", color=PALETTE["coral"])
ax2.legend(loc="lower right", fontsize=8.5, frameon=True)

plt.tight_layout()
plt.savefig(OUT_DIR / "05_churn_dormancy_risk.png", bbox_inches="tight")
plt.show()
"""
    )

    md(
        """
---
## Part 5: 5 Actionable Recommendations for Alfido Tech & Summary Export

Based directly on our validated metrics across 250,000 orders and 49,673 customers:

1. **Launch a VIP Retention & Exit-Prevention Tier for High-Value Loyalists (`$62.78M` Exposed Revenue):** Nearly half of company revenue (`46.29%`) sits inside High-Value Loyalists (`15,716` customers, `7.10` avg orders), yet `19.89%` carry the churn flag. Deploy dedicated VIP perks (free express shipping, early category drops, priority support) triggered before an account drops out.
2. **Automate 150-Day Replenishment & 365-Day Win-Back Journeys (`$102.98M` Silent Dormant Pool):** Because median inter-purchase time is **148.1 days** (IQR `61.8–292.6`), trigger personalized category reminders at Day 150 and tiered win-back incentives at Day 365 to re-engage the **10,068 unflagged Silent Dormant buyers** (`20.27%` of base).
3. **Tailor Age-Segmented Lifecycle Campaigns (`18–25` Churn vs. `56–70` Spend Lift):** Young shoppers (`18–25`) exhibit the **highest churn (`20.92%`)** and lowest AOV (`$2,614`), whereas mature shoppers (`56–70`) spend **`+7.55%` more per order (`$2,817`)**. Pair entry-level subscription bundles & gamified loyalty for `18–25` with high-margin Home/Electronics concierge curation for `56–70`.
4. **Overhaul Return Telemetry & Root-Cause Diagnostics (`19.04%` Missing, `49.79%` Observed Return Rate):** Make return outcome logging mandatory at warehouse/portal closure to eliminate the `47,596`-order blind spot, and audit sizing/quality friction in top-volume categories (**Clothing 30.0%, Books 30.0%**) where nearly half of observed orders are returned.
5. **Expand Churn Instrumentation Beyond RFM Metrics:** Because raw RFM metrics correlate near zero with `Churn` (`|r| < 0.005`), RFM alone cannot isolate active churners (`7,436` recently active accounts worth `$110.69M` carry `Churn = 1`). Alfido Tech should capture non-transactional engagement telemetry (session drop-offs, NPS/CSAT tickets, cart abandonment, promo elasticity) to train an effective early-warning churn classifier.
"""
    )

    code(
        """
cohort_dict = {
    str(yr): {str(col): round(float(val), 2) for col, val in row.items()}
    for yr, row in cohort_retention.iterrows()
}

summary_payload = {
    "dataset": {
        "primary_file": "ecommerce_customer_data_custom_ratios.csv",
        "secondary_file": "ecommerce_customer_data_large.csv",
        "rows": int(len(df)),
        "columns_raw": int(df_raw.shape[1]),
        "columns_clean": int(df.shape[1]),
        "unique_customers": int(len(cust_df)),
        "date_min": str(df["Purchase Date"].min().date()),
        "date_max": str(df["Purchase Date"].max().date()),
        "total_revenue": float(df["Total Purchase Amount"].sum()),
        "mean_aov": round(float(df["Total Purchase Amount"].mean()), 2),
        "median_aov": round(float(df["Total Purchase Amount"].median()), 2),
        "mean_age": round(float(cust_df["Age"].mean()), 2),
        "median_age": round(float(cust_df["Age"].median()), 2),
        "missing_returns_count": int(df_raw["Returns"].isnull().sum()),
        "missing_returns_pct": round(float(df_raw["Returns"].isnull().mean() * 100), 2),
        "observed_return_rate_pct": round(float(df["Returns"].mean() * 100), 2),
        "exact_price_qty_matches": exact_price_qty_matches,
        "age_mismatches": age_mismatches,
        "one_time_buyers": one_time_cnt,
        "one_time_pct": round(float(one_time_pct), 2),
        "mean_orders_per_cust": round(float(cust_df["Frequency"].mean()), 2),
        "median_orders_per_cust": float(cust_df["Frequency"].median()),
        "mean_gap_days": round(float(gaps_all.mean()), 1),
        "median_gap_days": round(float(gaps_all.median()), 1),
        "iqr_gap_days": [round(float(gaps_all.quantile(0.25)), 1), round(float(gaps_all.quantile(0.75)), 1)],
        "customer_churn_rate_pct": round(float(cust_df["Churn"].mean() * 100), 2),
        "tx_churn_rate_pct": round(float(df["Churn"].mean() * 100), 2),
    },
    "beginner_stats": beginner_stats_df.to_dict(orient="records"),
    "category_summary": [
        {
            "category": cat,
            "orders": int(row["Orders"]),
            "order_share_pct": round(float(row["Orders"] / len(df) * 100), 2),
            "revenue": float(row["Revenue"]),
            "revenue_share_pct": round(float(row["Revenue"] / df["Total Purchase Amount"].sum() * 100), 2),
        }
        for cat, row in cat_summary.iterrows()
    ],
    "payment_summary": [
        {
            "method": m,
            "orders": int(cnt),
            "share_pct": round(float(cnt / len(df) * 100), 2),
        }
        for m, cnt in df["Payment Method"].value_counts().items()
    ],
    "age_summary": age_summary.reset_index().assign(AgeBand=lambda x: x["AgeBand"].astype(str)).to_dict(orient="records"),
    "kmeans_eval": kmeans_eval_df.to_dict(orient="records"),
    "segments": [
        {
            "segment": seg,
            "customers": int(row["Customers"]),
            "customer_share_pct": round(float(row["Customer_Share_%"]), 2),
            "mean_recency": round(float(row["Mean_Recency"]), 1),
            "median_recency": round(float(row["Median_Recency"]), 1),
            "mean_freq": round(float(row["Mean_Freq"]), 2),
            "mean_monetary": round(float(row["Mean_Monetary"]), 2),
            "total_revenue": float(row["Total_Revenue"]),
            "revenue_share_pct": round(float(row["Revenue_Share_%"]), 2),
            "mean_age": round(float(row["Mean_Age"]), 2),
            "observed_return_rate_pct": round(float(row["Observed_Return_Rate"] * 100), 2),
            "churn_rate_pct": round(float(row["Churn_Rate"] * 100), 2),
            "revenue_at_risk": float(row["Revenue_At_Risk"]),
        }
        for seg, row in segment_profile.iterrows()
    ],
    "cohort_retention": cohort_dict,
    "cohort_sizes": {str(int(k)): int(v) for k, v in cohort_sizes.items()},
    "risk_matrix": [
        {
            "quadrant": q,
            "customers": int(row["Customers"]),
            "customer_pct": round(float(row["Customer_%"]), 2),
            "revenue": float(row["Revenue"]),
            "revenue_pct": round(float(row["Revenue_%"]), 2),
            "mean_ltv": round(float(row["Mean_LTV"]), 2),
        }
        for q, row in risk_matrix_df.iterrows()
    ],
    "stats_tests": {
        "age_vs_amount_r": round(float(r_age_amt), 4),
        "age_vs_amount_p": f"{p_age_amt:.2e}",
        "gender_vs_churn_chi2": round(float(chi2_g), 3),
        "gender_vs_churn_p": round(float(p_g), 4),
        "ageband_vs_churn_chi2": round(float(chi2_a), 3),
        "ageband_vs_churn_p": round(float(p_a), 4),
        "rfm_churn_corr": {str(k): float(v) for k, v in rfm_corr.to_dict().items()},
    },
}

with open(OUT_DIR / "analysis_summary.json", "w", encoding="utf-8") as f:
    json.dump(summary_payload, f, indent=2)

print("Saved outputs/analysis_summary.json and 5 high-DPI visualizations successfully.")
"""
    )

    nb["cells"] = cells
    nb["metadata"]["kernelspec"] = {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3",
    }
    nb_path = Path(__file__).parent / "Alfido_Customer_Behavior_Analysis.ipynb"
    with open(nb_path, "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print(f"Wrote notebook: {nb_path} ({len(cells)} cells)")
    return nb_path


if __name__ == "__main__":
    build_notebook()
