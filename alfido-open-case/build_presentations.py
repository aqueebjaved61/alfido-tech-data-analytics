"""Generate both an editable 16:9 PowerPoint (.pptx) and 16:9 Widescreen PDF presentation from outputs/task4_summary.json."""

import json
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image as RLImage,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

BASE_DIR = Path(__file__).parent
OUT_DIR = BASE_DIR / "outputs"
SUMMARY_PATH = OUT_DIR / "task4_summary.json"
PPTX_PATH = BASE_DIR / "Alfido_Open_Case_Presentation.pptx"
PDF_PATH = BASE_DIR / "Alfido_Open_Case_Presentation.pdf"

# Shared color palette
C_NAVY = RGBColor(0x1B, 0x36, 0x5D)
C_SKY = RGBColor(0x25, 0x63, 0xEB)
C_TEAL = RGBColor(0x0D, 0x94, 0x88)
C_AMBER = RGBColor(0xD9, 0x77, 0x06)
C_CORAL = RGBColor(0xDC, 0x26, 0x26)
C_SLATE = RGBColor(0x47, 0x55, 0x69)
C_TEXT = RGBColor(0x0F, 0x17, 0x2A)
C_LIGHT = RGBColor(0xF8, 0xFA, 0xFC)
C_BORDER = RGBColor(0xCB, 0xD5, 0xE1)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_SOFT_BLUE = RGBColor(0xEF, 0xF6, 0xFF)

RL_NAVY = colors.HexColor("#1B365D")
RL_SKY = colors.HexColor("#2563EB")
RL_TEAL = colors.HexColor("#0D9488")
RL_AMBER = colors.HexColor("#D97706")
RL_CORAL = colors.HexColor("#DC2626")
RL_SLATE = colors.HexColor("#475569")
RL_LIGHT = colors.HexColor("#F8FAFC")
RL_BORDER = colors.HexColor("#CBD5E1")
RL_SOFT_BLUE = colors.HexColor("#EFF6FF")


def add_header(slide, title: str, subtitle: str, page_no: int):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.88))
    bar.fill.solid()
    bar.fill.fore_color.rgb = C_NAVY
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.5), Inches(0.10), Inches(11.5), Inches(0.68))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.name = "Calibri"
    p.font.size = Pt(22)
    p.font.bold = True
    p.font.color.rgb = C_WHITE

    p2 = tf.add_paragraph()
    p2.text = subtitle
    p2.font.name = "Calibri"
    p2.font.size = Pt(11.5)
    p2.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    ft = slide.shapes.add_textbox(Inches(0.5), Inches(7.12), Inches(12.333), Inches(0.28))
    ft_tf = ft.text_frame
    fp = ft_tf.paragraphs[0]
    fp.text = f"Alfido Tech Open Case (Task 4) — Simulated Internship Funnel Dataset   |   Slide {page_no}"
    fp.font.name = "Calibri"
    fp.font.size = Pt(9.5)
    fp.font.color.rgb = C_SLATE
    fp.alignment = PP_ALIGN.RIGHT


def add_kpi_card(slide, left, top, w, h, label, value, sub, accent=C_NAVY):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(w), Inches(h))
    card.fill.solid()
    card.fill.fore_color.rgb = C_LIGHT
    card.line.color.rgb = C_BORDER
    card.line.width = Pt(1)

    stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(w), Inches(0.06))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = accent
    stripe.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.12), Inches(top + 0.12), Inches(w - 0.24), Inches(h - 0.18))
    tf = tb.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.text = label
    p1.font.size = Pt(10)
    p1.font.bold = True
    p1.font.color.rgb = C_SLATE
    p1.alignment = PP_ALIGN.CENTER

    p2 = tf.add_paragraph()
    p2.text = value
    p2.font.size = Pt(22)
    p2.font.bold = True
    p2.font.color.rgb = accent
    p2.alignment = PP_ALIGN.CENTER

    p3 = tf.add_paragraph()
    p3.text = sub
    p3.font.size = Pt(9.5)
    p3.font.color.rgb = C_TEXT
    p3.alignment = PP_ALIGN.CENTER


def add_pptx_table(slide, rows, col_widths, left, top, height, font_sz=10):
    n_rows, n_cols = len(rows), len(rows[0])
    shape = slide.shapes.add_table(n_rows, n_cols, Inches(left), Inches(top), Inches(sum(col_widths)), Inches(height))
    tbl = shape.table
    for c_i, cw in enumerate(col_widths):
        tbl.columns[c_i].width = Inches(cw)
    for r_i, row in enumerate(rows):
        for c_i, val in enumerate(row):
            cell = tbl.cell(r_i, c_i)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if r_i == 0:
                cell.fill.fore_color.rgb = C_NAVY
            elif r_i % 2 == 0:
                cell.fill.fore_color.rgb = C_LIGHT
            else:
                cell.fill.fore_color.rgb = C_WHITE
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = str(val)
            p.font.name = "Calibri"
            p.font.size = Pt(font_sz)
            p.font.bold = (r_i == 0 or c_i == 0)
            p.font.color.rgb = C_WHITE if r_i == 0 else C_TEXT


def build_pptx(data: dict):
    ds = data["dataset"]
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # SLIDE 1: TITLE SLIDE
    s1 = prs.slides.add_slide(blank)
    bg = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = C_NAVY
    bg.line.fill.background()

    accent_bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.85), Inches(2.1), Inches(0.12), Inches(2.9))
    accent_bar.fill.solid()
    accent_bar.fill.fore_color.rgb = C_TEAL
    accent_bar.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(1.15), Inches(2.05), Inches(11.2), Inches(3.2))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = "ALFIDO TECH  |  DATA ANALYTICS TASK 4 (OPEN CASE)"
    p0.font.size = Pt(14)
    p0.font.bold = True
    p0.font.color.rgb = RGBColor(0x93, 0xC5, 0xFD)

    p1 = tf.add_paragraph()
    p1.text = "Internship Conversion Funnel &\nCohort Completion Analytics"
    p1.font.size = Pt(38)
    p1.font.bold = True
    p1.font.color.rgb = C_WHITE
    p1.space_before = Pt(8)

    p2 = tf.add_paragraph()
    p2.text = (
        f"Simulated Case-Study Telemetry ({ds['clean_interns']:,} Applicants | {ds['date_min']} to {ds['date_max']})\n"
        "Quantifying Offer Latency SLAs, Mentor Onboarding Lift, Track Drop-Offs & Certification Revenue"
    )
    p2.font.size = Pt(16)
    p2.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)
    p2.space_before = Pt(14)

    # SLIDE 2: BUSINESS QUESTION, SIMULATION NOTE & DATA HYGIENE
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "Business Scope, Simulated Data Disclosure & Hygiene Audit", "Establishing clean metrics before funnel diagnostics", 2)

    disc = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(1.10), Inches(12.23), Inches(1.15))
    disc.fill.solid()
    disc.fill.fore_color.rgb = C_SOFT_BLUE
    disc.line.color.rgb = C_SKY
    dtf = disc.text_frame
    dtf.word_wrap = True
    dp = dtf.paragraphs[0]
    dp.text = (
        f"SIMULATED CASE-STUDY DISCLOSURE & CORE QUESTION: {ds['file']} is a transparently synthetic dataset ({ds['raw_rows']:,} raw rows -> "
        f"{ds['clean_interns']:,} unique interns) built to mirror Alfido Tech's real task-based virtual internship workflow (AICTE & direct tracks). "
        "Business Question: Where do applicants drop off between application and 3-task certification, and which operational interventions maximize completions?"
    )
    dp.font.size = Pt(12)
    dp.font.color.rgb = C_TEXT

    hygiene_rows = [
        ["Data Quality Issue", "Observed Scope", "Remediation Applied"],
        ["Duplicate Submissions", f"{ds['exact_duplicates_removed']} exact duplicate rows", "Deduplicated on Intern_ID (12,140 -> 12,000 unique interns)"],
        ["Mixed Date Formats", "YYYY-MM-DD and ~10% DD/MM/YYYY strings", "Deterministic dual-pass parser (ISO then %d/%m/%Y -> 0 nulls)"],
        ["Inconsistent Labels", "~2.5% casing/whitespace variations in Track & Channel", "Normalized canonical strings (Data Analytics & BI, Python Dev, LinkedIn, AICTE)"],
        ["Latency Sensor Glitches", f"{ds['latency_glitches_fixed']} rows <0 or >240 hrs Time_To_Offer_Hrs", "Flagged glitch rows & imputed Intake_Channel median latency"],
        ["Missing Demographics", f"{ds['missing_city_tier_fixed']} City_Tier nulls; {ds['missing_prior_proj_fixed']} Prior_Projects nulls", "Imputed 'Unknown' City_Tier and median Prior_Projects"],
    ]
    add_pptx_table(s2, hygiene_rows, [2.6, 4.3, 5.33], 0.55, 2.50, 4.20, font_sz=11.5)

    # SLIDE 3: KPI OVERVIEW & 6-STAGE FUNNEL
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "Six-Stage Funnel & 18-Month Seasonal Intake", "Major attrition hits at Offer Acceptance and Task 1 Onboarding", 3)

    add_kpi_card(s3, 0.55, 1.05, 2.9, 1.15, "CLEAN APPLICANTS", f"{ds['clean_interns']:,}", "18 months (Jan '25 – Jun '26)", C_NAVY)
    add_kpi_card(s3, 3.65, 1.05, 2.9, 1.15, "OFFER ACCEPTANCE", f"{ds['overall_offer_accept_pct']}%", f"{data['funnel'][1]['Interns']:,} accepted offers", C_SKY)
    add_kpi_card(s3, 6.75, 1.05, 2.9, 1.15, "TASK 3 COMPLETION", f"{ds['overall_task3_pct']}%", f"{data['funnel'][4]['Interns']:,} certificate-eligible", C_TEAL)
    add_kpi_card(s3, 9.85, 1.05, 2.93, 1.15, "VERIFICATION REVENUE", f"INR {ds['total_revenue_inr']/1e5:.2f}L", f"{ds['paid_certifications']:,} paid | {ds['overall_cert_pct']}% certified", C_AMBER)

    s3.shapes.add_picture(str(OUT_DIR / "01_internship_conversion_funnel.png"), Inches(0.55), Inches(2.38), width=Inches(12.23))

    # SLIDE 4: OFFER LATENCY & MENTOR ONBOARDING DRIVERS
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "Root-Cause Drivers: Offer Dispatch SLA & Mentor Activation", "Fast offer turnaround (<24h) and Week-1 mentor onboarding transform completion", 4)
    s4.shapes.add_picture(str(OUT_DIR / "02_onboarding_latency_drivers.png"), Inches(0.55), Inches(1.05), width=Inches(12.23))

    lat_fast = data["latency_bands"][0]["Offer_Accept_%"]
    lat_slow = data["latency_bands"][2]["Offer_Accept_%"]
    m_no_t3 = data["mentor_impact"][0]["Task3_%"]
    m_yes_t3 = data["mentor_impact"][1]["Task3_%"]
    take4 = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(5.12), Inches(12.23), Inches(1.75))
    take4.fill.solid()
    take4.fill.fore_color.rgb = C_LIGHT
    take4.line.color.rgb = C_BORDER
    t4f = take4.text_frame
    t4f.word_wrap = True
    p_k = t4f.paragraphs[0]
    p_k.text = (
        f"KEY OPERATIONAL INSIGHTS:\n"
        f"• Offer Dispatch SLA: Fast offers (<=24h) achieve {lat_fast:.1f}% acceptance vs. {lat_slow:.1f}% when delayed >48h—a {lat_fast - lat_slow:.1f} pp conversion gap.\n"
        f"• Mentor Onboarding Lift: Among accepters, attending Day-2 Mentor Onboarding raises Task 3 completion from {m_no_t3:.1f}% to {m_yes_t3:.1f}% "
        f"(and cuts Task 1 start delay from {data['mentor_impact'][0]['Median_Task1_Delay']:.1f}d to {data['mentor_impact'][1]['Median_Task1_Delay']:.1f}d).\n"
        f"• Compounding Engagement: Combining Mentor Onboarding + 6+ active Discord days drives Task 3 completion to {data['discord_mentor_matrix']['1']['6+d (Active)']:.1f}%."
    )
    p_k.font.size = Pt(12)
    p_k.font.color.rgb = C_TEXT

    # SLIDE 5: CHANNEL ECONOMICS, TRACKS & LOGISTIC REGRESSION
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "Channel ROI, Track Difficulty & Predictive Model", f"Logistic Regression predicts Task 3 completion at {ds['logistic_auc']:.3f} ROC-AUC ({ds['logistic_acc_pct']}% accuracy)", 5)
    s5.shapes.add_picture(str(OUT_DIR / "03_channel_track_economics.png"), Inches(0.55), Inches(1.02), width=Inches(12.23))

    ch_rows = [["Intake Channel", "Applicants", "Offer Accept %", "Task 3 Done %", "Certified %", "Fee Revenue (INR)", "Rev / Applicant"]]
    for r in data["channels"]:
        ch_rows.append([
            r["Intake_Channel"], f"{r['Applicants']:,}", f"{r['Offer_Accept_%']:.1f}%",
            f"{r['Task3_%']:.1f}%", f"{r['Certified_%']:.1f}%", f"INR {r['Revenue_INR']:,.0f}", f"INR {r['Rev_Per_Applicant_INR']:.1f}"
        ])
    add_pptx_table(s5, ch_rows, [2.1, 1.35, 1.5, 1.5, 1.4, 2.2, 2.18], 0.55, 4.88, 2.08, font_sz=10.5)

    # SLIDE 6: 5 RECOMMENDATIONS & ROADMAP
    s6 = prs.slides.add_slide(blank)
    add_header(s6, "Strategic Action Plan: 5 Recommendations for Alfido Tech", "Prioritized interventions across onboarding, channel mix, curriculum & telemetry", 6)

    rec_rows = [
        ["#", "Strategic Recommendation", "Quantified Evidence", "Target Impact"],
        ["1", "Automate <=24h Offer Dispatch (Fix AICTE Queue)", f"Offer accept drops {lat_fast:.1f}% (<=24h) -> {lat_slow:.1f}% (>48h)", "+8–12 pp Offer Acceptance"],
        ["2", "Mandate Day-2 Mentor Session & Discord Pods", f"Task 3 jumps {m_no_t3:.1f}% -> {m_yes_t3:.1f}% (+{data['discord_mentor_matrix']['1']['6+d (Active)']:.1f}% w/ Discord 6+d)", "+15 pp Cohort Completion"],
        ["3", "Reallocate Ad Spend to Referrals & LinkedIn", "Campus Referral & LinkedIn lead yield & INR/applicant vs. IG Reels", "Higher Paid LOR ROI"],
        ["4", "Scaffold Week-1 AI/ML, Web & 3-Month Tracks", "AI/ML (29.8%) & Full-Stack (31.4%) trail Data Analytics & BI (33.7%)", "Lower Week-1 Attrition"],
        ["5", "Upsell Portfolio Add-Ons to AICTE Finishers", "AICTE brings 36% of intake at INR 0 fee; enforce ISO/range logging", "New Revenue + Clean CRM"],
    ]
    add_pptx_table(s6, rec_rows, [0.55, 3.85, 4.85, 2.98], 0.55, 1.22, 5.45, font_sz=11.5)

    prs.save(str(PPTX_PATH))
    print(f"Generated PowerPoint deck: {PPTX_PATH} ({PPTX_PATH.stat().st_size:,} bytes)")


def build_widescreen_pdf(data: dict):
    ds = data["dataset"]
    pagesize = (13.333 * inch, 7.5 * inch)
    doc = SimpleDocTemplate(
        str(PDF_PATH),
        pagesize=pagesize,
        leftMargin=0.45 * inch,
        rightMargin=0.45 * inch,
        topMargin=0.40 * inch,
        bottomMargin=0.40 * inch,
        title="Alfido Tech Open Case Presentation",
    )
    w = 13.333 * inch - 0.90 * inch
    styles = getSampleStyleSheet()
    s_title = ParagraphStyle("t", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=28, textColor=colors.white, leading=34)
    s_kicker = ParagraphStyle("k", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=12, textColor=colors.HexColor("#93C5FD"), leading=16)
    s_sub = ParagraphStyle("s", parent=styles["Normal"], fontName="Helvetica", fontSize=13, textColor=colors.HexColor("#E2E8F0"), leading=18)
    s_h1 = ParagraphStyle("h1", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=17, textColor=RL_NAVY, leading=21, spaceAfter=6)
    s_body = ParagraphStyle("b", parent=styles["Normal"], fontName="Helvetica", fontSize=10.5, textColor=colors.HexColor("#1E293B"), leading=14.5, spaceAfter=6)
    s_th = ParagraphStyle("th", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=9.5, textColor=colors.white, leading=12)
    s_tc = ParagraphStyle("tc", parent=styles["Normal"], fontName="Helvetica", fontSize=9.2, textColor=colors.HexColor("#1E293B"), leading=12)
    s_tcb = ParagraphStyle("tcb", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=9.2, textColor=RL_NAVY, leading=12)

    def make_tbl(rows, widths, pad_v=6):
        t = Table(rows, colWidths=widths, repeatRows=1)
        cmds = [
            ("BACKGROUND", (0, 0), (-1, 0), RL_NAVY),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("GRID", (0, 0), (-1, -1), 0.5, RL_BORDER),
            ("TOPPADDING", (0, 0), (-1, -1), pad_v),
            ("BOTTOMPADDING", (0, 0), (-1, -1), pad_v),
            ("LEFTPADDING", (0, 0), (-1, -1), 7),
            ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ]
        for r in range(1, len(rows)):
            if r % 2 == 0:
                cmds.append(("BACKGROUND", (0, r), (-1, r), RL_LIGHT))
        t.setStyle(TableStyle(cmds))
        return t

    def img(name, max_w, max_h):
        im = RLImage(str(OUT_DIR / name))
        sc = min(max_w / im.imageWidth, max_h / im.imageHeight)
        im.drawWidth = im.imageWidth * sc
        im.drawHeight = im.imageHeight * sc
        im.hAlign = "CENTER"
        return im

    story = []
    # Slide 1
    cover = Table([[
        Paragraph("ALFIDO TECH  |  DATA ANALYTICS TASK 4 (OPEN CASE)", s_kicker),
    ], [
        Paragraph("Internship Conversion Funnel &amp;<br/>Cohort Completion Analytics", s_title),
    ], [
        Paragraph(
            f"Simulated Case-Study Telemetry ({ds['clean_interns']:,} Unique Applicants | {ds['date_min']} to {ds['date_max']})<br/>"
            "Quantifying Offer Latency SLAs, Mentor Onboarding Lift, Track Drop-Offs &amp; Verification Revenue",
            s_sub,
        ),
    ]], colWidths=[w], rowHeights=[0.6 * inch, 2.0 * inch, 1.6 * inch])
    cover.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), RL_NAVY),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 36),
        ("RIGHTPADDING", (0, 0), (-1, -1), 36),
        ("TOPPADDING", (0, 0), (0, 0), 30),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 30),
    ]))
    story.append(Spacer(1, 0.9 * inch))
    story.append(cover)

    # Slide 2
    story.append(PageBreak())
    story.append(Paragraph("Slide 2 — Business Scope, Simulated Disclosure &amp; Hygiene Audit", s_h1))
    disc_box = Table([[
        Paragraph(
            f"<b>Simulated Case-Study Disclosure:</b> <i>{ds['file']}</i> is an explicitly synthetic dataset ({ds['raw_rows']:,} raw rows -> "
            f"{ds['clean_interns']:,} clean interns) modeling Alfido Tech's virtual task-based internship workflow. "
            "<b>Business Question:</b> Where do applicants drop off across the 6-stage funnel, and which levers lift Task 3 completion and LOR revenue?",
            s_body,
        )
    ]], colWidths=[w])
    disc_box.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), RL_SOFT_BLUE), ("BOX", (0, 0), (-1, -1), 0.9, RL_SKY), ("PADDING", (0, 0), (-1, -1), 10)]))
    story.append(disc_box)
    story.append(Spacer(1, 14))
    h_rows = [[Paragraph(h, s_th) for h in ["Data Quality Issue", "Observed Scope", "Remediation Applied"]]]
    for a, b, c in [
        ("Duplicate Submissions", f"{ds['exact_duplicates_removed']} exact duplicate rows", "Deduplicated on Intern_ID (12,140 -> 12,000 unique interns)"),
        ("Mixed Date Formats", "YYYY-MM-DD and ~10% DD/MM/YYYY strings", "Deterministic dual-pass parser (ISO then %d/%m/%Y -> 0 nulls)"),
        ("Inconsistent Labels", "~2.5% casing/whitespace variations in Track & Channel", "Standardized canonical names (Data Analytics & BI, Python Dev, LinkedIn, AICTE)"),
        ("Latency Sensor Glitches", f"{ds['latency_glitches_fixed']} rows <0 or >240 hrs Time_To_Offer_Hrs", "Flagged glitch rows & imputed Intake_Channel median latency"),
        ("Missing Demographics", f"{ds['missing_city_tier_fixed']} City_Tier nulls; {ds['missing_prior_proj_fixed']} Prior_Projects nulls", "Imputed 'Unknown' City_Tier and cohort median Prior_Projects"),
    ]:
        h_rows.append([Paragraph(a, s_tcb), Paragraph(b, s_tc), Paragraph(c, s_tc)])
    story.append(make_tbl(h_rows, [2.7 * inch, 4.3 * inch, w - 7.0 * inch], pad_v=8))

    # Slide 3
    story.append(PageBreak())
    story.append(Paragraph("Slide 3 — Six-Stage Conversion Funnel &amp; Seasonal Intake Waves", s_h1))
    kl = ParagraphStyle("kl", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8.5, textColor=RL_SLATE, alignment=TA_CENTER)
    kv = ParagraphStyle("kv", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=18, textColor=RL_NAVY, alignment=TA_CENTER, leading=22)
    ks = ParagraphStyle("ks", parent=styles["Normal"], fontName="Helvetica", fontSize=8.5, textColor=RL_TEAL, alignment=TA_CENTER)
    kpis = [[
        [Paragraph("CLEAN APPLICANTS", kl), Paragraph(f"{ds['clean_interns']:,}", kv), Paragraph("Jan 2025 – Jun 2026", ks)],
        [Paragraph("OFFER ACCEPTANCE", kl), Paragraph(f"{ds['overall_offer_accept_pct']}%", kv), Paragraph(f"{data['funnel'][1]['Interns']:,} accepters", ks)],
        [Paragraph("TASK 3 COMPLETION", kl), Paragraph(f"{ds['overall_task3_pct']}%", kv), Paragraph(f"{data['funnel'][4]['Interns']:,} eligible", ks)],
        [Paragraph("VERIFICATION REVENUE", kl), Paragraph(f"INR {ds['total_revenue_inr']/1e5:.2f}L", kv), Paragraph(f"{ds['paid_certifications']:,} paid ({ds['overall_cert_pct']}% cert.)", ks)],
    ]]
    kt = Table(kpis, colWidths=[w / 4.0] * 4)
    kt.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), RL_LIGHT), ("BOX", (0, 0), (0, 0), 0.7, RL_BORDER), ("BOX", (1, 0), (1, 0), 0.7, RL_BORDER), ("BOX", (2, 0), (2, 0), 0.7, RL_BORDER), ("BOX", (3, 0), (3, 0), 0.7, RL_BORDER), ("PADDING", (0, 0), (-1, -1), 7)]))
    story.append(kt)
    story.append(Spacer(1, 10))
    story.append(img("01_internship_conversion_funnel.png", w, 4.65 * inch))

    # Slide 4
    story.append(PageBreak())
    story.append(Paragraph("Slide 4 — Operational Bottlenecks: Offer Dispatch SLA &amp; Mentor Onboarding", s_h1))
    story.append(img("02_onboarding_latency_drivers.png", w, 4.15 * inch))
    story.append(Spacer(1, 10))
    lat_fast = data["latency_bands"][0]["Offer_Accept_%"]
    lat_slow = data["latency_bands"][2]["Offer_Accept_%"]
    m_no_t3 = data["mentor_impact"][0]["Task3_%"]
    m_yes_t3 = data["mentor_impact"][1]["Task3_%"]
    b4 = Table([[Paragraph(
        f"<b>Key Operational Findings:</b><br/>"
        f"1. <b>Offer Speed Matters:</b> Fast offers (&lt;=24h) achieve <b>{lat_fast:.1f}%</b> acceptance vs. <b>{lat_slow:.1f}%</b> when delayed &gt;48h.<br/>"
        f"2. <b>Mentor Activation Lift:</b> Day-2 Mentor Session lifts Task 3 completion from <b>{m_no_t3:.1f}%</b> to <b>{m_yes_t3:.1f}%</b> "
        f"and cuts Task 1 start delay from {data['mentor_impact'][0]['Median_Task1_Delay']:.1f}d to {data['mentor_impact'][1]['Median_Task1_Delay']:.1f}d.<br/>"
        f"3. <b>Compounding Effect:</b> Mentor Attendance + 6+ active Discord days pushes Task 3 completion to <b>{data['discord_mentor_matrix']['1']['6+d (Active)']:.1f}%</b>.",
        s_body
    )]], colWidths=[w])
    b4.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), RL_LIGHT), ("BOX", (0, 0), (-1, -1), 0.7, RL_BORDER), ("PADDING", (0, 0), (-1, -1), 10)]))
    story.append(b4)

    # Slide 5
    story.append(PageBreak())
    story.append(Paragraph(f"Slide 5 — Channel Economics, Track Difficulty &amp; Logistic Drivers (AUC = {ds['logistic_auc']:.3f})", s_h1))
    story.append(img("03_channel_track_economics.png", w, 3.85 * inch))
    story.append(Spacer(1, 8))
    c_rows = [[Paragraph(h, s_th) for h in ["Intake Channel", "Applicants", "Offer Accept %", "Task 3 Done %", "Certified %", "Fee Revenue (INR)", "Rev / Applicant"]]]
    for r in data["channels"]:
        c_rows.append([
            Paragraph(r["Intake_Channel"], s_tcb), Paragraph(f"{r['Applicants']:,}", s_tc),
            Paragraph(f"{r['Offer_Accept_%']:.1f}%", s_tc), Paragraph(f"{r['Task3_%']:.1f}%", s_tcb),
            Paragraph(f"{r['Certified_%']:.1f}%", s_tc), Paragraph(f"INR {r['Revenue_INR']:,.0f}", s_tc),
            Paragraph(f"INR {r['Rev_Per_Applicant_INR']:.1f}", s_tcb),
        ])
    story.append(make_tbl(c_rows, [2.2*inch, 1.35*inch, 1.45*inch, 1.45*inch, 1.35*inch, 2.3*inch, w - 10.1*inch], pad_v=4.5))

    # Slide 6
    story.append(PageBreak())
    story.append(Paragraph("Slide 6 — Five Strategic Recommendations for Alfido Tech", s_h1))
    r_rows = [[Paragraph(h, s_th) for h in ["#", "Strategic Recommendation", "Quantified Evidence", "Target Impact"]]]
    for idx, title, ev, imp in [
        ("1", "Automate <=24h Offer Dispatch (Fix AICTE Queue)", f"Offer accept drops {lat_fast:.1f}% (<=24h) -> {lat_slow:.1f}% (>48h)", "+8–12 pp Offer Acceptance"),
        ("2", "Mandate Day-2 Mentor Session & Discord Pods", f"Task 3 jumps {m_no_t3:.1f}% -> {m_yes_t3:.1f}% ({data['discord_mentor_matrix']['1']['6+d (Active)']:.1f}% w/ Discord 6+d)", "+15 pp Cohort Completion"),
        ("3", "Shift Ad Spend to Campus Referrals & LinkedIn", "Campus Referral & LinkedIn lead yield & INR/applicant vs. IG Reels", "Higher Paid LOR ROI"),
        ("4", "Scaffold Week-1 AI/ML, Web & 3-Month Tracks", "AI/ML (29.8%) & Full-Stack (31.4%) trail Data Analytics & BI (33.7%)", "Lower Week-1 Attrition"),
        ("5", "Upsell Portfolio Add-Ons on Free AICTE Finishers", "AICTE brings 36% intake at INR 0 fee; enforce ISO/range CRM checks", "New Revenue + Clean CRM"),
    ]:
        r_rows.append([Paragraph(idx, s_tcb), Paragraph(title, s_tcb), Paragraph(ev, s_tc), Paragraph(imp, s_tcb)])
    story.append(make_tbl(r_rows, [0.55*inch, 3.9*inch, 5.1*inch, w - 9.55*inch], pad_v=11))

    doc.build(story)
    print(f"Generated Widescreen PDF presentation: {PDF_PATH} ({PDF_PATH.stat().st_size:,} bytes)")


def main():
    with open(SUMMARY_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    build_pptx(data)
    build_widescreen_pdf(data)


if __name__ == "__main__":
    main()
