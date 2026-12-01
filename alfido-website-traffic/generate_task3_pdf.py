"""Generate the concise executive PDF report for Alfido Tech Task 3 Website Traffic Analysis."""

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
SUMMARY_PATH = OUT_DIR / "task3_summary.json"
PDF_PATH = BASE_DIR / "Alfido_Website_Traffic_Report.pdf"

NAVY = colors.HexColor("#1B365D")
SKY = colors.HexColor("#2563EB")
TEAL = colors.HexColor("#0D9488")
AMBER = colors.HexColor("#D97706")
CORAL = colors.HexColor("#DC2626")
SLATE = colors.HexColor("#475569")
LIGHT_BG = colors.HexColor("#F8FAFC")
BORDER = colors.HexColor("#CBD5E1")
SOFT_BLUE = colors.HexColor("#EFF6FF")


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
        canvas.drawString(0.55 * inch, height - 0.40 * inch, "ALFIDO TECH  |  WEBSITE TRAFFIC ANALYSIS REPORT (TASK 3)")
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(SLATE)
        canvas.drawRightString(width - 0.55 * inch, height - 0.40 * inch, "Smart-Link Traffic Logs (Aug 19-25, 2021)")

    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.6)
    canvas.line(0.55 * inch, 0.48 * inch, width - 0.55 * inch, 0.48 * inch)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(SLATE)
    canvas.drawString(0.55 * inch, 0.32 * inch, "Deliverable: Task 3 Traffic Audit, User Funnel, Landing Links & 5 Conversion Optimizations")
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
            fontSize=7.4, textColor=SLATE, alignment=TA_CENTER, leading=9.5
        ),
        "kpi_sub": ParagraphStyle(
            "kpi_sub", parent=styles["Normal"], fontName="Helvetica",
            fontSize=7.4, textColor=TEAL, alignment=TA_CENTER, leading=9.8
        ),
        "tbl_hdr": ParagraphStyle(
            "tbl_hdr", parent=styles["Normal"], fontName="Helvetica-Bold",
            fontSize=7.5, textColor=colors.white, leading=9.5
        ),
        "tbl_cell": ParagraphStyle(
            "tbl_cell", parent=styles["Normal"], fontName="Helvetica",
            fontSize=7.3, textColor=colors.HexColor("#1E293B"), leading=9.5
        ),
        "tbl_cell_b": ParagraphStyle(
            "tbl_cell_b", parent=styles["Normal"], fontName="Helvetica-Bold",
            fontSize=7.3, textColor=NAVY, leading=9.5
        ),
    }


def make_styled_table(data, col_widths, header_bg=NAVY, pad_v=3.2, pad_h=4.0):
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
        title="Alfido Tech Website Traffic Analysis Report",
        author="Alfido Tech Data Analytics",
    )
    page_w = letter[0] - 1.10 * inch
    story = []

    # ================= PAGE 1: OVERVIEW, TELEMETRY AUDIT & DAILY FUNNEL =================
    banner_tbl = Table(
        [[
            Paragraph("ALFIDO TECH  |  DATA ANALYTICS TASK 3", st["banner_kicker"]),
        ], [
            Paragraph("Website Traffic Analysis:<br/>User Journey Funnel, Landing Links &amp; Geo-Conversion", st["banner_title"]),
        ], [
            Paragraph(
                f"Dataset: Kaggle Website Traffic ({ds['file']})  |  Coverage: {ds['date_min']} to {ds['date_max']} ({ds['days']} Days)  |  "
                f"{ds['total_events']:,} Events across {ds['unique_links']:,} Smart Links",
                st["banner_sub"],
            ),
        ]],
        colWidths=[page_w],
    )
    banner_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("LEFTPADDING", (0, 0), (-1, -1), 16),
        ("RIGHTPADDING", (0, 0), (-1, -1), 16),
        ("TOPPADDING", (0, 0), (0, 0), 12),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 12),
        ("TOPPADDING", (0, 1), (0, -1), 2),
        ("BOTTOMPADDING", (0, 0), (0, 1), 2),
    ]))
    story.append(banner_tbl)
    story.append(Spacer(1, 10))

    kpi_cards = [[
        [Paragraph("TOTAL LOG EVENTS", st["kpi_lbl"]), Paragraph(f"{ds['total_events']:,}", st["kpi_val"]), Paragraph(f"{ds['pageviews']:,} pageviews", st["kpi_sub"])],
        [Paragraph("OUTBOUND CTR", st["kpi_lbl"]), Paragraph(f"{ds['overall_ctr_pct']}%", st["kpi_val"]), Paragraph(f"{ds['clicks']:,} outbound clicks", st["kpi_sub"])],
        [Paragraph("PREVIEW &amp; DROP-OFF", st["kpi_lbl"]), Paragraph(f"{ds['overall_preview_rate_pct']}%", st["kpi_val"]), Paragraph(f"Est. {ds['est_unengaged_pct']}% min unengaged", st["kpi_sub"])],
        [Paragraph("GLOBAL REACH", st["kpi_lbl"]), Paragraph(f"{ds['unique_countries']:,} Countries", st["kpi_val"]), Paragraph(f"{ds['unique_links']:,} smart landing links", st["kpi_sub"])],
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
    story.append(Spacer(1, 9))

    story.append(Paragraph("Log Schema Audit &amp; Metric Availability", st["h1"]))
    story.append(Paragraph(
        f"Parsing <i>traffic.csv</i> across {ds['days']} consecutive days reveals <b>{ds['total_events']:,} music smart-link events</b> "
        f"({ds['pageviews']:,} pageviews, {ds['clicks']:,} clicks, {ds['previews']:,} previews). Because the event log contains no sub-day "
        f"timestamps, user IDs, or session IDs, the <b>{ds['exact_row_collisions']:,} identical-signature rows (45.83%) represent legitimate concurrent "
        "hits</b> and were preserved rather than dropped. Missing attributes (11 country/city, 37 artist, 5 album/track, 7,121 ISRC) were imputed as "
        "Unknown/Missing with audit flags.",
        st["body"],
    ))

    gap_rows = [
        [Paragraph(h, st["tbl_hdr"]) for h in ["Required Analysis Dimension", "Availability in traffic.csv", "Analytical Approach Applied"]],
        [Paragraph("Event Funnel &amp; CTR", st["tbl_cell_b"]), Paragraph("Available (pageview, preview, click)", st["tbl_cell"]), Paragraph("Computed CTR (39.24%), Preview Rate (20.09%), and drop-off bounds (40.67% min)", st["tbl_cell"])],
        [Paragraph("Top Landing Pages", st["tbl_cell_b"]), Paragraph("Available (3,839 linkid + artist/track)", st["tbl_cell"]), Paragraph("Ranked all 3,839 landing links; isolated 113 links (>=200 PV) driving 84.3% of traffic", st["tbl_cell"])],
        [Paragraph("Sessions, Users &amp; Duration", st["tbl_cell_b"]), Paragraph("Absent: no session_id, user_id, or HH:MM:SS", st["tbl_cell"]), Paragraph("Preserved 103,711 valid hit collisions; flagged instrumentation gap for roadmap", st["tbl_cell"])],
        [Paragraph("Referral &amp; Exit Pages", st["tbl_cell_b"]), Paragraph("Absent: no UTM/HTTP referrer; single-page link", st["tbl_cell"]), Paragraph("Analyzed geographic entry mix (212 countries, 11,994 cities) &amp; outbound click exits", st["tbl_cell"])],
    ]
    story.append(make_styled_table(gap_rows, [1.65*inch, 2.25*inch, 3.50*inch], pad_v=3.2))
    story.append(Spacer(1, 8))

    story.append(scaled_image(OUT_DIR / "01_funnel_daily_traffic.png", page_w, 2.70 * inch))

    # ================= PAGE 2: LANDING PAGES & PREVIEW CANNIBALIZATION =================
    story.append(PageBreak())
    story.append(Paragraph("Top Landing Pages &amp; Preview-to-Click Cannibalization", st["h1"]))
    story.append(Paragraph(
        f"Traffic concentration is extreme: <b>Tesher — Jalebi Baby</b> captures <b>{ds['top_link_share_pct']}% of all site events</b> (40,841 hits), "
        f"and the top <b>{ds['hi200_count']} links ({ds['hi200_pct_links']}% of links) generate {ds['hi200_pv_share_pct']}% of all pageviews</b>. "
        f"Crucially, across all 169 high-traffic links (&gt;=100 PV), <b>Preview Engagement correlates negatively with Outbound CTR "
        f"(Pearson r = {ds['preview_ctr_corr_r']}, p = {ds['preview_ctr_corr_p']})</b>—indicating that on-page audio previews often satisfy listener "
        "curiosity without converting into outbound clicks.",
        st["body"],
    ))
    story.append(Spacer(1, 3))
    story.append(scaled_image(OUT_DIR / "02_landing_pages_preview_vs_ctr.png", page_w, 2.85 * inch))
    story.append(Spacer(1, 8))

    story.append(Paragraph("Top 10 Highest-Traffic Landing Links (linkid)", st["h2"]))
    lnk_rows = [[Paragraph(h, st["tbl_hdr"]) for h in ["Artist", "Track", "Pageviews", "Previews", "Clicks", "CTR %", "Preview %", "PV Share"]]]
    for r in data["top_links"][:10]:
        lnk_rows.append([
            Paragraph(r["artist"][:26], st["tbl_cell_b"]),
            Paragraph(r["track"][:32], st["tbl_cell"]),
            Paragraph(f"{r['pageview']:,}", st["tbl_cell"]),
            Paragraph(f"{r['preview']:,}", st["tbl_cell"]),
            Paragraph(f"{r['click']:,}", st["tbl_cell"]),
            Paragraph(f"{r['CTR_%']:.2f}%", st["tbl_cell_b"]),
            Paragraph(f"{r['Preview_%']:.2f}%", st["tbl_cell"]),
            Paragraph(f"{r['PV_Share_%']:.2f}%", st["tbl_cell"]),
        ])
    story.append(make_styled_table(lnk_rows, [1.45*inch, 1.85*inch, 0.72*inch, 0.65*inch, 0.65*inch, 0.66*inch, 0.72*inch, 0.70*inch], pad_v=2.8))

    # ================= PAGE 3: GEOGRAPHY & CONVERSION DISPARITIES =================
    story.append(PageBreak())
    story.append(Paragraph("Geographic Traffic Sources &amp; Regional Funnel Disparities", st["h1"]))
    story.append(Paragraph(
        "Three markets—<b>Saudi Arabia (20.33% PV)</b>, <b>India (19.21% PV)</b>, and the <b>United States (14.67% PV)</b>—account for "
        "<b>54.21%</b> of global pageviews, yet convert very differently. Saudi Arabia shows heavy preview usage (31.05%) paired with low click "
        "conversion (32.89%), whereas the US (45.75% CTR, 10.49% preview) and India (42.55% CTR, 15.02% preview) convert strongly. "
        f"Additionally, <b>{ds['unknown_city_events']:,} events ({ds['unknown_city_pct']}%)</b> record city as <i>Unknown</i> (e.g., France Unknown: 2,635 PV).",
        st["body"],
    ))
    story.append(Spacer(1, 3))
    story.append(scaled_image(OUT_DIR / "03_geography_engagement_matrix.png", page_w, 2.85 * inch))
    story.append(Spacer(1, 8))

    story.append(Paragraph("Top 10 Countries: Funnel Metrics &amp; Estimated Non-Engaged Drop-Off", st["h2"]))
    ctry_rows = [[Paragraph(h, st["tbl_hdr"]) for h in ["Country", "Pageviews", "PV Share", "Previews", "Clicks", "CTR %", "Preview Rate", "Min Unengaged %"]]]
    for r in data["top_countries"]:
        ctry_rows.append([
            Paragraph(r["country"], st["tbl_cell_b"]),
            Paragraph(f"{r['pageview']:,}", st["tbl_cell"]),
            Paragraph(f"{r['PV_Share_%']:.2f}%", st["tbl_cell"]),
            Paragraph(f"{r['preview']:,}", st["tbl_cell"]),
            Paragraph(f"{r['click']:,}", st["tbl_cell"]),
            Paragraph(f"{r['CTR_%']:.2f}%", st["tbl_cell_b"]),
            Paragraph(f"{r['Preview_Rate_%']:.2f}%", st["tbl_cell"]),
            Paragraph(f"{r['Unengaged_Est_%']:.2f}%", st["tbl_cell"]),
        ])
    story.append(make_styled_table(ctry_rows, [1.45*inch, 0.85*inch, 0.78*inch, 0.82*inch, 0.80*inch, 0.78*inch, 0.92*inch, 1.00*inch], pad_v=3.0))

    # ================= PAGE 4: 5 CONVERSION OPTIMIZATIONS =================
    story.append(PageBreak())
    story.append(Paragraph("5 Conversion Optimizations for Alfido Tech", st["h1"]))
    story.append(Paragraph(
        "These five action items directly target the preview-to-click drop-off, regional localization gaps, traffic concentration, "
        "weekday/weekend intent shifts, and web telemetry instrumentation blind spots observed in <i>traffic.csv</i>.",
        st["body"],
    ))
    story.append(Spacer(1, 4))

    recs = [
        (
            "1. Redesign Preview Player with Sticky Streaming CTAs (r = -0.4782 Preview vs. CTR)",
            "Because preview engagement negatively predicts outbound click-through across high-traffic links (28,531 previews vs. 39.24% CTR), embed a sticky 'Listen Full Track' CTA directly beside the preview scrubber and prompt outbound handoff after 10–15 seconds of playback.",
            "Immediate (0–30 days)  |  Target Impact: +4–6 pp CTR lift on preview-heavy links",
        ),
        (
            "2. Localize MENA &amp; Turkey Smart-Link Experiences (25%+ of Traffic Under-Converting)",
            "Saudi Arabia (20.3% PV, 32.9% CTR), Iraq (37.5%), UAE (32.8%), and Turkey (26.6% CTR, 57.3% unengaged) show high preview rates but low click conversion compared to US (45.8%) and India (42.6%). Localize UI copy into Arabic/Turkish and rank regional streaming DSPs first.",
            "Short-Term (30–60 days)  |  Target Impact: Close 10+ pp CTR gap in MENA markets",
        ),
        (
            "3. Add Related-Track Discovery &amp; A/B Test Low-CTR High-Traffic Links",
            f"Tesher's 'Jalebi Baby' generates {ds['top_link_share_pct']}% of all events, and {ds['hi200_count']} links drive {ds['hi200_pv_share_pct']}% of pageviews. Add 'More from Artist / Related Tracks' widgets beneath primary CTAs and A/B test underperforming high-PV links (e.g., To the Moon 21.9%, Agar Tum Sath Ho Remix 26.1%).",
            "Short-Term (30–60 days)  |  Target Impact: Capture multi-click journeys from viral entry pages",
        ),
        (
            "4. Time Promotional Drops for Thu High-Intent Peak &amp; Simplify Weekend CTAs",
            "Thursday logs the highest traffic (22,366 PV) and highest click conversion (41.17% CTR), whereas Saturday sees previewing peak (21.84%) while CTR dips to 37.81%. Launch primary social/email pushes mid-week (Wed–Thu) and streamline mobile 1-tap CTAs for weekend traffic.",
            "Campaign Ops (Immediate)  |  Target Impact: Higher campaign ROI during peak conversion days",
        ),
        (
            "5. Instrument Session IDs, Sub-Second Timestamps, UTM Referrers &amp; Geo-IP Cleanup",
            f"Without user_id, session_id, HH:MM:SS timestamps, or HTTP referrers, true unique users, session duration, bounce validation, and channel ROI remain invisible (plus {ds['unknown_city_pct']}% Unknown cities &amp; {ds['missing_isrc_pct']}% missing ISRC). Deploy unified analytics tracking before next product launch.",
            "Strategic (60–90 days)  |  Target Impact: Full user-journey, referral &amp; conversion attribution",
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

    doc.build(story, onFirstPage=draw_header_footer, onLaterPages=draw_header_footer)
    print(f"Generated Task 3 PDF report: {PDF_PATH} ({PDF_PATH.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build_pdf()
