"""Generate the executive PDF report for Alfido Tech Customer Behavior Analysis."""

import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

BASE_DIR = Path(__file__).parent
OUT_DIR = BASE_DIR / "outputs"
SUMMARY_PATH = OUT_DIR / "analysis_summary.json"
PDF_PATH = BASE_DIR / "Alfido_Customer_Behavior_Report.pdf"

NAVY = colors.HexColor("#1B365D")
SKY = colors.HexColor("#2563EB")
TEAL = colors.HexColor("#008080")
AMBER = colors.HexColor("#D97706")
CORAL = colors.HexColor("#DC2626")
EMERALD = colors.HexColor("#059669")
SLATE = colors.HexColor("#475569")
LIGHT_BG = colors.HexColor("#F8FAFC")
BORDER = colors.HexColor("#CBD5E1")
SOFT_BLUE = colors.HexColor("#EFF6FF")
SOFT_AMBER = colors.HexColor("#FFFBEB")
SOFT_RED = colors.HexColor("#FEF2F2")


def fmt_money_m(val: float) -> str:
    return f"${val / 1e6:,.2f}M"


def fmt_money(val: float) -> str:
    return f"${val:,.0f}"


def draw_header_footer(canvas, doc):
    canvas.saveState()
    page_num = canvas.getPageNumber()
    width, height = letter

    if page_num > 1:
        canvas.setStrokeColor(BORDER)
        canvas.setLineWidth(0.6)
        canvas.line(0.55 * inch, height - 0.48 * inch, width - 0.55 * inch, height - 0.48 * inch)
        canvas.setFont("Helvetica-Bold", 8)
        canvas.setFillColor(NAVY)
        canvas.drawString(0.55 * inch, height - 0.40 * inch, "ALFIDO TECH  |  CUSTOMER BEHAVIOR ANALYSIS REPORT")
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(SLATE)
        canvas.drawRightString(width - 0.55 * inch, height - 0.40 * inch, "Kaggle E-Commerce Dataset (2020-2023)")

    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.6)
    canvas.line(0.55 * inch, 0.48 * inch, width - 0.55 * inch, 0.48 * inch)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(SLATE)
    canvas.drawString(0.55 * inch, 0.32 * inch, "Deliverable: Beginner Level Summary + Task 1 Customer Segmentation & Retention")
    canvas.drawRightString(width - 0.55 * inch, 0.32 * inch, f"Page {page_num}")
    canvas.restoreState()


def scaled_image(path: Path, max_w: float, max_h: float) -> Image:
    img = Image(str(path))
    iw, ih = img.imageWidth, img.imageHeight
    scale = min(max_w / iw, max_h / ih)
    img.drawWidth = iw * scale
    img.drawHeight = ih * scale
    img.hAlign = "CENTER"
    return img


def build_styles():
    styles = getSampleStyleSheet()
    return {
        "banner_kicker": ParagraphStyle(
            "banner_kicker", parent=styles["Normal"], fontName="Helvetica-Bold",
            fontSize=9, textColor=colors.HexColor("#93C5FD"), leading=12
        ),
        "banner_title": ParagraphStyle(
            "banner_title", parent=styles["Title"], fontName="Helvetica-Bold",
            fontSize=20, textColor=colors.white, alignment=TA_LEFT, leading=24, spaceAfter=4
        ),
        "banner_sub": ParagraphStyle(
            "banner_sub", parent=styles["Normal"], fontName="Helvetica",
            fontSize=10, textColor=colors.HexColor("#E2E8F0"), leading=14
        ),
        "h1": ParagraphStyle(
            "h1", parent=styles["Heading1"], fontName="Helvetica-Bold",
            fontSize=14, textColor=NAVY, spaceBefore=4, spaceAfter=6, leading=17
        ),
        "h2": ParagraphStyle(
            "h2", parent=styles["Heading2"], fontName="Helvetica-Bold",
            fontSize=11, textColor=NAVY, spaceBefore=8, spaceAfter=4, leading=14
        ),
        "body": ParagraphStyle(
            "body", parent=styles["Normal"], fontName="Helvetica",
            fontSize=9.2, textColor=colors.HexColor("#1E293B"), leading=13, spaceAfter=5
        ),
        "small": ParagraphStyle(
            "small", parent=styles["Normal"], fontName="Helvetica",
            fontSize=8.0, textColor=SLATE, leading=10.5
        ),
        "kpi_val": ParagraphStyle(
            "kpi_val", parent=styles["Normal"], fontName="Helvetica-Bold",
            fontSize=16, textColor=NAVY, alignment=TA_CENTER, leading=19
        ),
        "kpi_lbl": ParagraphStyle(
            "kpi_lbl", parent=styles["Normal"], fontName="Helvetica-Bold",
            fontSize=7.8, textColor=SLATE, alignment=TA_CENTER, leading=10
        ),
        "kpi_sub": ParagraphStyle(
            "kpi_sub", parent=styles["Normal"], fontName="Helvetica",
            fontSize=7.5, textColor=TEAL, alignment=TA_CENTER, leading=10
        ),
        "tbl_hdr": ParagraphStyle(
            "tbl_hdr", parent=styles["Normal"], fontName="Helvetica-Bold",
            fontSize=7.8, textColor=colors.white, leading=10
        ),
        "tbl_cell": ParagraphStyle(
            "tbl_cell", parent=styles["Normal"], fontName="Helvetica",
            fontSize=7.6, textColor=colors.HexColor("#1E293B"), leading=10
        ),
        "tbl_cell_b": ParagraphStyle(
            "tbl_cell_b", parent=styles["Normal"], fontName="Helvetica-Bold",
            fontSize=7.6, textColor=NAVY, leading=10
        ),
    }


def make_styled_table(data, col_widths, header_bg=NAVY, zebra=True, pad_v=4, pad_h=5):
    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), header_bg),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), pad_v),
        ("BOTTOMPADDING", (0, 0), (-1, -1), pad_v),
        ("LEFTPADDING", (0, 0), (-1, -1), pad_h),
        ("RIGHTPADDING", (0, 0), (-1, -1), pad_h),
    ]
    if zebra:
        for r in range(1, len(data)):
            if r % 2 == 0:
                cmds.append(("BACKGROUND", (0, r), (-1, r), LIGHT_BG))
    tbl.setStyle(TableStyle(cmds))
    return tbl


def build_pdf():
    with open(SUMMARY_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    ds = data["dataset"]
    st = build_styles()
    doc = SimpleDocTemplate(
        str(PDF_PATH),
        pagesize=letter,
        leftMargin=0.55 * inch,
        rightMargin=0.55 * inch,
        topMargin=0.62 * inch,
        bottomMargin=0.60 * inch,
        title="Alfido Tech Customer Behavior Analysis Report",
        author="Alfido Tech Data Analytics",
    )

    page_w = letter[0] - 1.10 * inch
    story = []

    # ================= PAGE 1: COVER & EXECUTIVE OVERVIEW =================
    banner_tbl = Table(
        [[
            Paragraph("ALFIDO TECH  |  DATA ANALYTICS CAPSTONE (BEGINNER + TASK 1)", st["banner_kicker"]),
        ], [
            Paragraph("Customer Behavior Analysis:<br/>Segmentation, Retention &amp; Churn Risk", st["banner_title"]),
        ], [
            Paragraph(
                f"Dataset: Kaggle Customer Behavior Analysis ({ds['primary_file']})  |  "
                f"Coverage: {ds['date_min']} to {ds['date_max']}  |  250,000 Orders across {ds['unique_customers']:,} Customers",
                st["banner_sub"],
            ),
        ]],
        colWidths=[page_w],
    )
    banner_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("LEFTPADDING", (0, 0), (-1, -1), 16),
        ("RIGHTPADDING", (0, 0), (-1, -1), 16),
        ("TOPPADDING", (0, 0), (0, 0), 14),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 14),
        ("TOPPADDING", (0, 1), (0, -1), 2),
        ("BOTTOMPADDING", (0, 0), (0, 1), 2),
    ]))
    story.append(banner_tbl)
    story.append(Spacer(1, 12))

    # KPI Cards
    at_risk_cust = sum(r["customers"] for r in data["risk_matrix"] if r["quadrant"] != "Healthy Retained")
    at_risk_rev = sum(r["revenue"] for r in data["risk_matrix"] if r["quadrant"] != "Healthy Retained")
    kpi_cards = [[
        [Paragraph("TOTAL GROSS REVENUE", st["kpi_lbl"]), Paragraph(fmt_money_m(ds["total_revenue"]), st["kpi_val"]), Paragraph(f"Mean AOV: ${ds['mean_aov']:,.0f}", st["kpi_sub"])],
        [Paragraph("CUSTOMERS & ORDERS", st["kpi_lbl"]), Paragraph(f"{ds['unique_customers']:,}", st["kpi_val"]), Paragraph(f"{ds['rows']:,} orders ({ds['mean_orders_per_cust']} avg)", st["kpi_sub"])],
        [Paragraph("REPEAT BUYER SHARE", st["kpi_lbl"]), Paragraph(f"{100 - ds['one_time_pct']:.1f}%", st["kpi_val"]), Paragraph(f"Median gap: {ds['median_gap_days']} days", st["kpi_sub"])],
        [Paragraph("AT-RISK / LAPSED BASE", st["kpi_lbl"]), Paragraph(f"{at_risk_cust / ds['unique_customers'] * 100:.1f}%", st["kpi_val"]), Paragraph(f"{fmt_money_m(at_risk_rev)} exposed", st["kpi_sub"])],
    ]]
    kpi_tbl = Table(kpi_cards, colWidths=[page_w / 4.0] * 4)
    kpi_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
        ("BOX", (0, 0), (0, 0), 0.8, BORDER),
        ("BOX", (1, 0), (1, 0), 0.8, BORDER),
        ("BOX", (2, 0), (2, 0), 0.8, BORDER),
        ("BOX", (3, 0), (3, 0), 0.8, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(kpi_tbl)
    story.append(Spacer(1, 12))

    story.append(Paragraph("Executive Summary & Project Scope", st["h1"]))
    story.append(Paragraph(
        "This report synthesizes end-to-end exploratory analysis, data quality remediation, RFM + K-Means segmentation, "
        "cohort retention modeling, and churn-dormancy risk quantification on the Kaggle Customer Behavior Analysis archive "
        "(250,000 transactions spanning January 2020 through September 15, 2023). While overall repeat purchasing is exceptionally strong "
        f"({100 - ds['one_time_pct']:.2f}% of customers place 2+ orders), historical revenue of <b>{fmt_money_m(ds['total_revenue'])}</b> faces substantial "
        f"exposure: <b>{at_risk_cust:,} customers ({at_risk_cust / ds['unique_customers'] * 100:.1f}%)</b> representing "
        f"<b>{fmt_money_m(at_risk_rev)}</b> either carry an active churn flag or have been inactive for more than 365 days.",
        st["body"],
    ))

    story.append(Paragraph("Dataset Archive Audit: Custom Ratios vs. Large Baseline", st["h2"]))
    fname_b = ParagraphStyle("fname_b", parent=st["tbl_cell_b"], fontSize=6.9, leading=9.0)
    fname_n = ParagraphStyle("fname_n", parent=st["tbl_cell"], fontSize=6.9, leading=9.0)
    audit_tbl_data = [
        [Paragraph(h, st["tbl_hdr"]) for h in ["Archive File", "Shape", "Customers", "Category Mix", "Payment Rails", "Selection Decision"]],
        [
            Paragraph("ecommerce_customer_data_custom_ratios.csv", fname_b),
            Paragraph("250,000 x 13", st["tbl_cell"]),
            Paragraph("49,673", st["tbl_cell"]),
            Paragraph("Clothing 30.0%, Books 30.0%, Electronics 20.1%, Home 19.9%", st["tbl_cell"]),
            Paragraph("Credit Card 40.2%, PayPal 29.9%, Cash 20.0%, Crypto 9.9%", st["tbl_cell"]),
            Paragraph("<b>Primary Dataset:</b> captures realistic category skew &amp; 4th Crypto channel", st["tbl_cell"]),
        ],
        [
            Paragraph("ecommerce_customer_data_large.csv", fname_n),
            Paragraph("250,000 x 13", st["tbl_cell"]),
            Paragraph("49,661", st["tbl_cell"]),
            Paragraph("Uniform ~25.0% across all 4 categories", st["tbl_cell"]),
            Paragraph("Uniform ~33.3% across Card, PayPal, Cash (no Crypto)", st["tbl_cell"]),
            Paragraph("Audited for baseline comparison only", st["tbl_cell"]),
        ],
    ]
    story.append(make_styled_table(audit_tbl_data, [2.22*inch, 0.72*inch, 0.74*inch, 1.24*inch, 1.24*inch, 1.24*inch]))
    story.append(Spacer(1, 10))

    story.append(Paragraph("Analytical Workflow & Key Findings Preview", st["h2"]))
    workflow_rows = [
        [Paragraph(h, st["tbl_hdr"]) for h in ["Stage", "Methods Applied", "Headline Outcome"]],
        [Paragraph("1. Beginner EDA", st["tbl_cell_b"]), Paragraph("Type audit, mean/median/mode, 4 visual charts", st["tbl_cell"]), Paragraph("Clothing + Books drive 60.1% of revenue ($409.5M); Sept 2023 is partial (15 days)", st["tbl_cell"])],
        [Paragraph("2. Cleaning &amp; Features", st["tbl_cell_b"]), Paragraph("Duplicate column removal, missingness flags, RFM rollup", st["tbl_cell"]), Paragraph("Dropped duplicate Age col; preserved 19.04% Returns nulls; audited Price*Qty gap", st["tbl_cell"])],
        [Paragraph("3. Segmentation", st["tbl_cell_b"]), Paragraph("RFM Quintiles + K-Means (k=4) on log1p(RFM)", st["tbl_cell"]), Paragraph("Top 2 tiers (49.6% of base) deliver 67.0% of revenue ($456.3M); $62.78M exposed in Loyalists", st["tbl_cell"])],
        [Paragraph("4. Retention &amp; Risk", st["tbl_cell_b"]), Paragraph("Cohort heatmap, purchase cadence, 2x2 Churn x Dormancy", st["tbl_cell"]), Paragraph("~73-74% YoY retention; RFM decoupled from Churn (|r|&lt;0.005) requiring 2D risk matrix", st["tbl_cell"])],
    ]
    story.append(make_styled_table(workflow_rows, [1.25*inch, 2.35*inch, 3.80*inch]))

    # ================= PAGE 2: BEGINNER LEVEL ONE-PAGE SUMMARY =================
    story.append(PageBreak())
    story.append(Paragraph("Beginner Level Deliverable: Summary Statistics, Core Charts &amp; 3 Insights", st["h1"]))
    story.append(Paragraph(
        "Descriptive audit across all 13 raw columns of <i>ecommerce_customer_data_custom_ratios.csv</i> (250,000 rows), "
        "four core exploratory charts (bar, line, histogram, donut), and three foundational insights for Alfido Tech.",
        st["body"],
    ))

    # Compact Beginner Summary Table (fits cleanly without mid-word wrapping)
    tbl_sm = ParagraphStyle("tbl_sm", parent=st["tbl_cell"], fontSize=7.0, leading=8.8)
    tbl_sm_b = ParagraphStyle("tbl_sm_b", parent=st["tbl_cell_b"], fontSize=7.0, leading=8.8)
    b_rows = [[Paragraph(h, st["tbl_hdr"]) for h in ["Column", "Dtype", "Missing (%)", "Unique", "Mean", "Median", "Mode", "Range (Min – Max)"]]]
    for rec in data["beginner_stats"]:
        col_name = str(rec["Column"])
        if col_name == "Purchase Date":
            rng_str = f"{str(rec['Min'])[:10]} to {str(rec['Max'])[:10]}"
        else:
            rng_str = f"{rec['Min']} to {rec['Max']}"
        b_rows.append([
            Paragraph(col_name, tbl_sm_b),
            Paragraph(str(rec["Dtype"]), tbl_sm),
            Paragraph(f"{rec['Missing_Count']:,} ({rec['Missing_%']}%)", tbl_sm),
            Paragraph(f"{rec['Unique_Values']:,}", tbl_sm),
            Paragraph(str(rec["Mean"]), tbl_sm),
            Paragraph(str(rec["Median"]), tbl_sm),
            Paragraph(str(rec["Mode"]), tbl_sm),
            Paragraph(rng_str, tbl_sm),
        ])
    story.append(make_styled_table(b_rows, [1.34*inch, 0.46*inch, 0.94*inch, 0.50*inch, 0.60*inch, 0.52*inch, 1.24*inch, 1.80*inch], pad_v=1.8, pad_h=3.5))
    story.append(Spacer(1, 5))

    story.append(scaled_image(OUT_DIR / "01_beginner_eda_summary.png", page_w, 2.85 * inch))
    story.append(Spacer(1, 5))

    # 3 Actionable Insights Callout Box
    insights_box = Table([[
        Paragraph(
            "<b>One-Page Executive Takeaways — 3 Actionable Insights for Alfido Tech:</b><br/>"
            "<b>1. Double Down on Clothing &amp; Books (~60.1% Revenue Core):</b> Clothing ($204.5M, 30.0%) and Books ($204.9M, 30.0%) generate $409.5M of the $681.3M total; cross-category bundles into Electronics (20.1%) and Home (19.9%) can lift multi-category basket size.<br/>"
            "<b>2. Streamline Digital Checkout &amp; Track Crypto Buyers:</b> Credit Card (40.2%) and PayPal (29.9%) account for 70.1% of orders while Crypto represents 9.9% (24,783 orders); frictionless 1-click checkout and crypto-friendly loyalty promos protect conversion.<br/>"
            "<b>3. Remediate Critical Data Telemetry Gaps:</b> <i>Customer Age</i> duplicates <i>Age</i> identically, <i>Returns</i> is missing in 19.04% (47,596 rows), and <i>Total Purchase Amount</i> matches <i>Price x Quantity</i> in only 48 rows—requiring warehouse return enforcement and order-line reconciliation.",
            ParagraphStyle("box_sm", parent=st["body"], fontSize=8.3, leading=11.2, spaceAfter=0),
        )
    ]], colWidths=[page_w])
    insights_box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), SOFT_BLUE),
        ("BOX", (0, 0), (-1, -1), 0.9, SKY),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(insights_box)

    # ================= PAGE 3: DATA CLEANING, FEATURE ENGINEERING & DRIVERS =================
    story.append(PageBreak())
    story.append(Paragraph("Task 1 — Data Cleaning, Feature Engineering &amp; Behavioral Drivers", st["h1"]))

    cleaning_tbl = [
        [Paragraph(h, st["tbl_hdr"]) for h in ["Data Quality Issue", "Observed Scope", "Remediation Applied"]],
        [Paragraph("Duplicate Age Field", st["tbl_cell_b"]), Paragraph("0 mismatches between Age and Customer Age across 250,000 rows", st["tbl_cell"]), Paragraph("Verified 100% redundancy and dropped Customer Age", st["tbl_cell"])],
        [Paragraph("Missing Returns Outcomes", st["tbl_cell_b"]), Paragraph("47,596 nulls (19.04%); non-nulls split ~50/50 (49.79% returned)", st["tbl_cell"]), Paragraph("Avoided biased 0-imputation; engineered Return_Status ('Unknown') &amp; Return_Missing_Flag", st["tbl_cell"])],
        [Paragraph("Order Total vs. Line Item", st["tbl_cell_b"]), Paragraph("Only 48/250,000 rows satisfy Total Purchase Amount == Price x Qty", st["tbl_cell"]), Paragraph("Preserved Total Purchase Amount ($100-$5,350) as order revenue; logged Line_Item_Value gap", st["tbl_cell"])],
        [Paragraph("Timestamp &amp; Partial Cutoff", st["tbl_cell_b"]), Paragraph("Purchase Date stored as text; Sept 2023 ends on Sept 15 (2,672 orders)", st["tbl_cell"]), Paragraph("Parsed datetime64; extracted Year/Month/Quarter; flagged Sep 2023 as partial month", st["tbl_cell"])],
        [Paragraph("Customer Rollup Integrity", st["tbl_cell_b"]), Paragraph("Each Customer ID maps to 1 immutable Name, Gender, Age &amp; Churn label", st["tbl_cell"]), Paragraph("Aggregated 250k orders into 49,673 customer profiles with RFM + tenure + gap features", st["tbl_cell"])],
    ]
    story.append(make_styled_table(cleaning_tbl, [1.55*inch, 2.70*inch, 3.15*inch], pad_v=4))
    story.append(Spacer(1, 10))

    story.append(Paragraph("Demographic &amp; Channel Statistical Drivers", st["h2"]))
    story.append(Paragraph(
        f"Statistical hypothesis testing isolates a highly significant positive relationship between customer age and order spend "
        f"(<b>Pearson r = {data['stats_tests']['age_vs_amount_r']}, p = {data['stats_tests']['age_vs_amount_p']}</b>): average order value climbs "
        "monotonically from <b>$2,614 (Ages 18–25)</b> to <b>$2,817 (Ages 56–70)</b>, yielding a <b>+7.55% Lifetime Spend lift</b> ($13,183 vs. $14,178) "
        "despite identical order frequency (~5.03 orders). Conversely, Ages 18–25 record the highest churn rate (<b>20.92%</b> vs. 19.75% for 26–35). "
        "Payment mix remains steady across 2020–2023 (Credit Card ~40.2%, PayPal ~29.9%, Cash ~20.0%, Crypto ~9.9%).",
        st["body"],
    ))
    story.append(Spacer(1, 6))
    story.append(scaled_image(OUT_DIR / "02_demographic_return_drivers.png", page_w, 3.05 * inch))
    story.append(Spacer(1, 8))

    age_tbl_data = [[Paragraph(h, st["tbl_hdr"]) for h in ["Age Band", "Customers", "Mean LTV ($)", "Mean Order Value ($)", "Mean Frequency", "Churn Rate (%)"]]]
    for row in data["age_summary"]:
        age_tbl_data.append([
            Paragraph(row["AgeBand"], st["tbl_cell_b"]),
            Paragraph(f"{row['Customers']:,}", st["tbl_cell"]),
            Paragraph(fmt_money(row["Mean_LTV"]), st["tbl_cell"]),
            Paragraph(fmt_money(row["Mean_AOV"]), st["tbl_cell"]),
            Paragraph(f"{row['Mean_Freq']:.2f}", st["tbl_cell"]),
            Paragraph(f"{row['Churn_Rate'] * 100:.2f}%", st["tbl_cell"]),
        ])
    story.append(make_styled_table(age_tbl_data, [1.10*inch, 1.15*inch, 1.25*inch, 1.45*inch, 1.25*inch, 1.20*inch], pad_v=3.5))

    # ================= PAGE 4: CUSTOMER SEGMENTATION (RFM + K-MEANS) =================
    story.append(PageBreak())
    story.append(Paragraph("Customer Segmentation: RFM Scoring &amp; K-Means Clustering (k = 4)", st["h1"]))
    sil_map = {item["k"]: item["Silhouette"] for item in data["kmeans_eval"]}
    story.append(Paragraph(
        "We combined rule-based RFM quintiles (1–5) with unsupervised K-Means clustering on <i>log1p</i>-transformed, Z-standardized "
        f"[Recency, Frequency, Monetary] across all 49,673 customers. While <b>k=3</b> yields the higher silhouette score ({sil_map[3]:.4f}), "
        f"<b>k=4 (silhouette = {sil_map[4]:.4f})</b> cleanly separates <b>Active Recent Champions</b> from <b>High-Value Loyalists</b> and splits "
        "<b>Moderate Lapsing Core</b> from <b>Dormant Low-Engagement</b>, creating four distinct lifecycle playbooks.",
        st["body"],
    ))
    story.append(Spacer(1, 4))
    story.append(scaled_image(OUT_DIR / "03_rfm_kmeans_segments.png", page_w, 2.85 * inch))
    story.append(Spacer(1, 8))

    seg_tbl_data = [[Paragraph(h, st["tbl_hdr"]) for h in [
        "Segment (k=4)", "Customers", "Base %", "Recency (Mean/Med)", "Avg Freq", "Avg LTV", "Revenue ($M)", "Rev %", "Churn %", "Exposed ($M)"
    ]]]
    for s in data["segments"]:
        seg_tbl_data.append([
            Paragraph(s["segment"], st["tbl_cell_b"]),
            Paragraph(f"{s['customers']:,}", st["tbl_cell"]),
            Paragraph(f"{s['customer_share_pct']:.1f}%", st["tbl_cell"]),
            Paragraph(f"{s['mean_recency']:.0f}d / {s['median_recency']:.0f}d", st["tbl_cell"]),
            Paragraph(f"{s['mean_freq']:.2f}", st["tbl_cell"]),
            Paragraph(fmt_money(s["mean_monetary"]), st["tbl_cell"]),
            Paragraph(fmt_money_m(s["total_revenue"]), st["tbl_cell"]),
            Paragraph(f"{s['revenue_share_pct']:.1f}%", st["tbl_cell"]),
            Paragraph(f"{s['churn_rate_pct']:.1f}%", st["tbl_cell"]),
            Paragraph(fmt_money_m(s["revenue_at_risk"]), st["tbl_cell_b"]),
        ])
    story.append(make_styled_table(
        seg_tbl_data,
        [1.34*inch, 0.75*inch, 0.52*inch, 0.86*inch, 0.52*inch, 0.62*inch, 0.70*inch, 0.46*inch, 0.51*inch, 0.72*inch],
        pad_v=3.5, pad_h=3.5
    ))
    story.append(Spacer(1, 8))

    story.append(Paragraph("Segment Action Profiles", st["h2"]))
    seg_notes = [
        ("High-Value Loyalists (31.6% base | 46.3% revenue):", "Highest purchase frequency (7.10 orders) and LTV ($20,067), generating $315.38M. With 19.89% flagged churn, $62.78M in lifetime revenue is at risk—Alfido Tech's #1 retention priority."),
        ("Active Recent Champions (18.0% base | 20.7% revenue):", "Ultra-recent purchasers (median 27 days) averaging 5.82 orders ($15,772 LTV). Prime candidates for VIP tier enrollment and cross-category Electronics/Home upsells."),
        ("Moderate Lapsing Core (36.6% base | 28.6% revenue):", "Largest cohort (18,156 buyers, $194.63M) drifting toward inactivity (median 282 days recency). Best addressed via automated Day-150/Day-365 replenishment nudges."),
        ("Dormant Low-Engagement (13.8% base | 4.5% revenue):", "Low frequency (1.95 orders) and deep inactivity (median 458 days). Avoid expensive paid retargeting; limit outreach to low-cost automated discount blasts."),
    ]
    for title, desc in seg_notes:
        story.append(Paragraph(f"<b>{title}</b> {desc}", st["body"]))

    # ================= PAGE 5: PURCHASE PATTERNS, COHORT RETENTION & CHURN AUDIT =================
    story.append(PageBreak())
    story.append(Paragraph("Purchase Patterns, Cohort Retention &amp; Decoupled Churn Audit", st["h1"]))
    story.append(Paragraph(
        f"Customer repeat behavior is structurally robust: only <b>{ds['one_time_buyers']:,} customers ({ds['one_time_pct']:.2f}%)</b> made a single purchase, "
        f"while <b>{100 - ds['one_time_pct']:.2f}%</b> are multi-order buyers (mean {ds['mean_orders_per_cust']} orders). "
        f"Among repeat transitions, the median inter-purchase gap is <b>{ds['median_gap_days']} days</b> (IQR: {ds['iqr_gap_days'][0]}–{ds['iqr_gap_days'][1]} days). "
        "Annual cohorts exhibit strong multi-year engagement (~73–74% YoY active retention from 2020 to 2022, and ~61–62% in partial YTD 2023 through Sep 15).",
        st["body"],
    ))
    story.append(Spacer(1, 4))
    story.append(scaled_image(OUT_DIR / "04_purchase_patterns_retention.png", page_w, 2.75 * inch))
    story.append(Spacer(1, 8))

    story.append(Paragraph("Why RFM Alone Cannot Predict the Churn Label (2×2 Risk Matrix Rationale)", st["h2"]))
    rfm_corr = data["stats_tests"]["rfm_churn_corr"]
    story.append(Paragraph(
        f"Audit of the explicit <i>Churn</i> indicator ({ds['customer_churn_rate_pct']}% of customers) reveals near-zero linear correlation with "
        f"Recency (r={rfm_corr['Recency']}), Frequency (r={rfm_corr['Frequency']}), Monetary (r={rfm_corr['Monetary']}), and Return Rate (r={rfm_corr['ObservedReturnRate']}). "
        "Consequently, relying solely on inactivity misses active churn-flagged buyers, while relying solely on the churn flag misses unflagged dormant accounts.",
        st["body"],
    ))
    story.append(Spacer(1, 4))
    story.append(scaled_image(OUT_DIR / "05_churn_dormancy_risk.png", page_w, 2.80 * inch))

    # ================= PAGE 6: 2x2 RISK MATRIX & 5 RECOMMENDATIONS =================
    story.append(PageBreak())
    story.append(Paragraph("2×2 Churn &amp; Dormancy Risk Summary and Strategic Roadmap", st["h1"]))

    risk_tbl_data = [[Paragraph(h, st["tbl_hdr"]) for h in ["Risk Quadrant", "Customers", "Base %", "Historical Revenue", "Revenue %", "Mean LTV ($)", "Operational Mandate"]]]
    mandates = {
        "Healthy Retained": "Maintain cadence; cross-sell & loyalty upgrades",
        "Silent Dormant (>365d, Churn=0)": "Automated win-back offers & category reactivation",
        "Active Churned Risk (<=365d, Churn=1)": "Urgent VIP retention & exit-survey outreach",
        "Dual-Risk Lost (>365d, Churn=1)": "Low-cost reactivation test; suppress heavy ad spend",
    }
    for r in data["risk_matrix"]:
        risk_tbl_data.append([
            Paragraph(r["quadrant"], st["tbl_cell_b"]),
            Paragraph(f"{r['customers']:,}", st["tbl_cell"]),
            Paragraph(f"{r['customer_pct']:.2f}%", st["tbl_cell"]),
            Paragraph(fmt_money_m(r["revenue"]), st["tbl_cell"]),
            Paragraph(f"{r['revenue_pct']:.2f}%", st["tbl_cell"]),
            Paragraph(fmt_money(r["mean_ltv"]), st["tbl_cell"]),
            Paragraph(mandates[r["quadrant"]], st["tbl_cell"]),
        ])
    story.append(make_styled_table(risk_tbl_data, [1.55*inch, 0.72*inch, 0.56*inch, 0.95*inch, 0.65*inch, 0.72*inch, 2.25*inch], pad_v=4))
    story.append(Spacer(1, 12))

    story.append(Paragraph("5 Actionable Recommendations for Alfido Tech", st["h1"]))
    recs = [
        (
            "1. Protect High-Value Loyalists via VIP Retention Tiers ($62.78M Revenue at Risk)",
            "Target the 15,716 High-Value Loyalists (46.3% of total revenue) with tiered loyalty perks—free priority shipping, early access to Clothing/Books drops, and dedicated concierge support—before churn signals escalate.",
            "Immediate (0–30 days)  |  Expected Impact: Defend $10M–$15M in annual recurring spend",
        ),
        (
            "2. Deploy 150-Day Replenishment &amp; 365-Day Win-Back Triggers ($103.0M Silent Dormant Pool)",
            "Align CRM lifecycle triggers to the observed 148.1-day median repurchase cycle: send dynamic category reminders at Day 150 and escalating win-back incentives at Day 365 to recover the 10,068 unflagged Silent Dormant accounts.",
            "Short-Term (30–60 days)  |  Expected Impact: +8–12% reactivation among Moderate &amp; Silent Dormant tiers",
        ),
        (
            "3. Tailor Age-Segmented Offers (18–25 Churn Defense vs. 56–70 Premium Merchandising)",
            "Address elevated churn among Ages 18–25 (20.92%, lowest AOV $2,614) with mobile-first loyalty rewards and starter bundles, while serving Ages 56–70 (+7.55% higher AOV at $2,817) with curated Home &amp; Electronics premium bundles.",
            "Medium-Term (60–90 days)  |  Expected Impact: -1.5 pp youth churn &amp; higher cross-category basket AOV",
        ),
        (
            "4. Close Return Telemetry Gaps (19.04% Missing) &amp; Reduce ~50% Return Friction",
            "Enforce mandatory return-status capture in order management pipelines to eliminate the 47,596-order blind spot, and audit sizing/fit/quality drivers across Clothing and Books where nearly half of observed orders are returned.",
            "Short-Term (30–60 days)  |  Expected Impact: 100% return visibility &amp; meaningful reverse-logistics savings",
        ),
        (
            "5. Instrument Behavioral Engagement Signals Beyond Transactional RFM",
            "Because RFM variables correlate near zero with Churn (|r| &lt; 0.005), 7,436 recently active customers ($110.7M revenue) carry Churn=1 without recency decay. Integrate web/app session frequency, support tickets, NPS, and cart abandonment into churn ML models.",
            "Strategic (90+ days)  |  Expected Impact: Predictive early warning for active high-spend churners",
        ),
    ]
    for title, detail, tag in recs:
        card = Table(
            [[Paragraph(f"<b>{title}</b><br/>{detail}<br/><font color='#008080'><i>{tag}</i></font>", st["body"])]],
            colWidths=[page_w],
        )
        card.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
            ("LINEBEFORE", (0, 0), (0, 0), 3.0, NAVY),
            ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
            ("LEFTPADDING", (0, 0), (-1, -1), 10),
            ("RIGHTPADDING", (0, 0), (-1, -1), 10),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(KeepTogether([card, Spacer(1, 6)]))

    doc.build(story, onFirstPage=draw_header_footer, onLaterPages=draw_header_footer)
    print(f"Generated PDF report: {PDF_PATH} ({PDF_PATH.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build_pdf()
