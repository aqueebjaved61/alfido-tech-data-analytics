"""Build the Alfido Tech Task 3 Website Traffic Analysis Jupyter Notebook."""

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
# Alfido Tech — Task 3: Website Traffic Analysis

**Dataset:** [Kaggle — Website Traffic Analysis (`traffic.csv`)](https://www.kaggle.com/datasets/bhanupratapbiswas/website-traffic-analysis)  
**Goal:** Parse and clean website smart-link event logs (`226,278` events across `2021-08-19` to `2021-08-25`), evaluate user engagement journeys (`pageview -> preview -> click`), analyze top landing pages and geographic traffic sources, and recommend **5 conversion optimizations** for Alfido Tech.

### Traffic Telemetry & Metric Availability Audit
Inspecting `traffic.csv` (`226,278` rows × `9` columns: `event`, `date`, `country`, `city`, `artist`, `album`, `track`, `isrc`, `linkid`) reveals an important logging structure:
- **Directly Measurable Metrics:** Total Traffic Events (`226,278`), Landing Page Entries (`pageview`: `142,015`), Audio Previews (`preview`: `28,531`), Outbound Conversions (`click`: `55,732`), **Click-Through Rate (`clicks / pageviews = 39.24%`)**, **Preview Engagement Rate (`previews / pageviews = 20.09%`)**, **Unengaged Drop-Off / Bounce-Proxy Estimate**, and performance by Landing Link (`3,839` `linkid`s), Country (`212`), City (`11,994`), and Date (`7` days).
- **Schema Gaps (Explicitly Documented):** `traffic.csv` omits `user_id`, `session_id`, sub-day `timestamp`, `HTTP referrer / UTM`, and multi-URL exit paths. Therefore, distinct **Users**, **Sessions**, **Average Session Duration**, and **Referral Source Attribution** cannot be measured directly—and **103,711 identical rows (45.83%) must NOT be dropped**, because separate visitors in the same city/day clicking the same link produce identical records when timestamps and user IDs are absent.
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

DATA_PATH = Path("data/traffic.csv")
OUT_DIR = Path("outputs")
OUT_DIR.mkdir(parents=True, exist_ok=True)
"""
    )

    md(
        """
---
## 1. Log Parsing, Cleaning & Integrity Validation

1. **Preserve Event Multiplicity:** Document all `103,711` exact row collisions as distinct visitor hits lacking `session_id`/`timestamp` rather than dropping real traffic.
2. **Parse Dates & Weekday Features:** Convert `date` (`2021-08-19` to `2021-08-25`) to `datetime64[ns]` and extract `DayName`.
3. **Impute & Flag Missing Attributes:** Fill `11` missing `country`/`city`, `37` missing `artist`, `5` missing `album`/`track`, and `7,121` missing `isrc` (`3.15%`) with `"Unknown"` / `"Missing"` while keeping explicit boolean flags (`geo_missing_flag`, `city_unknown_flag`, `isrc_missing_flag`). Also note `16,661` rows (`7.36%`) already tagged `"Unknown"` in `city`.
"""
    )

    code(
        """
df = pd.read_csv(DATA_PATH)
raw_rows = len(df)
exact_row_collisions = int(df.duplicated().sum())

# Missingness audit before imputation
missing_audit = pd.DataFrame({
    "Dtype": df.dtypes.astype(str),
    "Missing_Count": df.isnull().sum(),
    "Missing_%": (df.isnull().mean() * 100).round(3),
    "Unique_Values": df.nunique(dropna=True),
})
display(missing_audit)

# Clean & engineer flags without dropping valid visitor collisions
df["date_dt"] = pd.to_datetime(df["date"], format="%Y-%m-%d")
df["day_name"] = df["date_dt"].dt.strftime("%a (%m-%d)")
df["geo_missing_flag"] = df["country"].isnull().astype(int)
df["isrc_missing_flag"] = df["isrc"].isnull().astype(int)

df["country"] = df["country"].fillna("Unknown")
df["city"] = df["city"].fillna("Unknown")
df["city_unknown_flag"] = (df["city"] == "Unknown").astype(int)
df["artist"] = df["artist"].fillna("Unknown Artist")
df["album"] = df["album"].fillna("Unknown Album")
df["track"] = df["track"].fillna("Unknown Track")
df["isrc"] = df["isrc"].fillna("Missing")

unknown_city_rows = int(df["city_unknown_flag"].sum())
print(f"Total log events preserved: {len(df):,} (incl. {exact_row_collisions:,} identical-signature hits across 7 days)")
print(f"Unknown city rows (incl. 11 NaN): {unknown_city_rows:,} ({unknown_city_rows/len(df)*100:.2f}%)")
print(f"Missing ISRC rows: {int(df['isrc_missing_flag'].sum()):,} ({df['isrc_missing_flag'].mean()*100:.2f}%)")
"""
    )

    md(
        """
---
## 2. Core Traffic Metrics, Daily Trends & Event Funnel

Note on Bounce & Engagement Bounds: Because `traffic.csv` aggregates unlinked `pageview`, `preview`, and `click` hits, we compute:
- **Outbound Conversion Rate (CTR):** `clicks / pageviews` (`55,732 / 142,015 = 39.24%`)
- **Preview Interaction Rate:** `previews / pageviews` (`28,531 / 142,015 = 20.09%`)
- **Estimated Unengaged Drop-Off (Bounce Proxy):** `max(0, 1 - (clicks + previews) / pageviews)` (`40.67%` overall—representing the minimum pageviews with neither preview nor outbound click, assuming up to 1 action per pageview, while noting `56` links exhibit `clicks > pageviews` from multi-click or direct-link behavior).
"""
    )

    code(
        """
event_counts = df["event"].value_counts()
total_events = int(len(df))
total_pv = int(event_counts.get("pageview", 0))
total_clicks = int(event_counts.get("click", 0))
total_previews = int(event_counts.get("preview", 0))

overall_ctr = total_clicks / total_pv * 100
overall_preview_rate = total_previews / total_pv * 100
overall_drop_est = max(0.0, 100.0 - ((total_clicks + total_previews) / total_pv * 100))

metrics_table = pd.DataFrame([
    {"Metric": "Total Traffic Log Events", "Value": f"{total_events:,}", "Notes": "7 days (2021-08-19 to 2021-08-25)"},
    {"Metric": "Landing Page Entries (pageview)", "Value": f"{total_pv:,}", "Notes": f"{total_pv/total_events*100:.2f}% of all logged events"},
    {"Metric": "Outbound Conversions (click)", "Value": f"{total_clicks:,}", "Notes": f"CTR = {overall_ctr:.2f}% (clicks / pageviews)"},
    {"Metric": "Audio Preview Plays (preview)", "Value": f"{total_previews:,}", "Notes": f"Preview Rate = {overall_preview_rate:.2f}% of pageviews"},
    {"Metric": "Est. Unengaged Drop-Off (Bounce Proxy)", "Value": f"{overall_drop_est:.2f}%", "Notes": "Lower-bound non-engaged share; 60.76% non-click"},
    {"Metric": "Unique Landing Pages (linkid)", "Value": f"{df['linkid'].nunique():,}", "Notes": f"{df['artist'].nunique():,} artists | {df['track'].nunique():,} tracks"},
    {"Metric": "Geographic Reach", "Value": f"{df['country'].nunique():,} countries", "Notes": f"{df['city'].nunique():,} distinct city labels"},
    {"Metric": "Sessions / Users / Avg Duration / Referrer", "Value": "Not in Log Schema", "Notes": "Missing session_id, user_id, timestamp & UTM fields"},
])
display(metrics_table)

daily_df = pd.crosstab(df["date"], df["event"])[["pageview", "preview", "click"]].copy()
daily_df["Total_Events"] = daily_df.sum(axis=1)
daily_df["CTR_%"] = (daily_df["click"] / daily_df["pageview"] * 100).round(2)
daily_df["Preview_Rate_%"] = (daily_df["preview"] / daily_df["pageview"] * 100).round(2)
daily_df["Day"] = pd.to_datetime(daily_df.index).strftime("%a (%m-%d)")
display(daily_df[["Day", "pageview", "preview", "click", "Total_Events", "CTR_%", "Preview_Rate_%"]])

fig, axes = plt.subplots(1, 3, figsize=(18, 5.2))
fig.suptitle("Website Smart-Link Funnel & 7-Day Traffic Dynamics (Aug 19-25, 2021)", fontsize=14, fontweight="bold", y=1.03)

# 1. Event Volume Funnel
ax1 = axes[0]
est_unengaged = max(0, total_pv - total_clicks - total_previews)
funnel_lbls = ["Landing Entries\\n(pageview)", "Outbound Clicks\\n(click)", "Audio Previews\\n(preview)", "Unengaged Pool\\n(est. min bounce)"]
funnel_vals = [total_pv, total_clicks, total_previews, est_unengaged]
funnel_cols = [PALETTE["navy"], PALETTE["emerald"], PALETTE["sky"], PALETTE["coral"]]
bars_f = ax1.bar(funnel_lbls, np.array(funnel_vals) / 1e3, color=funnel_cols, width=0.56)
ax1.set_title("User Journey Event Funnel")
ax1.set_ylabel("Events (Thousands)")
ax1.set_ylim(0, max(funnel_vals) / 1e3 * 1.20)
ax1.tick_params(axis="x", labelsize=8.5)
for b, v in zip(bars_f, funnel_vals):
    pct_pv = v / total_pv * 100
    ax1.text(b.get_x() + b.get_width() / 2, b.get_height() + 2.5, f"{v:,}\\n({pct_pv:.1f}% of PV)", ha="center", va="bottom", fontsize=8, fontweight="bold")

# 2. Daily Volume by Event Type
ax2 = axes[1]
x_d = np.arange(len(daily_df))
ax2.bar(x_d, daily_df["pageview"] / 1e3, color=PALETTE["navy"], width=0.55, label="Pageviews")
ax2.bar(x_d, daily_df["click"] / 1e3, bottom=daily_df["pageview"] / 1e3, color=PALETTE["emerald"], width=0.55, label="Clicks")
ax2.bar(x_d, daily_df["preview"] / 1e3, bottom=(daily_df["pageview"] + daily_df["click"]) / 1e3, color=PALETTE["sky"], width=0.55, label="Previews")
ax2.set_xticks(x_d)
ax2.set_xticklabels(daily_df["Day"], rotation=25, fontsize=8.5)
ax2.set_ylabel("Total Events (Thousands)")
ax2.set_ylim(0, 42)
ax2.set_title("Daily Traffic Composition (Thu Peak -> Mon Low)")
ax2.legend(loc="upper right", fontsize=8, frameon=True)

# 3. Daily CTR% vs Preview Rate%
ax3 = axes[2]
ax3.plot(x_d, daily_df["CTR_%"], marker="o", linewidth=2.3, color=PALETTE["emerald"], label="Click-Through Rate (%)")
ax3.set_xticks(x_d)
ax3.set_xticklabels(daily_df["Day"], rotation=25, fontsize=8.5)
ax3.set_ylabel("Click-Through Rate (%)", color=PALETTE["emerald"])
ax3.set_ylim(35, 43)
ax3.set_title("Weekend Shift: Previews Rise as CTR Dips")
ax3_t = ax3.twinx()
ax3_t.plot(x_d, daily_df["Preview_Rate_%"], marker="s", linestyle="--", linewidth=2.0, color=PALETTE["amber"], label="Preview Rate (%)")
ax3_t.set_ylabel("Preview Rate (%)", color=PALETTE["amber"])
ax3_t.set_ylim(15, 24)
ax3_t.spines["top"].set_visible(False)

plt.tight_layout()
plt.savefig(OUT_DIR / "01_funnel_daily_traffic.png", bbox_inches="tight")
plt.show()
"""
    )

    md(
        """
---
## 3. Landing Page (`linkid`) Performance & Preview-to-Click Cannibalization Discovery

Here we profile all `3,839` landing links (`linkid`) and isolate two major findings:
1. **Extreme Traffic Concentration:** `Tesher — Jalebi Baby` alone attracts `40,841` events (`18.05%` of total traffic), while the top `113` links (`2.94%` of `3,839` links, those with `>= 200` pageviews) generate **`84.34%` of all pageviews**.
2. **Inverse Preview vs. CTR Correlation:** Across all `169` links with `>= 100` pageviews, Preview Rate correlates strongly **negatively** with Outbound Click-Through Rate (**Pearson `r = -0.4782`**). Links with heavy preview usage (e.g., `DLJ, BIDØ — To the Moon` `25.0%` preview -> `21.9%` CTR; `Anne-Marie — Beautiful` `24.3%` preview -> `32.0%` CTR) convert substantially worse than direct-intent links (`Lil Tecca — REPEAT IT` `0%` preview -> `54.0%` CTR; `Sueco — Paralyzed` `17.4%` preview -> `57.1%` CTR).
"""
    )

    code(
        """
link_meta = df.groupby("linkid").agg(artist=("artist", "first"), track=("track", "first"))
link_ev = pd.crosstab(df["linkid"], df["event"])
for col in ["pageview", "preview", "click"]:
    if col not in link_ev:
        link_ev[col] = 0
links = link_meta.join(link_ev[["pageview", "preview", "click"]]).reset_index()
links["total_events"] = links[["pageview", "preview", "click"]].sum(axis=1)
links["PV_Share_%"] = links["pageview"] / total_pv * 100
links["CTR_%"] = np.where(links["pageview"] > 0, links["click"] / links["pageview"] * 100, np.nan)
links["Preview_%"] = np.where(links["pageview"] > 0, links["preview"] / links["pageview"] * 100, np.nan)
links["Label"] = links["artist"].str.slice(0, 18) + " - " + links["track"].str.slice(0, 20)

top12_links = links.sort_values("pageview", ascending=False).head(12).copy()
hi100 = links[links["pageview"] >= 100].copy()
hi200 = links[links["pageview"] >= 200].copy()

r_prev_ctr, p_prev_ctr = stats.pearsonr(hi100["Preview_%"], hi100["CTR_%"])
print(f"Top 113 links (>=200 PV = {len(hi200)/len(links)*100:.2f}% of links) drive {hi200['pageview'].sum():,} PV ({hi200['pageview'].sum()/total_pv*100:.2f}%)")
print(f"Links >=100 PV (n={len(hi100)}): Pearson corr(Preview_%, CTR_%) = {r_prev_ctr:.4f}, p = {p_prev_ctr:.2e}")

print("\\nTop 12 Landing Pages by Pageviews:")
display(top12_links[["artist", "track", "pageview", "preview", "click", "CTR_%", "Preview_%", "PV_Share_%"]].round(2))

best_ctr_links = hi200.sort_values("CTR_%", ascending=False).head(8)
worst_ctr_links = hi200.sort_values("CTR_%", ascending=True).head(8)
print("\\nHighest-CTR High-Traffic Links (>=200 PV):")
display(best_ctr_links[["artist", "track", "pageview", "preview", "click", "CTR_%", "Preview_%"]].round(2))
print("\\nLowest-CTR High-Traffic Links (>=200 PV):")
display(worst_ctr_links[["artist", "track", "pageview", "preview", "click", "CTR_%", "Preview_%"]].round(2))

fig, axes = plt.subplots(1, 3, figsize=(18.5, 5.8))
fig.suptitle("Landing Page Traffic Concentration & Preview-vs-CTR Dynamics", fontsize=14, fontweight="bold", y=1.02)

# 1. Top 12 Landing Pages (Pageviews vs Clicks)
ax1 = axes[0]
y_l = np.arange(len(top12_links))
ax1.barh(y_l, top12_links["pageview"] / 1e3, color=PALETTE["navy"], height=0.62, label="Pageviews")
ax1.barh(y_l, top12_links["click"] / 1e3, color=PALETTE["emerald"], height=0.38, label="Clicks")
ax1.set_yticks(y_l)
ax1.set_yticklabels(top12_links["Label"], fontsize=8)
ax1.invert_yaxis()
ax1.set_xlim(0, 31.5)
ax1.set_xlabel("Events (Thousands)")
ax1.set_title("Top 12 Landing Links: Volume & CTR")
for i, (_, r) in enumerate(top12_links.iterrows()):
    ax1.text(r["pageview"] / 1e3 + 0.4, i, f"{r['pageview']:,} PV ({r['CTR_%']:.1f}% CTR)", va="center", fontsize=7.5, fontweight="bold")
ax1.legend(loc="lower right", fontsize=8, frameon=True)

# 2. Scatter: Preview Rate vs CTR (links >= 100 PV)
ax2 = axes[1]
sizes = np.clip(np.sqrt(hi100["pageview"]) * 3.5, 22, 420)
ax2.scatter(hi100["Preview_%"], hi100["CTR_%"], s=sizes, alpha=0.62, color=PALETTE["sky"], edgecolors=PALETTE["navy"], linewidth=0.6)
# Regression fit line
m_slope, b_int = np.polyfit(hi100["Preview_%"], hi100["CTR_%"], 1)
x_fit = np.linspace(0, hi100["Preview_%"].max(), 50)
ax2.plot(x_fit, m_slope * x_fit + b_int, color=PALETTE["coral"], linestyle="--", linewidth=2.0, label=f"Linear Fit (r = {r_prev_ctr:.3f}, p = {p_prev_ctr:.1e})")
ax2.set_title("Preview Rate vs. Click-Through Rate (n=169 Links >=100 PV)")
ax2.set_xlabel("Preview Engagement Rate (% of Pageviews)")
ax2.set_ylabel("Outbound Click-Through Rate (%)")
ax2.legend(loc="upper right", fontsize=8.2, frameon=True)

# 3. Highest vs Lowest CTR (>=200 PV) comparison
ax3 = axes[2]
compare_links = pd.concat([best_ctr_links.head(5), worst_ctr_links.head(5)]).copy()
compare_links["Short"] = compare_links["artist"].str.slice(0, 14) + " - " + compare_links["track"].str.slice(0, 15)
y_c = np.arange(len(compare_links))
cols_c = [PALETTE["emerald"]] * 5 + [PALETTE["coral"]] * 5
bars_c = ax3.barh(y_c, compare_links["CTR_%"], color=cols_c, height=0.58)
ax3.set_yticks(y_c)
ax3.set_yticklabels(compare_links["Short"], fontsize=8)
ax3.invert_yaxis()
ax3.set_xlim(0, 68)
ax3.set_xlabel("Click-Through Rate (%)")
ax3.set_title("Best 5 vs. Worst 5 Converting Links (>=200 PV)")
ax3.axvline(overall_ctr, color=PALETTE["navy"], linestyle=":", linewidth=1.6, label=f"Site Avg CTR ({overall_ctr:.1f}%)")
for b, (_, r) in zip(bars_c, compare_links.iterrows()):
    ax3.text(b.get_width() + 0.8, b.get_y() + b.get_height() / 2, f"{r['CTR_%']:.1f}% (Prev {r['Preview_%']:.0f}%)", va="center", fontsize=7.5)
ax3.legend(loc="lower right", fontsize=8, frameon=True)

plt.tight_layout()
plt.savefig(OUT_DIR / "02_landing_pages_preview_vs_ctr.png", bbox_inches="tight")
plt.show()
"""
    )

    md(
        """
---
## 4. Geographic & City-Level Conversion Performance

While referral UTM tags are absent, geographic origin across `212` countries exposes sharp regional conversion disparities:
- **Top 3 Traffic Markets (`54.21%` of pageviews):** Saudi Arabia (`20.33%`), India (`19.21%`), and the United States (`14.67%`).
- **Engagement Contrast:** High-volume **Saudi Arabia** converts only **`32.89%`** to clicks while previewing heavily (`31.05%`), whereas **United States (`45.75%` CTR, `10.49%` preview)**, **India (`42.55%` CTR, `15.02%` preview)**, and **Pakistan (`51.46%` CTR)** convert far more efficiently. Meanwhile **Turkey** shows the weakest engagement among top-10 countries (`26.56%` CTR, `57.27%` estimated unengaged pool).
"""
    )

    code(
        """
ctry = pd.crosstab(df["country"], df["event"])[["pageview", "preview", "click"]].copy()
ctry["Total_Events"] = ctry.sum(axis=1)
ctry["PV_Share_%"] = ctry["pageview"] / total_pv * 100
ctry["CTR_%"] = np.where(ctry["pageview"] > 0, ctry["click"] / ctry["pageview"] * 100, np.nan)
ctry["Preview_Rate_%"] = np.where(ctry["pageview"] > 0, ctry["preview"] / ctry["pageview"] * 100, np.nan)
ctry["Unengaged_Est_%"] = np.clip(100.0 - ((ctry["click"] + ctry["preview"]) / ctry["pageview"] * 100), 0, 100)

top10_ctry = ctry.sort_values("pageview", ascending=False).head(10).reset_index()
display(top10_ctry[["country", "pageview", "preview", "click", "PV_Share_%", "CTR_%", "Preview_Rate_%", "Unengaged_Est_%"]].round(2))

# City breakdown excluding Unknown for clean city ranking (while reporting Unknown separately)
city_tbl = pd.crosstab([df["country"], df["city"]], df["event"])[["pageview", "preview", "click"]].copy()
city_tbl["Total_Events"] = city_tbl.sum(axis=1)
city_tbl["CTR_%"] = np.where(city_tbl["pageview"] > 0, city_tbl["click"] / city_tbl["pageview"] * 100, np.nan)
city_known = city_tbl[city_tbl.index.get_level_values(1) != "Unknown"].sort_values("pageview", ascending=False).head(10).reset_index()
city_known["City_Label"] = city_known["city"] + " (" + city_known["country"].str.slice(0, 3).str.upper() + ")"
display(city_known[["country", "city", "pageview", "preview", "click", "CTR_%"]].round(2))

fig, axes = plt.subplots(1, 3, figsize=(18.5, 5.4))
fig.suptitle("Geographic Traffic Distribution, Conversion Gaps & Top Cities", fontsize=14, fontweight="bold", y=1.03)

# 1. Top 10 Countries Funnel Volume
ax1 = axes[0]
y_g = np.arange(len(top10_ctry))
ax1.barh(y_g, top10_ctry["pageview"] / 1e3, color=PALETTE["navy"], height=0.60, label="Pageviews")
ax1.barh(y_g, top10_ctry["click"] / 1e3, color=PALETTE["emerald"], height=0.36, label="Clicks")
ax1.set_yticks(y_g)
ax1.set_yticklabels(top10_ctry["country"], fontsize=9)
ax1.invert_yaxis()
ax1.set_xlim(0, 36)
ax1.set_xlabel("Events (Thousands)")
ax1.set_title("Top 10 Countries: Pageviews vs. Clicks")
for i, (_, r) in enumerate(top10_ctry.iterrows()):
    ax1.text(r["pageview"] / 1e3 + 0.4, i, f"{r['PV_Share_%']:.1f}% PV | {r['CTR_%']:.1f}% CTR", va="center", fontsize=7.8)
ax1.legend(loc="lower right", fontsize=8, frameon=True)

# 2. Country CTR vs Preview Rate comparison
ax2 = axes[1]
y_g2 = np.arange(len(top10_ctry))
h2 = 0.36
ax2.barh(y_g2 - h2 / 2, top10_ctry["CTR_%"], height=h2, color=PALETTE["emerald"], label="CTR (%)")
ax2.barh(y_g2 + h2 / 2, top10_ctry["Preview_Rate_%"], height=h2, color=PALETTE["amber"], label="Preview Rate (%)")
ax2.set_yticks(y_g2)
ax2.set_yticklabels(top10_ctry["country"], fontsize=9)
ax2.invert_yaxis()
ax2.set_xlim(0, 62)
ax2.set_xlabel("Rate (% of Pageviews)")
ax2.set_title("CTR vs. Preview Engagement by Country")
for i, (c_v, p_v) in enumerate(zip(top10_ctry["CTR_%"], top10_ctry["Preview_Rate_%"])):
    ax2.text(c_v + 0.6, i - h2 / 2, f"{c_v:.1f}%", va="center", fontsize=7.5, color=PALETTE["emerald"], fontweight="bold")
    ax2.text(p_v + 0.6, i + h2 / 2, f"{p_v:.1f}%", va="center", fontsize=7.5, color=PALETTE["amber"], fontweight="bold")
ax2.legend(loc="lower right", fontsize=8, frameon=True)

# 3. Top 10 Known Cities
ax3 = axes[2]
y_ck = np.arange(len(city_known))
bars_ck = ax3.barh(y_ck, city_known["pageview"] / 1e3, color=PALETTE["sky"], height=0.58)
ax3.set_yticks(y_ck)
ax3.set_yticklabels(city_known["City_Label"], fontsize=8.5)
ax3.invert_yaxis()
ax3.set_xlim(0, 17.5)
ax3.set_xlabel("Pageviews (Thousands)")
ax3.set_title("Top 10 Known Cities (Excl. 7.4% Unknown)")
for b, (_, r) in zip(bars_ck, city_known.iterrows()):
    ax3.text(b.get_width() + 0.25, b.get_y() + b.get_height() / 2, f"{r['pageview']:,} ({r['CTR_%']:.1f}% CTR)", va="center", fontsize=7.8)

plt.tight_layout()
plt.savefig(OUT_DIR / "03_geography_engagement_matrix.png", bbox_inches="tight")
plt.show()
"""
    )

    md(
        """
---
## 5. 5 Conversion Optimizations for Alfido Tech & Summary Export

1. **Embed Sticky Outbound CTAs Inside the Preview Player (`r = -0.4782`, `p = 4.84e-11`):** High preview engagement correlates negatively with outbound clicks across high-traffic links (`169` links `>= 100` pageviews). Add an action-oriented primary button directly beside/over the audio scrubber (e.g., *"Continue Listening on Spotify / Apple Music"* highlighted after 10 seconds of preview) so preview plays feed conversion rather than replacing it.
2. **Localize Smart-Link Pages & Streaming Routing for Saudi Arabia & MENA (`20.3%` Traffic, `32.9%` CTR):** Saudi Arabia (`28,873` PV), Iraq (`4,897`), UAE (`2,335`), and Turkey (`2,462`, `26.6%` CTR) preview heavily (`25–31%`) yet click through far less than India (`42.6%`) or the US (`45.8%`). Localize CTA microcopy in Arabic/Turkish and prioritize region-preferred platforms at the top of the smart-link stack.
3. **Add Related-Track Cross-Navigation on Viral Landing Pages (`18.05%` Single-Link Share):** Because `Tesher — Jalebi Baby` draws `40,841` events alone and `113` links (`2.9%`) drive `84.3%` of pageviews, add *"More by Artist / Similar Tracks"* recommendations beneath primary CTAs and A/B test page layouts on lagging high-volume links (`To the Moon 21.9%`, `Agar Tum Sath Ho Remix 26.1%`, `Baeit Maah 28.5%`).
4. **Align Campaign Drops with Weekday High-Intent Traffic (`Thu 41.2%` CTR vs. `Sat 37.8%` CTR):** Thursday generates peak pageviews (`22,366`) and peak click conversion (`41.17%`), whereas Saturday/Sunday see browsing behavior shift toward previews (`21.84%` preview, `37.81%` CTR). Schedule primary promotional launches mid-week (Wed–Thu) and deploy lighter friction-free retargeting CTAs on weekends.
5. **Upgrade Web Log Instrumentation (`session_id`, `user_id`, `timestamp`, `UTM Referrer`, Geo-IP):** Without sub-day timestamps, user/session identifiers, or referrer headers, unique users, session duration, bounce validation, and referral ROI remain unmeasurable (and `7.37%` of cities show `"Unknown"`, `3.15%` lack `ISRC`). Implementing full event-session telemetry unlocks true funnel attribution and ML conversion scoring.
"""
    )

    code(
        """
summary_payload = {
    "dataset": {
        "file": "traffic.csv",
        "total_events": total_events,
        "exact_row_collisions": exact_row_collisions,
        "date_min": str(df["date_dt"].min().date()),
        "date_max": str(df["date_dt"].max().date()),
        "days": int(df["date"].nunique()),
        "pageviews": total_pv,
        "clicks": total_clicks,
        "previews": total_previews,
        "overall_ctr_pct": round(overall_ctr, 2),
        "overall_preview_rate_pct": round(overall_preview_rate, 2),
        "est_unengaged_pct": round(overall_drop_est, 2),
        "unique_links": int(df["linkid"].nunique()),
        "unique_artists": int(df["artist"].nunique()),
        "unique_tracks": int(df["track"].nunique()),
        "unique_countries": int(df["country"].nunique()),
        "unique_cities": int(df["city"].nunique()),
        "unknown_city_events": unknown_city_rows,
        "unknown_city_pct": round(unknown_city_rows / total_events * 100, 2),
        "missing_isrc_events": int(df["isrc_missing_flag"].sum()),
        "missing_isrc_pct": round(float(df["isrc_missing_flag"].mean() * 100), 2),
        "missing_geo_events": int(df["geo_missing_flag"].sum()),
        "hi200_count": int(len(hi200)),
        "hi200_pct_links": round(len(hi200) / len(links) * 100, 2),
        "hi200_pv_share_pct": round(float(hi200["pageview"].sum() / total_pv * 100), 2),
        "preview_ctr_corr_r": round(float(r_prev_ctr), 4),
        "preview_ctr_corr_p": f"{p_prev_ctr:.2e}",
        "top_link_share_pct": round(float(top12_links.iloc[0]["total_events"] / total_events * 100), 2),
    },
    "daily": [
        {
            "date": str(idx),
            "day": str(r["Day"]),
            "pageview": int(r["pageview"]),
            "preview": int(r["preview"]),
            "click": int(r["click"]),
            "total": int(r["Total_Events"]),
            "ctr_pct": float(r["CTR_%"]),
            "preview_rate_pct": float(r["Preview_Rate_%"]),
        }
        for idx, r in daily_df.iterrows()
    ],
    "top_countries": top10_ctry[["country", "pageview", "preview", "click", "PV_Share_%", "CTR_%", "Preview_Rate_%", "Unengaged_Est_%"]].round(2).to_dict(orient="records"),
    "top_cities": city_known[["country", "city", "pageview", "preview", "click", "CTR_%"]].round(2).to_dict(orient="records"),
    "top_links": top12_links[["linkid", "artist", "track", "pageview", "preview", "click", "total_events", "CTR_%", "Preview_%", "PV_Share_%"]].round(2).to_dict(orient="records"),
    "best_ctr_links": best_ctr_links[["artist", "track", "pageview", "preview", "click", "CTR_%", "Preview_%"]].round(2).to_dict(orient="records"),
    "worst_ctr_links": worst_ctr_links[["artist", "track", "pageview", "preview", "click", "CTR_%", "Preview_%"]].round(2).to_dict(orient="records"),
}

with open(OUT_DIR / "task3_summary.json", "w", encoding="utf-8") as f:
    json.dump(summary_payload, f, indent=2)

print("Saved outputs/task3_summary.json and 3 high-DPI Task 3 visualizations successfully.")
"""
    )

    nb["cells"] = cells
    nb["metadata"]["kernelspec"] = {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3",
    }
    nb_path = Path(__file__).parent / "Alfido_Website_Traffic_Analysis.ipynb"
    with open(nb_path, "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print(f"Wrote notebook: {nb_path} ({len(cells)} cells)")
    return nb_path


if __name__ == "__main__":
    build_notebook()
