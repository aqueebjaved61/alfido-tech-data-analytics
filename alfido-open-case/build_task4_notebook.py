"""Build the Alfido Tech Task 4 Open Case Jupyter Notebook."""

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
# Alfido Tech — Task 4 (Open Case): Internship Conversion Funnel & Cohort Completion Analysis

> **Transparency Note (Simulated Case-Study Dataset):** `data/alfido_internship_funnel.csv` (`12,140` rows × `19` columns) is an **explicitly simulated synthetic dataset** modeled around Alfido Tech's real task-based virtual internship workflow (AICTE & direct intake channels, 6 technical domains, 45-day to 3-month cohorts, Task 1–4 progression, and Certificate/LOR verification).

**Core Business Question:**  
*Where do applicants drop out across Alfido Tech's 6-stage internship funnel (`Applied -> Offer Accepted -> Task 1 -> Task 2 -> Task 3 Completed -> Certified/LOR`), which operational levers most strongly lift completion and verification revenue, and how can Alfido Tech turn applicant volume into higher certified outcomes?*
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
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, accuracy_score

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

DATA_PATH = Path("data/alfido_internship_funnel.csv")
OUT_DIR = Path("outputs")
OUT_DIR.mkdir(parents=True, exist_ok=True)
"""
    )

    md(
        """
---
## 1. Data Cleaning, Normalization & Feature Engineering

We audit and resolve five real-world telemetry imperfections injected into the raw export:
1. **Duplicate Applicant Rows (`140` exact duplicates):** Deduplicate on `Intern_ID` (`12,140 -> 12,000` unique applicants).
2. **Mixed Date Formats (`YYYY-MM-DD` and `DD/MM/YYYY`):** Parse deterministically by attempting ISO `%Y-%m-%d` first and falling back cleanly to `%d/%m/%Y`.
3. **Inconsistent Track & Channel Labels:** Standardize whitespace and casing (`data analytics & bi `, `python dev`, `Full Stack Web`, `linkedin `, `aicte portal`).
4. **Offer Latency Sensor Glitches (`48` rows `< 0` or `> 240` hrs):** Replace out-of-range values with `NaN`, preserve `Offer_Latency_Glitch_Flag`, and impute via `(Intake_Channel)` median.
5. **Missing Demographic Fields:** Flag and impute `City_Tier` (`Unknown`) and `Prior_Projects` (cohort median).
"""
    )

    code(
        """
df_raw = pd.read_csv(DATA_PATH)
raw_rows = len(df_raw)
exact_dups = int(df_raw.duplicated().sum())

# 1. Remove duplicate submissions
df = df_raw.drop_duplicates(subset=["Intern_ID"], keep="first").copy()

# 2. Deterministic mixed-format date parsing
iso_dt = pd.to_datetime(df["Applied_Date"], format="%Y-%m-%d", errors="coerce")
dmy_dt = pd.to_datetime(df["Applied_Date"], format="%d/%m/%Y", errors="coerce")
df["Applied_Date_dt"] = iso_dt.fillna(dmy_dt)
assert df["Applied_Date_dt"].isnull().sum() == 0, "Unparsed Applied_Date values remain!"

df["Applied_Month"] = df["Applied_Date_dt"].dt.to_period("M").dt.to_timestamp()
df["Applied_Quarter"] = df["Applied_Date_dt"].dt.to_period("Q").astype(str)

# 3. Standardize Track & Intake_Channel strings
track_map = {
    "data analytics & bi": "Data Analytics & BI",
    "python dev": "Python Development",
    "full stack web": "Full-Stack Web Dev",
}
ch_map = {
    "linkedin": "LinkedIn",
    "aicte portal": "AICTE Portal",
}
df["Track"] = df["Track"].astype(str).str.strip()
df["Track"] = df["Track"].apply(lambda x: track_map.get(x.lower(), x))
df["Intake_Channel"] = df["Intake_Channel"].astype(str).str.strip()
df["Intake_Channel"] = df["Intake_Channel"].apply(lambda x: ch_map.get(x.lower(), x))

# 4. Fix out-of-range Time_To_Offer_Hrs glitches
glitch_mask = (df["Time_To_Offer_Hrs"] < 0) | (df["Time_To_Offer_Hrs"] > 240)
latency_glitches = int(glitch_mask.sum())
df["Offer_Latency_Glitch_Flag"] = glitch_mask.astype(int)
df.loc[glitch_mask, "Time_To_Offer_Hrs"] = np.nan
df["Time_To_Offer_Hrs"] = df["Time_To_Offer_Hrs"].fillna(
    df.groupby("Intake_Channel")["Time_To_Offer_Hrs"].transform("median")
)

# 5. Missing City_Tier & Prior_Projects
missing_city_tier = int(df["City_Tier"].isnull().sum())
missing_prior_proj = int(df["Prior_Projects"].isnull().sum())
df["City_Tier"] = df["City_Tier"].fillna("Unknown")
df["Prior_Projects"] = df["Prior_Projects"].fillna(df["Prior_Projects"].median()).astype(int)

# 6. Engineered operational tiers
df["Offer_Latency_Band"] = pd.cut(
    df["Time_To_Offer_Hrs"],
    bins=[0, 24, 48, 200],
    labels=["<=24h (Fast)", "24-48h (Standard)", ">48h (Delayed)"],
)
df["Discord_Tier"] = pd.cut(
    df["Discord_Active_Days"],
    bins=[-1, 0, 5, 35],
    labels=["0d (Silent)", "1-5d (Light)", "6+d (Active)"],
)

print(f"Raw rows: {raw_rows:,} | Duplicates dropped: {exact_dups} | Clean interns: {len(df):,}")
print(f"Cleaned: {latency_glitches} latency glitches, {missing_city_tier} City_Tier nulls, {missing_prior_proj} Prior_Projects nulls")
print("Unique Tracks:", sorted(df["Track"].unique()))
print("Unique Channels:", sorted(df["Intake_Channel"].unique()))
"""
    )

    md(
        """
---
## 2. Six-Stage Conversion Funnel & Monthly Cohort Intake Trends
"""
    )

    code(
        """
n_total = len(df)
stages = [
    ("1. Applied", n_total),
    ("2. Offer Accepted", int(df["Offer_Accepted"].sum())),
    ("3. Task 1 Submitted", int(df["Task_1_Submitted"].sum())),
    ("4. Task 2 Submitted", int(df["Task_2_Submitted"].sum())),
    ("5. Task 3 Completed", int(df["Task_3_Completed"].sum())),
    ("6. Certified / LOR", int(df["Certified_LOR_Issued"].sum())),
]
funnel_rows = []
prev_cnt = n_total
for name, cnt in stages:
    cum_pct = cnt / n_total * 100
    step_conv = cnt / prev_cnt * 100
    drop_pct = 100.0 - step_conv
    funnel_rows.append({
        "Stage": name,
        "Interns": cnt,
        "Cumulative_%": round(cum_pct, 2),
        "Step_Retention_%": round(step_conv, 2),
        "Step_DropOff_%": round(drop_pct, 2),
    })
    prev_cnt = cnt

funnel_df = pd.DataFrame(funnel_rows)
display(funnel_df)

total_rev_inr = int(df["Verification_Fee_INR"].sum())
paid_certs = int((df["Verification_Fee_INR"] > 0).sum())
print(f"Total Verification Fee Revenue: INR {total_rev_inr:,} across {paid_certs:,} paid direct certifications")

monthly_df = (
    df.groupby("Applied_Month")
    .agg(
        Applicants=("Intern_ID", "count"),
        Offer_Acc=("Offer_Accepted", "sum"),
        Task3_Done=("Task_3_Completed", "sum"),
        Certified=("Certified_LOR_Issued", "sum"),
        Revenue_INR=("Verification_Fee_INR", "sum"),
    )
    .sort_index()
)
monthly_df["Task3_Rate_%"] = monthly_df["Task3_Done"] / monthly_df["Applicants"] * 100

fig, axes = plt.subplots(1, 2, figsize=(16.5, 5.4))
fig.suptitle("Alfido Tech Internship Funnel & 18-Month Cohort Trajectory (Simulated Case Study)", fontsize=14, fontweight="bold", y=1.02)

# Left: Horizontal Conversion Funnel
ax1 = axes[0]
y_f = np.arange(len(funnel_df))
cols_f = [PALETTE["navy"], PALETTE["sky"], PALETTE["teal"], PALETTE["amber"], PALETTE["emerald"], "#047857"]
bars_f = ax1.barh(y_f, funnel_df["Interns"], color=cols_f, height=0.58)
ax1.set_yticks(y_f)
ax1.set_yticklabels(funnel_df["Stage"], fontsize=9.5, fontweight="bold")
ax1.invert_yaxis()
ax1.set_xlim(0, n_total * 1.30)
ax1.set_xlabel("Unique Intern Count")
ax1.set_title("6-Stage Conversion Funnel (Applied -> Certified)")
for i, (_, r) in enumerate(funnel_df.iterrows()):
    note = f"{r['Interns']:,} ({r['Cumulative_%']:.1f}%)"
    if i > 0:
        note += f"  |  Step: {r['Step_Retention_%']:.1f}%"
    ax1.text(r["Interns"] + 160, i, note, va="center", fontsize=8.5, fontweight="bold", color="#1E293B")

# Right: Monthly Applicants & Task 3 Completion Rate
ax2 = axes[1]
x_m = np.arange(len(monthly_df))
ax2.bar(x_m, monthly_df["Applicants"], color=PALETTE["sky"], alpha=0.80, width=0.60, label="Applicants")
ax2.set_xticks(x_m)
ax2.set_xticklabels([d.strftime("%b '%y") for d in monthly_df.index], rotation=35, fontsize=8)
ax2.set_ylabel("Monthly Applicants", color=PALETTE["sky"])
ax2.set_ylim(0, monthly_df["Applicants"].max() * 1.25)
ax2.set_title("Seasonal Intake Waves & Task 3 Completion Rate")
ax2_t = ax2.twinx()
ax2_t.plot(x_m, monthly_df["Task3_Rate_%"], color=PALETTE["coral"], marker="o", linewidth=2.2, label="Task 3 Completion (%)")
ax2_t.set_ylabel("Task 3 Completion Rate (%)", color=PALETTE["coral"])
ax2_t.set_ylim(20, 48)
ax2_t.spines["top"].set_visible(False)

plt.tight_layout()
plt.savefig(OUT_DIR / "01_internship_conversion_funnel.png", bbox_inches="tight")
plt.show()
"""
    )

    md(
        """
---
## 3. Root-Cause Drop-Off Analysis: Offer Dispatch SLA & Mentor Onboarding

Two critical bottlenecks explain the largest conversion leaks:
1. **Offer Letter Latency (`Applied -> Offer Accepted`):** Fast offers (`<= 24h`) convert far better than delayed offers (`> 48h`).
2. **Onboarding Activation (`Offer Accepted -> Task 1 -> Task 3`):** Attending the Day-2 Mentor Session and participating in Discord channels creates a massive completion lift.
"""
    )

    code(
        """
lat_summary = (
    df.groupby("Offer_Latency_Band", observed=False)
    .agg(
        Applicants=("Intern_ID", "count"),
        Offer_Accept_Rate=("Offer_Accepted", "mean"),
        Task3_Rate=("Task_3_Completed", "mean"),
    )
)
lat_summary["Offer_Accept_%"] = lat_summary["Offer_Accept_Rate"] * 100
lat_summary["Task3_%"] = lat_summary["Task3_Rate"] * 100
display(lat_summary[["Applicants", "Offer_Accept_%", "Task3_%"]].round(2))

accepters = df[df["Offer_Accepted"] == 1].copy()
mentor_summary = (
    accepters.groupby("Mentor_Session_Attended")
    .agg(
        Accepters=("Intern_ID", "count"),
        Task1_Rate=("Task_1_Submitted", "mean"),
        Task3_Rate=("Task_3_Completed", "mean"),
        Cert_Rate=("Certified_LOR_Issued", "mean"),
        Median_Task1_Delay=("First_Task_Delay_Days", "median"),
    )
)
mentor_summary[["Task1_%", "Task3_%", "Cert_%"]] = mentor_summary[["Task1_Rate", "Task3_Rate", "Cert_Rate"]] * 100
display(mentor_summary[["Accepters", "Task1_%", "Task3_%", "Cert_%", "Median_Task1_Delay"]].round(2))

discord_mentor_pivot = pd.pivot_table(
    accepters,
    values="Task_3_Completed",
    index="Mentor_Session_Attended",
    columns="Discord_Tier",
    aggfunc="mean",
    observed=False,
) * 100
display(discord_mentor_pivot.round(2))

fig, axes = plt.subplots(1, 3, figsize=(18, 5.2))
fig.suptitle("Operational Leverage: Offer Dispatch Speed & Mentor Onboarding Impact", fontsize=14, fontweight="bold", y=1.03)

# 1. Offer Dispatch Latency vs Acceptance Rate
ax1 = axes[0]
bars_l = ax1.bar(lat_summary.index.astype(str), lat_summary["Offer_Accept_%"], color=[PALETTE["emerald"], PALETTE["amber"], PALETTE["coral"]], width=0.52)
ax1.set_title("Offer Acceptance Rate by Dispatch SLA")
ax1.set_ylabel("Offer Acceptance Rate (%)")
ax1.set_ylim(0, 102)
for b, (_, r) in zip(bars_l, lat_summary.iterrows()):
    ax1.text(b.get_x() + b.get_width() / 2, b.get_height() + 2, f"{r['Offer_Accept_%']:.1f}%\\n(n={int(r['Applicants']):,})", ha="center", va="bottom", fontsize=8.5, fontweight="bold")

# 2. Mentor Session Attended vs Funnel Progression
ax2 = axes[1]
m_labels = ["Task 1 Submitted", "Task 3 Completed", "Certified / LOR"]
no_m = [mentor_summary.loc[0, "Task1_%"], mentor_summary.loc[0, "Task3_%"], mentor_summary.loc[0, "Cert_%"]]
yes_m = [mentor_summary.loc[1, "Task1_%"], mentor_summary.loc[1, "Task3_%"], mentor_summary.loc[1, "Cert_%"]]
x_m2 = np.arange(len(m_labels))
w2 = 0.34
b_no = ax2.bar(x_m2 - w2 / 2, no_m, width=w2, color=PALETTE["slate"], label="Missed Mentor Session")
b_yes = ax2.bar(x_m2 + w2 / 2, yes_m, width=w2, color=PALETTE["teal"], label="Attended Mentor Session")
ax2.set_xticks(x_m2)
ax2.set_xticklabels(m_labels, fontsize=9)
ax2.set_ylabel("Completion Rate (% of Offer Accepters)")
ax2.set_ylim(0, 102)
ax2.set_title("Mentor Onboarding Lift Across Funnel")
for b, v in zip(b_no, no_m):
    ax2.text(b.get_x() + b.get_width() / 2, v + 1.5, f"{v:.1f}%", ha="center", va="bottom", fontsize=8, color=PALETTE["slate"], fontweight="bold")
for b, v in zip(b_yes, yes_m):
    ax2.text(b.get_x() + b.get_width() / 2, v + 1.5, f"{v:.1f}%", ha="center", va="bottom", fontsize=8, color=PALETTE["teal"], fontweight="bold")
ax2.legend(loc="upper right", fontsize=8, frameon=True)

# 3. Heatmap: Mentor Session x Discord Tier -> Task 3 Completion %
ax3 = axes[2]
sns.heatmap(discord_mentor_pivot, annot=True, fmt=".1f", cmap="YlGnBu", vmin=0, vmax=95, linewidths=0.8, cbar_kws={"label": "Task 3 Completion (%)"}, ax=ax3)
ax3.set_title("Task 3 Completion %: Mentor x Discord")
ax3.set_yticklabels(["Missed Session", "Attended Session"], rotation=0)
ax3.set_xlabel("Discord Activity Tier (30-Day Window)")

plt.tight_layout()
plt.savefig(OUT_DIR / "02_onboarding_latency_drivers.png", bbox_inches="tight")
plt.show()
"""
    )

    md(
        """
---
## 4. Channel Economics, Track Completion & Predictive Completion Model
"""
    )

    code(
        """
ch_df = (
    df.groupby("Intake_Channel")
    .agg(
        Applicants=("Intern_ID", "count"),
        Offer_Accept_Rate=("Offer_Accepted", "mean"),
        Task3_Rate=("Task_3_Completed", "mean"),
        Cert_Rate=("Certified_LOR_Issued", "mean"),
        Revenue_INR=("Verification_Fee_INR", "sum"),
        Median_Offer_Hrs=("Time_To_Offer_Hrs", "median"),
    )
)
ch_df["Offer_Accept_%"] = ch_df["Offer_Accept_Rate"] * 100
ch_df["Task3_%"] = ch_df["Task3_Rate"] * 100
ch_df["Certified_%"] = ch_df["Cert_Rate"] * 100
ch_df = ch_df.drop(columns=["Offer_Accept_Rate", "Task3_Rate", "Cert_Rate"]).sort_values("Task3_%", ascending=False)
ch_df["Rev_Per_Applicant_INR"] = ch_df["Revenue_INR"] / ch_df["Applicants"]
display(ch_df.round(2))

tr_df = (
    df.groupby("Track")
    .agg(
        Applicants=("Intern_ID", "count"),
        Offer_Accept_Rate=("Offer_Accepted", "mean"),
        Task3_Rate=("Task_3_Completed", "mean"),
        Cert_Rate=("Certified_LOR_Issued", "mean"),
        Revenue_INR=("Verification_Fee_INR", "sum"),
    )
)
tr_df["Offer_Accept_%"] = tr_df["Offer_Accept_Rate"] * 100
tr_df["Task3_%"] = tr_df["Task3_Rate"] * 100
tr_df["Certified_%"] = tr_df["Cert_Rate"] * 100
tr_df = tr_df.drop(columns=["Offer_Accept_Rate", "Task3_Rate", "Cert_Rate"]).sort_values("Task3_%", ascending=False)
display(tr_df.round(2))

dur_df = (
    df.groupby("Cohort_Duration")
    .agg(
        Applicants=("Intern_ID", "count"),
        Task3_Rate=("Task_3_Completed", "mean"),
        Cert_Rate=("Certified_LOR_Issued", "mean"),
        Revenue_INR=("Verification_Fee_INR", "sum"),
    )
)
dur_df["Task3_%"] = dur_df["Task3_Rate"] * 100
dur_df["Certified_%"] = dur_df["Cert_Rate"] * 100
dur_df = dur_df.drop(columns=["Task3_Rate", "Cert_Rate"]).sort_values("Task3_%", ascending=False)
display(dur_df.round(2))

# Logistic Regression predicting Task_3_Completed among Offer Accepters
model_df = accepters[[
    "Task_3_Completed", "Mentor_Session_Attended", "Discord_Active_Days",
    "Prior_Projects", "Time_To_Offer_Hrs", "Track", "Intake_Channel", "Cohort_Duration"
]].copy()
X = pd.get_dummies(model_df.drop(columns=["Task_3_Completed"]), drop_first=True)
y = model_df["Task_3_Completed"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
scaler = StandardScaler()
X_train_sc = scaler.fit_transform(X_train)
X_test_sc = scaler.transform(X_test)
clf = LogisticRegression(max_iter=500, random_state=42)
clf.fit(X_train_sc, y_train)
y_prob = clf.predict_proba(X_test_sc)[:, 1]
auc_val = float(roc_auc_score(y_test, y_prob))
acc_val = float(accuracy_score(y_test, clf.predict(X_test_sc)))
print(f"Logistic Regression (Task 3 Completion among Accepters): Test ROC-AUC = {auc_val:.4f}, Accuracy = {acc_val*100:.2f}%")

coef_df = pd.DataFrame({
    "Feature": X.columns,
    "Std_Coef": clf.coef_[0],
    "Odds_Ratio_1SD": np.exp(clf.coef_[0]),
}).sort_values("Std_Coef", ascending=False)
display(coef_df.head(8).round(3))

fig, axes = plt.subplots(1, 3, figsize=(18.5, 5.4))
fig.suptitle("Channel Economics, Track Difficulty & Predictive Completion Drivers", fontsize=14, fontweight="bold", y=1.03)

# 1. Intake Channel: Task 3% vs Verification Revenue
ax1 = axes[0]
y_ch = np.arange(len(ch_df))
bars_ch = ax1.barh(y_ch, ch_df["Task3_%"], color=[PALETTE["emerald"], PALETTE["navy"], PALETTE["sky"], PALETTE["teal"], PALETTE["coral"]], height=0.55)
ax1.set_yticks(y_ch)
ax1.set_yticklabels(ch_df.index, fontsize=9)
ax1.invert_yaxis()
ax1.set_xlim(0, 62)
ax1.set_xlabel("End-to-End Task 3 Completion Rate (%)")
ax1.set_title("Intake Channel Quality & Fee Revenue")
for b, (ch, r) in zip(bars_ch, ch_df.iterrows()):
    ax1.text(b.get_width() + 0.8, b.get_y() + b.get_height() / 2, f"{r['Task3_%']:.1f}% | INR {r['Revenue_INR']/1e5:.2f}L", va="center", fontsize=8, fontweight="bold")

# 2. Track Completion Rates
ax2 = axes[1]
y_tr = np.arange(len(tr_df))
bars_tr = ax2.barh(y_tr, tr_df["Task3_%"], color=PALETTE["navy"], height=0.56)
ax2.set_yticks(y_tr)
ax2.set_yticklabels(tr_df.index, fontsize=8.8)
ax2.invert_yaxis()
ax2.set_xlim(0, 52)
ax2.set_xlabel("End-to-End Task 3 Completion Rate (%)")
ax2.set_title("Completion Rate by Internship Track")
for b, (_, r) in zip(bars_tr, tr_df.iterrows()):
    ax2.text(b.get_width() + 0.7, b.get_y() + b.get_height() / 2, f"{r['Task3_%']:.1f}% ({int(r['Applicants']):,} app)", va="center", fontsize=8)

# 3. Top Logistic Regression Drivers (Top 8 by |Std_Coef|)
ax3 = axes[2]
top_coef = coef_df.assign(abs_c=lambda d: d["Std_Coef"].abs()).sort_values("abs_c", ascending=False).head(8).sort_values("Std_Coef")
y_cf = np.arange(len(top_coef))
cols_cf = [PALETTE["coral"] if v < 0 else PALETTE["emerald"] for v in top_coef["Std_Coef"]]
ax3.barh(y_cf, top_coef["Std_Coef"], color=cols_cf, height=0.55)
ax3.axvline(0, color="#334155", linewidth=1.0)
ax3.set_yticks(y_cf)
ax3.set_yticklabels(top_coef["Feature"], fontsize=8)
ax3.set_xlabel("Standardized Log-Odds Impact (Task 3 Completion)")
ax3.set_title(f"Top Completion Drivers (ROC-AUC = {auc_val:.3f})")

plt.tight_layout()
plt.savefig(OUT_DIR / "03_channel_track_economics.png", bbox_inches="tight")
plt.show()
"""
    )

    md(
        """
---
## 5. Five Strategic Recommendations for Alfido Tech & Summary Export

1. **Automate Instant Offer Dispatch (`<= 24 hrs`) Especially for AICTE Portal Queue:** Applicants receiving offers within 24h accept at **86.36%** vs. **55.48%** when delayed >48h (and AICTE intake currently faces 39.85h median queue latency). Instant automated offer generation recovers major top-of-funnel attrition.
2. **Make Day-2 Mentor Onboarding & Discord Check-In Mandatory Before Task 1 Unlock:** Attending the Mentor Session lifts Task 3 completion from **17.39% -> 63.70%**—and combining Mentor Onboarding with 6+ active Discord days drives Task 3 completion to **65.32%**. Automate calendar nudges, recordings, and peer-pod pairings during Week 1.
3. **Shift Paid Acquisition Budget from Low-Yield Instagram Reels to Campus Referrals & LinkedIn:** Campus Referrals (`40.44%` Task 3, `INR 91.71`/applicant) and LinkedIn (`INR 2,34,075` total fee revenue) outperform Instagram Reels (`26.19%` Task 3, `65.13%` offer accept).
4. **Add Guided Scaffolding to High-Drop Tracks (`AI / Machine Learning 29.78%`, `Full-Stack Web Dev 31.39%`, `3-Month Capstone 31.76%`):** Technical tracks trail `Data Analytics & BI` (`33.66%`) and `Python Development` (`32.69%`). Provide starter boilerplates, dataset templates, and milestone office hours in Week 1–2.
5. **Offer Hybrid LOR / Portfolio Verification Upgrades on Free AICTE Tracks & Enforce Pipeline Validation:** Convert top AICTE Task-3 finishers (`4,282` applicants at INR 0 fee) via optional career-coaching/verified-project portfolio add-ons, and enforce strict ISO date, categorical enum, and `Time_To_Offer_Hrs` bounds in intake forms.
"""
    )

    code(
        """
summary_payload = {
    "dataset": {
        "file": "alfido_internship_funnel.csv",
        "is_simulated": True,
        "raw_rows": raw_rows,
        "exact_duplicates_removed": exact_dups,
        "clean_interns": n_total,
        "date_min": str(df["Applied_Date_dt"].min().date()),
        "date_max": str(df["Applied_Date_dt"].max().date()),
        "latency_glitches_fixed": latency_glitches,
        "missing_city_tier_fixed": missing_city_tier,
        "missing_prior_proj_fixed": missing_prior_proj,
        "total_revenue_inr": total_rev_inr,
        "paid_certifications": paid_certs,
        "overall_offer_accept_pct": round(float(df["Offer_Accepted"].mean() * 100), 2),
        "overall_task1_pct": round(float(df["Task_1_Submitted"].mean() * 100), 2),
        "overall_task3_pct": round(float(df["Task_3_Completed"].mean() * 100), 2),
        "overall_cert_pct": round(float(df["Certified_LOR_Issued"].mean() * 100), 2),
        "logistic_auc": round(auc_val, 4),
        "logistic_acc_pct": round(acc_val * 100, 2),
    },
    "funnel": funnel_df.to_dict(orient="records"),
    "latency_bands": lat_summary.reset_index().assign(Offer_Latency_Band=lambda d: d["Offer_Latency_Band"].astype(str)).round(2).to_dict(orient="records"),
    "mentor_impact": mentor_summary.reset_index().round(2).to_dict(orient="records"),
    "discord_mentor_matrix": {str(k): {str(c): round(float(v), 2) for c, v in row.items()} for k, row in discord_mentor_pivot.iterrows()},
    "channels": ch_df.reset_index().round(2).to_dict(orient="records"),
    "tracks": tr_df.reset_index().round(2).to_dict(orient="records"),
    "durations": dur_df.reset_index().round(2).to_dict(orient="records"),
    "top_drivers": coef_df.head(8).round(3).to_dict(orient="records"),
}

with open(OUT_DIR / "task4_summary.json", "w", encoding="utf-8") as f:
    json.dump(summary_payload, f, indent=2)

print("Saved outputs/task4_summary.json and 3 high-DPI Task 4 visualizations successfully.")
"""
    )

    nb["cells"] = cells
    nb["metadata"]["kernelspec"] = {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3",
    }
    nb_path = Path(__file__).parent / "Alfido_Open_Case_Internship_Funnel.ipynb"
    with open(nb_path, "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print(f"Wrote notebook: {nb_path} ({len(cells)} cells)")
    return nb_path


if __name__ == "__main__":
    build_notebook()
