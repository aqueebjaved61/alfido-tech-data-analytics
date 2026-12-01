"""Generate the executive PDF report for Alfido Tech Task 2 Sales Performance Analysis."""

import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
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
SUMMARY_PATH = OUT_DIR / "task2_summary.json"
PDF_PATH = BASE_DIR / "Alfido_Sales_Performance_Report.pdf"

NAVY = colors.HexColor("#1B365D")
SKY = colors.HexColor("#2563EB")
TEAL = colors.HexColor("#0D9488")
AMBER = colors.HexColor("#D97706")
CORAL = colors.HexColor("#DC2626")
SLATE = colors.HexColor("#475569")
LIGHT_BG = colors.HexColor("#F8FAFC")
BORDER = colors.HexColor("#CBD5E1")
SOFT_BLUE = colors.HexColor("#EFF6FF")


def fmt_k(val: float) -> str:
    return f"${val / 1e3:,.1f}K"


def fmt_usd(val: float) -> str:
    return f"${val:,.2f}"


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
        canvas.drawString(0.55 * inch, height - 0.40 * inch, "ALFIDO TECH  |  SALES PERFORMANCE ANALYSIS REPORT (TASK 2)")
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(SLATE)
        canvas.drawRightString(width - 0.55 * inch, height - 0.40 * inch, "Superstore Dataset (2015-2018)")

    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.6)
    canvas.line(0.55 * inch, 0.48 * inch, width - 0.55 * inch, 0.48 * inch)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(SLATE)
    canvas.drawString(0.55 * inch, 0.32 * inch, "Deliverable: Task 2 Sales KPIs, Regional & Seasonal Trends, Product Rankings & Recommendations")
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
            fontSize=9.6, textColor=colors.HexColor("#E2E8F0"), leading=13
        ),
        "h1": ParagraphStyle(
            "h1", parent=styles["Heading1"], fontName="Helvetica-Bold",
            fontSize=13.5, textColor=NAVY, spaceBefore=3, spaceAfter=5, leading=16.5
        ),
        "h2": ParagraphStyle(
            "h2", parent=styles["Heading2"], fontName="Helvetica-Bold",
            fontSize=10.5, textColor=NAVY, spaceBefore=7, spaceAfter=3.5, leading=13.5
        ),
        "body": ParagraphStyle(
            "body", parent=styles["Normal"], fontName="Helvetica",
            fontSize=9.0, textColor=colors.HexColor("#1E293B"), leading=12.6, spaceAfter=4.5
        ),
        "kpi_val": ParagraphStyle(
            "kpi_val", parent=styles["Normal"], fontName="Helvetica-Bold",
            fontSize=15.5, textColor=NAVY, alignment=TA_CENTER, leading=18.5
        ),
        "kpi_lbl": ParagraphStyle(
            "kpi_lbl", parent=styles["Normal"], fontName="Helvetica-Bold",
            fontSize=7.5, textColor=SLATE, alignment=TA_CENTER, leading=9.5
        ),
        "kpi_sub": ParagraphStyle(
            "kpi_sub", parent=styles["Normal"], fontName="Helvetica",
            fontSize=7.4, textColor=TEAL, alignment=TA_CENTER, leading=9.8
        ),
        "tbl_hdr": ParagraphStyle(
            "tbl_hdr", parent=styles["Normal"], fontName="Helvetica-Bold",
            fontSize=7.6, textColor=colors.white, leading=9.6
        ),
        "tbl_cell": ParagraphStyle(
            "tbl_cell", parent=styles["Normal"], fontName="Helvetica",
            fontSize=7.4, textColor=colors.HexColor("#1E293B"), leading=9.6
        ),
        "tbl_cell_b": ParagraphStyle(
            "tbl_cell_b", parent=styles["Normal"], fontName="Helvetica-Bold",
            fontSize=7.4, textColor=NAVY, leading=9.6
        ),
    }


def make_styled_table(data, col_widths, header_bg=NAVY, pad_v=3.5, pad_h=4.5):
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
        topMargin=0.60 * inch,
        bottomMargin=0.58 * inch,
        title="Alfido Tech Sales Performance Analysis Report",
        author="Alfido Tech Data Analytics",
    )
    page_w = letter[0] - 1.10 * inch
    story = []

    # ================= PAGE 1: COVER, EXECUTIVE KPIS & AUDIT =================
    banner_tbl = Table(
        [[
            Paragraph("ALFIDO TECH  |  DATA ANALYTICS TASK 2", st["banner_kicker"]),
        ], [
            Paragraph("Sales Performance Analysis:<br/>Regions, Categories, Seasonality &amp; Product Mix", st["banner_title"]),
        ], [
            Paragraph(
                f"Dataset: Superstore Sales ({ds['file']})  |  Coverage: {ds['date_min']} to {ds['date_max']}  |  "
                f"{ds['clean_rows']:,} Clean Line Items across {ds['total_orders']:,} Orders",
                st["banner_sub"],
            ),
        ]],
        colWidths=[page_w],
    )
    banner_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("LEFTPADDING", (0, 0), (-1, -1), 16),
        ("RIGHTPADDING", (0, 0), (-1, -1), 16),
        ("TOPPADDING", (0, 0), (0, 0), 13),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 13),
        ("TOPPADDING", (0, 1), (0, -1), 2),
        ("BOTTOMPADDING", (0, 0), (0, 1), 2),
    ]))
    story.append(banner_tbl)
    story.append(Spacer(1, 11))

    kpi_cards = [[
        [Paragraph("TOTAL REVENUE (CLEAN)", st["kpi_lbl"]), Paragraph(f"${ds['total_revenue']/1e6:,.2f}M", st["kpi_val"]), Paragraph(f"{ds['clean_rows']:,} line items | {ds['items_per_order']} items/ord", st["kpi_sub"])],
        [Paragraph("ORDERS &amp; AOV", st["kpi_lbl"]), Paragraph(f"{ds['total_orders']:,}", st["kpi_val"]), Paragraph(f"Mean ${ds['aov_mean']:,.2f} | Med ${ds['aov_median']:,.0f}", st["kpi_sub"])],
        [Paragraph("Q4 / SEP-DEC SHARE", st["kpi_lbl"]), Paragraph(f"{ds['q4_share_pct']}%", st["kpi_val"]), Paragraph(f"Sep-Dec drives {ds['sep_dec_share_pct']}% of sales", st["kpi_sub"])],
        [Paragraph("PARETO &amp; REPEAT BASE", st["kpi_lbl"]), Paragraph(f"{ds['pareto_80_pct']}% SKUs", st["kpi_val"]), Paragraph(f"= 80% sales | {ds['repeat_cust_pct']}% repeat", st["kpi_sub"])],
    ]]
    kpi_tbl = Table(kpi_cards, colWidths=[page_w / 4.0] * 4)
    kpi_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
        ("BOX", (0, 0), (0, 0), 0.8, BORDER),
        ("BOX", (1, 0), (1, 0), 0.8, BORDER),
        ("BOX", (2, 0), (2, 0), 0.8, BORDER),
        ("BOX", (3, 0), (3, 0), 0.8, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(kpi_tbl)
    story.append(Spacer(1, 10))

    story.append(Paragraph("Executive Summary &amp; KPI Availability Audit", st["h1"]))
    story.append(Paragraph(
        f"Across four full years ({ds['date_min']} to {ds['date_max']}), clean revenue reached <b>${ds['total_revenue']:,.2f}</b> across "
        f"<b>{ds['total_orders']:,} orders</b> and <b>{ds['unique_customers']:,} customers</b>. Order volume expanded <b>+75.4%</b> from 2015 to 2018 "
        "(947 to 1,661 orders), driving a +50.6% sales increase; however, Average Order Value compressed <b>-14.2%</b> ($506.41 to $434.71). "
        "Revenue is heavily concentrated in West &amp; East (61.0%), Sep–Dec peak months (51.8%), and the top 22.1% of SKUs (80% of sales).",
        st["body"],
    ))

    audit_rows = [
        [Paragraph(h, st["tbl_hdr"]) for h in ["Audit / KPI Dimension", "Observed Status in Dataset", "Analytical Handling"]],
        [Paragraph("Encoding &amp; Dates", st["tbl_cell_b"]), Paragraph("latin1 encoding; DD/MM/YYYY date strings (e.g., 16/06/2017)", st["tbl_cell"]), Paragraph("Loaded latin1; parsed %d/%m/%Y -> 0 negative lead days (0-7d)", st["tbl_cell"])],
        [Paragraph("Exact Duplicate Line", st["tbl_cell_b"]), Paragraph("Row_ID 3407 duplicates 3406 identically ($281.37); 7 split lines kept", st["tbl_cell"]), Paragraph("Removed 1 true duplicate (9,800 -> 9,799 clean rows)", st["tbl_cell"])],
        [Paragraph("Missing Postal Codes", st["tbl_cell_b"]), Paragraph("11 missing rows—all in Burlington, VT (East); NC/IA also have Burlington", st["tbl_cell"]), Paragraph("Avoided NC/IA collision; assigned Burlington VT ZIP 05401 + flag", st["tbl_cell"])],
        [Paragraph("Profit &amp; Margin KPI", st["tbl_cell_b"]), Paragraph("Unavailable: CSV lacks Profit, COGS, Discount, and Quantity columns", st["tbl_cell"]), Paragraph("Flagged explicitly; used Revenue, AOV, Repeat Rate &amp; Lead Time", st["tbl_cell"])],
        [Paragraph("Conversion Metrics", st["tbl_cell_b"]), Paragraph("Unavailable: no web sessions, impressions, or cart logs present", st["tbl_cell"]), Paragraph("Tracked customer repeat rate (98.36%) &amp; recommended funnel logging", st["tbl_cell"])],
    ]
    story.append(make_styled_table(audit_rows, [1.50*inch, 2.95*inch, 2.95*inch], pad_v=3.5))
    story.append(Spacer(1, 9))

    story.append(Paragraph("Annual Trajectory: Volume Surge vs. AOV Compression (2015–2018)", st["h2"]))
    yoy_rows = [[Paragraph(h, st["tbl_hdr"]) for h in ["Year", "Clean Revenue", "Rev YoY %", "Orders", "Orders YoY %", "Line Items", "Unique Customers", "Avg Order Value"]]]
    for r in data["yoy"]:
        ry = "—" if r["rev_yoy_pct"] is None else f"{r['rev_yoy_pct']:+.2f}%"
        oy = "—" if r["ord_yoy_pct"] is None else f"{r['ord_yoy_pct']:+.2f}%"
        yoy_rows.append([
            Paragraph(str(r["year"]), st["tbl_cell_b"]),
            Paragraph(fmt_usd(r["revenue"]), st["tbl_cell"]),
            Paragraph(ry, st["tbl_cell"]),
            Paragraph(f"{r['orders']:,}", st["tbl_cell"]),
            Paragraph(oy, st["tbl_cell"]),
            Paragraph(f"{r['line_items']:,}", st["tbl_cell"]),
            Paragraph(f"{r['customers']:,}", st["tbl_cell"]),
            Paragraph(fmt_usd(r["aov"]), st["tbl_cell_b"]),
        ])
    story.append(make_styled_table(yoy_rows, [0.55*inch, 1.15*inch, 0.85*inch, 0.72*inch, 0.88*inch, 0.80*inch, 1.15*inch, 1.30*inch], pad_v=3.5))

    # ================= PAGE 2: EXECUTIVE DASHBOARD & SEASONALITY =================
    story.append(PageBreak())
    story.append(Paragraph("Executive Sales Dashboard &amp; Seasonal Concentration", st["h1"]))
    story.append(scaled_image(OUT_DIR / "04_executive_sales_dashboard.png", page_w, 4.35 * inch))
    story.append(Spacer(1, 8))

    story.append(Paragraph("Time-Series Trends &amp; Q4 Hyper-Seasonality", st["h2"]))
    story.append(Paragraph(
        f"Sales display steep fiscal-year-end seasonality: <b>Sep–Dec generates {ds['sep_dec_share_pct']}% of total revenue</b> "
        f"(and <b>Q4 alone drives {ds['q4_share_pct']}%</b>), peaking in November ($350.2K) and December ($321.5K) plus a recurring September "
        "corporate/school surge ($300.1K). Conversely, January ($94.3K) and February ($59.4K) form a pronounced winter trough—February averages "
        "nearly <b>5.9x lower revenue</b> than November.",
        st["body"],
    ))
    story.append(Spacer(1, 4))
    story.append(scaled_image(OUT_DIR / "01_trends_seasonality.png", page_w, 2.85 * inch))

    # ================= PAGE 3: REGIONAL, SEGMENT & FULFILLMENT PERFORMANCE =================
    story.append(PageBreak())
    story.append(Paragraph("Regional, State, Segment &amp; Fulfillment Performance", st["h1"]))
    story.append(Paragraph(
        f"Geographic performance is sharply skewed: <b>West ($710.2K, 31.4%)</b> and <b>East ($669.2K, 29.6%)</b> deliver 61.0% of revenue, "
        f"while <b>California ($446.3K), New York ($306.4K), and Texas ($168.6K)</b> generate <b>{ds['top3_states_share_pct']}%</b> of US revenue across all 49 states. "
        "In contrast, the bottom 10 states combined produce under $28K (North Dakota $920, West Virginia $1,210, Maine $1,271). "
        "Across segments, Consumer generates 50.8% ($1.15M), Corporate 30.4% ($688.5K), and Home Office 18.8% ($424.7K).",
        st["body"],
    ))
    story.append(Spacer(1, 4))
    story.append(scaled_image(OUT_DIR / "02_regional_segment_performance.png", page_w, 2.75 * inch))
    story.append(Spacer(1, 8))

    story.append(Paragraph("Regional &amp; Fulfillment SLA Breakdown", st["h2"]))
    reg_rows = [[Paragraph(h, st["tbl_hdr"]) for h in ["Region", "Revenue", "Rev Share", "Orders", "Customers", "Mean AOV", "Avg Ship Lead"]]]
    for r in data["regions"]:
        reg_rows.append([
            Paragraph(r["region"], st["tbl_cell_b"]),
            Paragraph(fmt_usd(r["revenue"]), st["tbl_cell"]),
            Paragraph(f"{r['rev_share_pct']:.2f}%", st["tbl_cell"]),
            Paragraph(f"{r['orders']:,}", st["tbl_cell"]),
            Paragraph(f"{r['customers']:,}", st["tbl_cell"]),
            Paragraph(fmt_usd(r["aov"]), st["tbl_cell"]),
            Paragraph(f"{r['avg_lead_days']:.2f} days", st["tbl_cell"]),
        ])
    story.append(make_styled_table(reg_rows, [1.05*inch, 1.25*inch, 0.90*inch, 0.85*inch, 0.95*inch, 1.10*inch, 1.30*inch], pad_v=3.5))
    story.append(Spacer(1, 8))

    ship_rows = [[Paragraph(h, st["tbl_hdr"]) for h in ["Ship Mode", "Revenue", "Orders", "Order Share", "Avg Lead Time"]]]
    for r in data["ship_modes"]:
        ship_rows.append([
            Paragraph(r["ship_mode"], st["tbl_cell_b"]),
            Paragraph(fmt_usd(r["revenue"]), st["tbl_cell"]),
            Paragraph(f"{r['orders']:,}", st["tbl_cell"]),
            Paragraph(f"{r['order_share_pct']:.2f}%", st["tbl_cell"]),
            Paragraph(f"{r['avg_lead_days']:.2f} days", st["tbl_cell"]),
        ])
    story.append(make_styled_table(ship_rows, [1.55*inch, 1.65*inch, 1.25*inch, 1.40*inch, 1.55*inch], pad_v=3.5))

    # ================= PAGE 4: PRODUCTS, SUB-CATEGORIES & PARETO =================
    story.append(PageBreak())
    story.append(Paragraph("Category Mix, Best/Worst Products &amp; Pareto Concentration", st["h1"]))
    story.append(Paragraph(
        f"<b>Technology ($827.5K, 36.6%)</b> leads total sales despite having the fewest transactions (1,813 items, $456.40 avg line item), "
        "ahead of <b>Furniture ($728.4K, 32.2%)</b> and <b>Office Supplies ($705.4K, 31.2%, 5,909 items at $119.38 avg)</b>. "
        f"Revenue exhibits textbook Pareto concentration: just <b>{ds['pareto_50_skus']} SKUs ({ds['pareto_50_pct']}%)</b> generate 50% of sales, "
        f"and <b>{ds['pareto_80_skus']} SKUs ({ds['pareto_80_pct']}%)</b> drive 80% of all sales across {ds['unique_product_ids']:,} products.",
        st["body"],
    ))
    story.append(Spacer(1, 3))
    story.append(scaled_image(OUT_DIR / "03_products_pareto_categories.png", page_w, 2.70 * inch))
    story.append(Spacer(1, 7))

    story.append(Paragraph("Top 10 Best-Performing SKUs (High-Ticket Concentration)", st["h2"]))
    top_p_rows = [[Paragraph(h, st["tbl_hdr"]) for h in ["Product ID", "Product Name", "Sub-Category", "Orders", "Revenue", "Share %"]]]
    for p in data["top10_products"]:
        top_p_rows.append([
            Paragraph(p["Product_ID"], st["tbl_cell"]),
            Paragraph(p["Product_Name"], st["tbl_cell_b"]),
            Paragraph(p["Sub_Category"], st["tbl_cell"]),
            Paragraph(str(p["Orders"]), st["tbl_cell"]),
            Paragraph(fmt_usd(p["Revenue"]), st["tbl_cell_b"]),
            Paragraph(f"{p['Rev_Share_%']:.2f}%", st["tbl_cell"]),
        ])
    story.append(make_styled_table(top_p_rows, [1.10*inch, 3.38*inch, 0.90*inch, 0.55*inch, 0.88*inch, 0.59*inch], pad_v=2.4, pad_h=3.5))
    story.append(Spacer(1, 7))

    story.append(Paragraph("Bottom 10 Lowest-Revenue SKUs (Catalog Long-Tail)", st["h2"]))
    bot_p_rows = [[Paragraph(h, st["tbl_hdr"]) for h in ["Product ID", "Product Name", "Sub-Category", "Orders", "Revenue"]]]
    for p in data["bottom10_products"]:
        bot_p_rows.append([
            Paragraph(p["Product_ID"], st["tbl_cell"]),
            Paragraph(p["Product_Name"], st["tbl_cell"]),
            Paragraph(p["Sub_Category"], st["tbl_cell"]),
            Paragraph(str(p["Orders"]), st["tbl_cell"]),
            Paragraph(fmt_usd(p["Revenue"]), st["tbl_cell_b"]),
        ])
    story.append(make_styled_table(bot_p_rows, [1.15*inch, 3.85*inch, 1.00*inch, 0.55*inch, 0.85*inch], header_bg=SLATE, pad_v=2.4, pad_h=3.5))

    # ================= PAGE 5: 5 TACTICAL IMPROVEMENTS =================
    story.append(PageBreak())
    story.append(Paragraph("5 Tactical Improvements for Alfido Tech's Sales &amp; Offerings", st["h1"]))
    story.append(Paragraph(
        "Each recommendation below translates directly observed revenue, seasonal, regional, and SKU findings into concrete operational actions.",
        st["body"],
    ))
    story.append(Spacer(1, 4))

    recs = [
        (
            "1. Reverse the -14.2% AOV Compression via Office-to-Tech Cross-Sell Bundles",
            "Order volume expanded +75.4% (2015–2018), yet AOV fell from $506.41 to $434.71 as high-frequency Office Supplies (5,909 items, $119.38 avg) outpaced larger Technology/Furniture baskets. Bundle fast-moving Binders ($200K) and Paper ($76.8K) with Technology accessories, Phones ($327.8K), and Chairs ($322.5K) at checkout.",
            "Immediate (0–30 days)  |  Target KPI: Lift AOV from $435 back toward $480+",
        ),
        (
            "2. Protect Top 22.1% Pareto Winners &amp; Prune Long-Tail Micro-SKUs",
            f"Only {ds['pareto_80_skus']} of {ds['unique_product_ids']:,} SKUs ({ds['pareto_80_pct']}%) deliver 80% of revenue, led by Canon imageCLASS 2200 ($61.6K across 5 orders). Enforce safety-stock priority on A-tier SKUs while setting minimum order quantities or delisting bottom-tail Fasteners ($3.0K) and single-order items under $10.",
            "Short-Term (30–60 days)  |  Target KPI: Zero stockouts on A-tier SKUs &amp; leaner SKU catalog",
        ),
        (
            "3. Front-Load Q4 Peak Capacity (51.8% Sep–Dec) &amp; Launch Q1 B2B Refresh Campaigns",
            "Over half of annual sales occur between September and December (Q4 alone = 38.5%), whereas Jan–Feb slows nearly 6x ($59.4K Feb vs. $350.2K Nov). Lock in carrier SLAs and inventory staging by August, and introduce Q1 Corporate &amp; Home Office equipment refresh discounts in Jan–Feb.",
            "Seasonal Planning (60 days)  |  Target KPI: +15–20% Q1 revenue lift &amp; reduced Q4 fulfillment delays",
        ),
        (
            "4. Expand High-Potential South (17.2%) &amp; Central Metros While Reducing Central Lead Times",
            "West (31.4%) and East (29.6%) carry 61.0% of revenue, heavily anchored in CA, NY, and TX (40.7%). Focus B2B outbound sales on growing Southern &amp; Central metro hubs (e.g., FL, VA, IL, MI) and optimize Central warehouse routing to bring its 4.07-day average shipping lead time closer to East's 3.91 days.",
            "Medium-Term (60–90 days)  |  Target KPI: Grow South share from 17.2% toward 20%+",
        ),
        (
            "5. Close Margin, Discount &amp; Funnel Conversion Telemetry Blind Spots",
            "Because superstore_final_dataset.csv lacks Profit, COGS, Discount, Quantity, and Web Conversion metrics, high-revenue categories like Tables ($202.8K) or Binders could mask thin or negative margins. Integrate ERP unit cost, promo discount flags, web conversion tracking, plus automated duplicate/ZIP validation (Burlington VT 05401).",
            "Strategic (90+ days)  |  Target KPI: 100% gross-margin &amp; conversion-funnel visibility per SKU",
        ),
    ]
    for title, detail, tag in recs:
        card = Table(
            [[Paragraph(f"<b>{title}</b><br/>{detail}<br/><font color='#0D9488'><i>{tag}</i></font>", st["body"])]],
            colWidths=[page_w],
        )
        card.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
            ("LINEBEFORE", (0, 0), (0, 0), 3.0, NAVY),
            ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
            ("LEFTPADDING", (0, 0), (-1, -1), 10),
            ("RIGHTPADDING", (0, 0), (-1, -1), 10),
            ("TOPPADDING", (0, 0), (-1, -1), 6.5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6.5),
        ]))
        story.append(KeepTogether([card, Spacer(1, 7)]))

    story.append(Spacer(1, 4))
    note_box = Table([[
        Paragraph(
            "<b>Companion Interactive Deliverable:</b> Open <i>Alfido_Sales_Dashboard.html</i> in any browser for interactive Year, Region, "
            "Category, and Segment filtering across all 4,922 orders and 9,799 clean line items.",
            st["body"],
        )
    ]], colWidths=[page_w])
    note_box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), SOFT_BLUE),
        ("BOX", (0, 0), (-1, -1), 0.8, SKY),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(note_box)

    doc.build(story, onFirstPage=draw_header_footer, onLaterPages=draw_header_footer)
    print(f"Generated Task 2 PDF report: {PDF_PATH} ({PDF_PATH.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build_pdf()
