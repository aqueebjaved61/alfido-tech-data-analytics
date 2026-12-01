"""Generate strictly 1-page executive submission PDFs for Alfido Tech Tasks 1-4."""

import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).parent

NAVY = colors.HexColor("#1B365D")
SKY = colors.HexColor("#2563EB")
TEAL = colors.HexColor("#0D9488")
AMBER = colors.HexColor("#D97706")
SLATE = colors.HexColor("#475569")
LIGHT_BG = colors.HexColor("#F8FAFC")
BORDER = colors.HexColor("#CBD5E1")
SOFT_BLUE = colors.HexColor("#EFF6FF")


def load_json(rel_path: str) -> dict:
    with open(ROOT / rel_path, "r", encoding="utf-8") as f:
        return json.load(f)


def scaled_img(path: Path, max_w: float, max_h: float) -> Image:
    im = Image(str(path))
    sc = min(max_w / im.imageWidth, max_h / im.imageHeight)
    im.drawWidth = im.imageWidth * sc
    im.drawHeight = im.imageHeight * sc
    im.hAlign = "CENTER"
    return im


def build_one_pager(cfg: dict):
    out_pdf = ROOT / cfg["folder"] / cfg["pdf_name"]
    doc = SimpleDocTemplate(
        str(out_pdf),
        pagesize=letter,
        leftMargin=0.45 * inch,
        rightMargin=0.45 * inch,
        topMargin=0.38 * inch,
        bottomMargin=0.35 * inch,
        title=cfg["title"],
        author="Alfido Tech Intern",
    )
    w = letter[0] - 0.90 * inch
    styles = getSampleStyleSheet()

    s_kicker = ParagraphStyle("k", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8.0, textColor=colors.HexColor("#93C5FD"), leading=10)
    s_title = ParagraphStyle("t", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=15.0, textColor=colors.white, leading=18)
    s_sub = ParagraphStyle("s", parent=styles["Normal"], fontName="Helvetica", fontSize=8.2, textColor=colors.HexColor("#E2E8F0"), leading=11)
    s_h = ParagraphStyle("h", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=10.0, textColor=NAVY, leading=12.5, spaceBefore=3, spaceAfter=2.5)
    s_body = ParagraphStyle("b", parent=styles["Normal"], fontName="Helvetica", fontSize=8.1, textColor=colors.HexColor("#1E293B"), leading=10.8, spaceAfter=2)
    s_link = ParagraphStyle("lnk", parent=styles["Normal"], fontName="Helvetica", fontSize=7.8, textColor=colors.HexColor("#1E293B"), leading=10.2)
    s_kl = ParagraphStyle("kl", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=6.8, textColor=SLATE, alignment=TA_CENTER, leading=8.5)
    s_kv = ParagraphStyle("kv", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=13.0, textColor=NAVY, alignment=TA_CENTER, leading=15.5)
    s_ks = ParagraphStyle("ks", parent=styles["Normal"], fontName="Helvetica", fontSize=6.8, textColor=TEAL, alignment=TA_CENTER, leading=8.5)
    s_foot = ParagraphStyle("ft", parent=styles["Normal"], fontName="Helvetica", fontSize=7.2, textColor=SLATE, alignment=TA_CENTER, leading=9)

    story = []

    # 1. Header Banner
    banner = Table([[
        Paragraph(cfg["kicker"], s_kicker),
    ], [
        Paragraph(cfg["title"], s_title),
    ], [
        Paragraph(cfg["subtitle"], s_sub),
    ]], colWidths=[w])
    banner.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (0, 0), 8),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 8),
        ("TOPPADDING", (0, 1), (0, -1), 1.5),
        ("BOTTOMPADDING", (0, 0), (0, 1), 1.5),
    ]))
    story.append(banner)
    story.append(Spacer(1, 5))

    # 2. Code & Asset Links Box
    links_box = Table([[
        Paragraph(
            f"<b>GitHub Code &amp; Notebook Link:</b> <font color='#2563EB'>https://github.com/aqueebjaved61/alfido-tech-data-analytics/blob/main/{cfg['folder']}/{cfg['notebook']}</font><br/>"
            f"<b>GitHub Full Report / Slides Link:</b> <font color='#2563EB'>https://github.com/aqueebjaved61/alfido-tech-data-analytics/blob/main/{cfg['folder']}/{cfg['full_report']}</font><br/>"
            f"<b>Dataset / Asset Link:</b> <font color='#2563EB'>{cfg['drive_link']}</font>",
            s_link,
        )
    ]], colWidths=[w])
    links_box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), SOFT_BLUE),
        ("BOX", (0, 0), (-1, -1), 0.7, SKY),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 4.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
    ]))
    story.append(links_box)
    story.append(Spacer(1, 5))

    # 3. 4 Mini KPI Cards
    kpi_row = [[
        [Paragraph(lbl, s_kl), Paragraph(val, s_kv), Paragraph(sub, s_ks)]
        for lbl, val, sub in cfg["kpis"]
    ]]
    kpi_tbl = Table(kpi_row, colWidths=[w / 4.0] * 4)
    kpi_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
        ("BOX", (0, 0), (0, 0), 0.6, BORDER),
        ("BOX", (1, 0), (1, 0), 0.6, BORDER),
        ("BOX", (2, 0), (2, 0), 0.6, BORDER),
        ("BOX", (3, 0), (3, 0), 0.6, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(kpi_tbl)
    story.append(Spacer(1, 5))

    # 4. Short Executive Summary
    story.append(Paragraph("Executive Summary", s_h))
    story.append(Paragraph(cfg["summary"], s_body))

    # 5. Embedded Visualizations (2 side-by-side charts)
    story.append(Paragraph("Key Visualizations &amp; Analytical Evidence", s_h))
    col_w = (w - 0.14 * inch) / 2.0
    img1 = scaled_img(ROOT / cfg["folder"] / "outputs" / cfg["img_left"], col_w, 2.30 * inch)
    img2 = scaled_img(ROOT / cfg["folder"] / "outputs" / cfg["img_right"], col_w, 2.30 * inch)
    img_tbl = Table([[img1, img2]], colWidths=[w / 2.0, w / 2.0])
    img_tbl.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("BOX", (0, 0), (0, 0), 0.5, BORDER),
        ("BOX", (1, 0), (1, 0), 0.5, BORDER),
        ("PADDING", (0, 0), (-1, -1), 3),
    ]))
    story.append(img_tbl)
    story.append(Spacer(1, 4))

    # 6. Actionable Recommendations
    story.append(Paragraph(cfg["recs_title"], s_h))
    rec_items = "<br/>".join(f"<b>{i}.</b> {txt}" for i, txt in enumerate(cfg["recs"], 1))
    rec_box = Table([[Paragraph(rec_items, s_body)]], colWidths=[w])
    rec_box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
        ("LINEBEFORE", (0, 0), (0, 0), 2.5, NAVY),
        ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(rec_box)
    story.append(Spacer(1, 4))
    story.append(Paragraph(cfg["footer"], s_foot))

    doc.build(story)
    print(f"Created 1-page submission PDF: {out_pdf} ({out_pdf.stat().st_size:,} bytes)")


def main():
    t1 = load_json("alfido-customer-behavior/outputs/analysis_summary.json")
    t2 = load_json("alfido-sales-performance/outputs/task2_summary.json")
    t3 = load_json("alfido-website-traffic/outputs/task3_summary.json")
    t4 = load_json("alfido-open-case/outputs/task4_summary.json")

    t1_ds = t1["dataset"]
    t2_ds = t2["dataset"]
    t3_ds = t3["dataset"]
    t4_ds = t4["dataset"]

    configs = [
        {
            "folder": "alfido-customer-behavior",
            "pdf_name": "Task_1_Submission_1Page.pdf",
            "kicker": "ALFIDO TECH DATA ANALYTICS INTERNSHIP  |  BEGINNER LEVEL + TASK 1 SUBMISSION",
            "title": "Task 1: Customer Behavior Analysis (1-Page Executive Summary)",
            "subtitle": f"Kaggle Dataset: ecommerce_customer_data_custom_ratios.csv ({t1_ds['rows']:,} Orders | {t1_ds['unique_customers']:,} Customers | {t1_ds['date_min']} to {t1_ds['date_max']})",
            "notebook": "Alfido_Customer_Behavior_Analysis.ipynb",
            "full_report": "Alfido_Customer_Behavior_Report.pdf",
            "drive_link": "https://drive.google.com/file/d/1En8d3nAePdebwtlQttfV4drmCk5UDA_C/view?usp=drive_link  |  https://drive.google.com/file/d/1aOaHixkNDnlu4fqb1iqGO7T_nR_GccmG/view?usp=drive_link",
            "kpis": [
                ("GROSS REVENUE", f"${t1_ds['total_revenue']/1e6:.2f}M", f"Mean AOV: ${t1_ds['mean_aov']:,.0f}"),
                ("REPEAT BUYERS", f"{100 - t1_ds['one_time_pct']:.1f}%", f"Median gap: {t1_ds['median_gap_days']}d"),
                ("TOP SEGMENT REV", f"{t1['segments'][0]['revenue_share_pct']}%", "High-Value Loyalists ($315.4M)"),
                ("REVENUE EXPOSED", "$239.02M", "40.3% Churned or >365d Dormant"),
            ],
            "summary": (
                f"Audited both 250,000-row Kaggle CSVs and selected <i>ecommerce_customer_data_custom_ratios.csv</i> (49,673 customers, $681.34M revenue) "
                "for realistic category/payment skews. Cleaned duplicate <i>Customer Age</i>, preserved 19.04% missing <i>Returns</i> as explicit flags, and "
                "combined RFM Quintiles with K-Means (k=4, Silhouette 0.3138). High-Value Loyalists and Active Champions (49.6% of users) generate 67.0% "
                "of revenue, yet ~20% uniform churn across RFM tiers puts $62.78M at risk in Loyalists alone alongside 10,068 unflagged Silent Dormant buyers ($103.0M)."
            ),
            "img_left": "03_rfm_kmeans_segments.png",
            "img_right": "05_churn_dormancy_risk.png",
            "recs_title": "5 Actionable Recommendations for Alfido Tech",
            "recs": [
                "<b>VIP Loyalty Defense ($62.78M Exposed):</b> Target 15,716 High-Value Loyalists with express shipping and early category access before exit.",
                "<b>150d / 365d Automated Win-Back ($103.0M Pool):</b> Align CRM triggers to the 148.1-day median repurchase cycle to reactivate Silent Dormant buyers.",
                "<b>Age-Segmented Offers:</b> Combat peak Youth churn (20.92% in 18–25) with entry bundles; upsell 56–70 shoppers (+7.55% AOV lift at $2,817).",
                "<b>Close 19.04% Return Blind Spot:</b> Enforce mandatory return logging and audit fit/quality in Clothing &amp; Books (~50% observed return rate).",
                "<b>Behavioral Churn Telemetry:</b> Since RFM correlates near zero with Churn (|r|&lt;0.005), capture session drops, NPS, and cart abandonment.",
            ],
            "footer": "Executed Notebook (12 cells, 0 errors) &amp; 6-Page Detailed PDF available in GitHub / Drive links above.",
        },
        {
            "folder": "alfido-sales-performance",
            "pdf_name": "Task_2_Submission_1Page.pdf",
            "kicker": "ALFIDO TECH DATA ANALYTICS INTERNSHIP  |  TASK 2 SUBMISSION",
            "title": "Task 2: Sales Performance Analysis (1-Page Executive Summary)",
            "subtitle": f"Kaggle Dataset: superstore_final_dataset.csv ({t2_ds['clean_rows']:,} Clean Items | {t2_ds['total_orders']:,} Orders | {t2_ds['date_min']} to {t2_ds['date_max']})",
            "notebook": "Alfido_Sales_Performance_Analysis.ipynb",
            "full_report": "Alfido_Sales_Performance_Report.pdf",
            "drive_link": "https://drive.google.com/file/d/1noUbZkt1OPhYaNTbckQsnyg7F8R38ifg/view?usp=drive_link  (Also includes Interactive HTML Dashboard on GitHub)",
            "kpis": [
                ("CLEAN REVENUE", f"${t2_ds['total_revenue']/1e6:.2f}M", f"{t2_ds['total_orders']:,} orders ({t2_ds['items_per_order']} items/ord)"),
                ("MEAN / MED AOV", f"${t2_ds['aov_mean']:,.2f}", f"Med ${t2_ds['aov_median']:,.0f} (-14.2% since '15)"),
                ("Q4 / SEP-DEC", f"{t2_ds['q4_share_pct']}%", f"Sep-Dec = {t2_ds['sep_dec_share_pct']}% of sales"),
                ("PARETO 80/20", f"{t2_ds['pareto_80_pct']}% SKUs", f"{t2_ds['pareto_80_skus']} of {t2_ds['unique_product_ids']:,} = 80% sales"),
            ],
            "summary": (
                "Cleaned 9,800 latin1 rows with DD/MM/YYYY dates (0 negative ship lead days; 3.96d avg), removed 1 exact duplicate ($281.37), and fixed "
                "11 Burlington VT postal nulls (05401) without NC/IA city collisions. Documented missing Profit/COGS/Session fields honestly. While orders surged "
                "+75.4% (2015–2018), AOV fell -14.2% ($506.41 to $434.71). West &amp; East generate 61.0% of sales (CA+NY+TX = 40.7%), Sep–Dec drives 51.8%, "
                "and 22.1% of SKUs drive 80% of revenue led by Canon imageCLASS 2200 ($61.6K)."
            ),
            "img_left": "04_executive_sales_dashboard.png",
            "img_right": "03_products_pareto_categories.png",
            "recs_title": "5 Tactical Improvements for Alfido Tech",
            "recs": [
                "<b>Reverse -14.2% AOV Slide:</b> Bundle high-frequency Office Supplies (Binders, Paper) with Technology (Phones, Accessories) and Chairs.",
                "<b>Protect Top 22.1% Pareto SKUs:</b> Prioritize safety stock for top 412 SKUs while pruning long-tail Fasteners ($3.0K) and sub-$10 items.",
                "<b>Stage August Capacity &amp; Q1 Promos:</b> Front-load inventory for the 51.8% Sep–Dec peak and launch Jan–Feb Corporate refresh offers.",
                "<b>Grow South (17.2%) &amp; Trim Central Lead Time:</b> Expand B2B outbound in South/Central metros and reduce Central's 4.07-day shipping lag.",
                "<b>Instrument COGS, Margin &amp; Conversion:</b> Add ERP unit costs, discount flags, and web conversion tracking to expose hidden low-margin SKUs.",
            ],
            "footer": "Includes Interactive Browser Dashboard (Alfido_Sales_Dashboard.html) + Executed Notebook + 5-Page Report.",
        },
        {
            "folder": "alfido-website-traffic",
            "pdf_name": "Task_3_Submission_1Page.pdf",
            "kicker": "ALFIDO TECH DATA ANALYTICS INTERNSHIP  |  TASK 3 SUBMISSION",
            "title": "Task 3: Website Traffic Analysis (1-Page Executive Summary)",
            "subtitle": f"Kaggle Dataset: traffic.csv ({t3_ds['total_events']:,} Events | {t3_ds['unique_links']:,} Landing Links | {t3_ds['date_min']} to {t3_ds['date_max']})",
            "notebook": "Alfido_Website_Traffic_Analysis.ipynb",
            "full_report": "Alfido_Website_Traffic_Report.pdf",
            "drive_link": "https://drive.google.com/file/d/1U5t5frUbBJ6y-nWr1oySOfR-1qlHdAgl/view?usp=drive_link  (Raw 30.6 MB traffic.csv)",
            "kpis": [
                ("LOGGED EVENTS", f"{t3_ds['total_events']:,}", f"{t3_ds['pageviews']:,} pageviews (7 days)"),
                ("OUTBOUND CTR", f"{t3_ds['overall_ctr_pct']}%", f"{t3_ds['clicks']:,} outbound clicks"),
                ("PREVIEW / DROP", f"{t3_ds['overall_preview_rate_pct']}%", f"Est. {t3_ds['est_unengaged_pct']}% min unengaged"),
                ("LINK CONCENTRATION", f"{t3_ds['hi200_pv_share_pct']}%", f"Driven by {t3_ds['hi200_count']} links (2.9%)"),
            ],
            "summary": (
                "Parsed 226,278 smart-link log events across 212 countries and 3,839 landing links. Preserved all 103,711 identical-signature rows (45.83%) as "
                "valid concurrent hits lacking user/session IDs or sub-day timestamps (explicitly noting Session Duration and UTM Referrer telemetry gaps). "
                "Tesher's 'Jalebi Baby' drives 18.05% of traffic, Saudi Arabia + India + US drive 54.2% of pageviews, and Preview Engagement correlates negatively "
                f"with Outbound CTR (r = {t3_ds['preview_ctr_corr_r']}, p = {t3_ds['preview_ctr_corr_p']}) across high-traffic links."
            ),
            "img_left": "01_funnel_daily_traffic.png",
            "img_right": "02_landing_pages_preview_vs_ctr.png",
            "recs_title": "5 Conversion Optimizations for Alfido Tech",
            "recs": [
                "<b>Fix Preview Cannibalization (r = -0.478):</b> Embed sticky streaming CTAs beside the audio preview player after 10–15 seconds of playback.",
                "<b>Localize MENA &amp; Turkey Smart Links:</b> Add Arabic/Turkish copy and regional DSP defaults to lift Saudi (32.9%) &amp; Turkey (26.6%) CTR toward US (45.8%).",
                "<b>Cross-Sell on Viral Links:</b> Add 'Related Tracks' modules on top links (18.05% traffic in #1 link) and A/B test low-CTR high-PV pages.",
                "<b>Align Drops to Thu Peak (41.2% CTR):</b> Launch major campaigns Wed–Thu and streamline mobile 1-tap CTAs for browsing-heavy weekends.",
                "<b>Upgrade Web Telemetry:</b> Log session_id, user_id, HH:MM:SS timestamps, and UTM referrers while fixing 7.37% Unknown city Geo-IP gaps.",
            ],
            "footer": "Executed Notebook (6 cells, 0 errors) &amp; 4-Page Detailed PDF available in GitHub / Drive links above.",
        },
        {
            "folder": "alfido-open-case",
            "pdf_name": "Task_4_Submission_1Page.pdf",
            "kicker": "ALFIDO TECH DATA ANALYTICS INTERNSHIP  |  TASK 4 (OPEN CASE) SUBMISSION",
            "title": "Task 4: Alfido Tech Internship Conversion Funnel (1-Page Summary)",
            "subtitle": f"Simulated Case Study: alfido_internship_funnel.csv ({t4_ds['clean_interns']:,} Clean Interns | {t4_ds['date_min']} to {t4_ds['date_max']})",
            "notebook": "Alfido_Open_Case_Internship_Funnel.ipynb",
            "full_report": "Alfido_Open_Case_Presentation.pdf",
            "drive_link": "https://github.com/aqueebjaved61/alfido-tech-data-analytics/tree/main/alfido-open-case  (Simulated CSV, README &amp; .pptx hosted directly on GitHub)",
            "kpis": [
                ("CLEAN INTERNS", f"{t4_ds['clean_interns']:,}", "Simulated 18-month cohorts"),
                ("OFFER ACCEPT", f"{t4_ds['overall_offer_accept_pct']}%", "Drops 30.9 pp if >48h wait"),
                ("TASK 3 DONE", f"{t4_ds['overall_task3_pct']}%", "3,842 certificate-eligible"),
                ("FEE REVENUE", f"INR {t4_ds['total_revenue_inr']/1e5:.2f}L", f"{t4_ds['paid_certifications']:,} paid ({t4_ds['overall_cert_pct']}% cert.)"),
            ],
            "summary": (
                "Analyzed an explicitly simulated 12,000-applicant Alfido Tech internship funnel (after deduplicating 140 rows, parsing mixed dates, and fixing "
                "48 latency glitches) from application through 3-task certification. Two operational levers dominate outcomes: Offer Dispatch SLA (<=24h converts "
                "86.4% vs 55.5% >48h) and Day-2 Mentor Onboarding (lifts Task 3 completion from 17.4% to 63.7%, reaching 65.3% with active Discord). "
                f"Logistic Regression confirms Mentor Attendance (OR 1.94) and Discord Days (OR 1.67) at {t4_ds['logistic_auc']:.3f} ROC-AUC."
            ),
            "img_left": "01_internship_conversion_funnel.png",
            "img_right": "02_onboarding_latency_drivers.png",
            "recs_title": "5 Strategic Recommendations for Alfido Tech",
            "recs": [
                "<b>Automate &lt;=24h Offer Dispatch:</b> Eliminate AICTE queue lag (39.85h median) to recover the 30.9 pp offer acceptance drop.",
                "<b>Mandate Day-2 Mentor Onboarding &amp; Discord Pods:</b> Unlock Task 1 after onboarding attendance to capture the 17.4% -> 63.7% Task 3 lift.",
                "<b>Shift Spend to Referrals &amp; LinkedIn:</b> Prioritize Campus Referrals (40.4% Task 3, INR 91.7/app) and LinkedIn (INR 2.34L) over IG Reels (26.2%).",
                "<b>Scaffold AI/ML &amp; Web Tracks:</b> Add Week-1 starter templates and office hours to lift AI/ML (29.8%) and Full-Stack (31.4%) toward Data (33.7%).",
                "<b>Monetize AICTE Finishers via Portfolio Add-Ons:</b> Offer optional verified portfolio/coaching upgrades on free AICTE tracks + strict CRM validation.",
            ],
            "footer": "Includes README.md, Executed Notebook, Editable 16:9 PowerPoint (.pptx) &amp; Widescreen PDF Deck.",
        },
    ]

    for cfg in configs:
        build_one_pager(cfg)


if __name__ == "__main__":
    main()
