import os
import subprocess
import sys
from pathlib import Path

import pypdfium2 as pdfium
from pypdf import PdfReader
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

# ==============================================================================
# CONFIGURATION — Swap these before final Unstop upload and re-run script
# ==============================================================================
TEAM_NAME = "Aapka Jeevan Sathi"
INSTITUTE = "Army Institute of Technology (AIT), Pune"
PROTOTYPE_URL = "https://pitaji-ki-guarantee.vercel.app"
VIDEO_URL = "https://youtu.be/pitaji-ki-guarantee-demo"

OUTPUT_DIR = Path(__file__).resolve().parent
PPTX_PATH = OUTPUT_DIR / f"AIT Pune_{TEAM_NAME}.pptx"
PDF_PATH = OUTPUT_DIR / f"AIT Pune_{TEAM_NAME}.pdf"
PREVIEW_IMG_PATH = OUTPUT_DIR / "preview.png"

# Brand Palette
NAVY = RGBColor(0x14, 0x28, 0x50)       # #142850
NAVY_DARK = RGBColor(0x0D, 0x1B, 0x38)  # #0D1B38
NAVY_CARD = RGBColor(0x1D, 0x37, 0x6A)  # #1D376A
EMERALD = RGBColor(0x1B, 0x7A, 0x56)    # #1B7A56
EMERALD_BRIGHT = RGBColor(0x34, 0xD3, 0x99)
CRIMSON = RGBColor(0xDC, 0x26, 0x26)    # #DC2626
WHITE = RGBColor(0xFF, 0xFF, 0xFF)      # #FFFFFF
CANVAS = RGBColor(0xF8, 0xFA, 0xFC)     # #F8FAFC
BORDER = RGBColor(0xE2, 0xE8, 0xF0)     # #E2E8F0
RULE = RGBColor(0xCB, 0xD5, 0xE1)       # #CBD5E1
TEXT_DARK = RGBColor(0x0F, 0x17, 0x2A)  # #0F172A
TEXT_MUTED = RGBColor(0x47, 0x55, 0x69) # #475569
TEXT_LIGHT = RGBColor(0x64, 0x74, 0x8B) # #64748B
SLATE_HEADER_SUB = RGBColor(0xCB, 0xD5, 0xE1)

TINT_CRIMSON = RGBColor(0xFE, 0xF2, 0xF2)
TINT_EMERALD = RGBColor(0xEC, 0xFD, 0xF5)
TINT_EMERALD_SOFT = RGBColor(0xD1, 0xFA, 0xE5)
TINT_NAVY = RGBColor(0xEE, 0xF2, 0xF8)

FONT_FAMILY = "Segoe UI"


def set_slide_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(
    slide,
    x,
    y,
    w,
    h,
    fill_color=None,
    line_color=None,
    line_width=1.0,
    rounded=False,
    radius=0.05,
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(
        shape_type, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    if rounded and shape.adjustments:
        shape.adjustments[0] = radius

    if fill_color is not None:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill_color
    else:
        shape.fill.background()

    if line_color is not None:
        shape.line.color.rgb = line_color
        shape.line.width = Pt(line_width)
    else:
        shape.line.fill.background()
    return shape


def add_chevron(slide, x, y, w, h, fill_color):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.CHEVRON, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    shape.line.fill.background()
    return shape


def add_text_box(
    slide,
    x,
    y,
    w,
    h,
    text="",
    font_size=11,
    color=TEXT_DARK,
    bold=False,
    italic=False,
    align=PP_ALIGN.LEFT,
    valign=MSO_ANCHOR.TOP,
    margin_lr=0.0,
    margin_tb=0.0,
    line_spacing=1.15,
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(margin_lr)
    tf.margin_right = Inches(margin_lr)
    tf.margin_top = Inches(margin_tb)
    tf.margin_bottom = Inches(margin_tb)

    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    run = p.add_run()
    run.text = text
    run.font.name = FONT_FAMILY
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return tb


def add_rich_paragraph(
    tf,
    segments,
    first=False,
    align=PP_ALIGN.LEFT,
    space_after=4,
    line_spacing=1.15,
):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    p.space_after = Pt(space_after)
    p.line_spacing = line_spacing
    for seg in segments:
        text, size, color, bold, italic = seg
        run = p.add_run()
        run.text = text
        run.font.name = FONT_FAMILY
        run.font.size = Pt(size)
        run.font.color.rgb = color
        run.font.bold = bold
        run.font.italic = italic
    return p


def add_pill(
    slide,
    x,
    y,
    w,
    h,
    text,
    fill_color,
    text_color,
    font_size=8.5,
    bold=True,
    line_color=None,
):
    shape = add_rect(
        slide,
        x,
        y,
        w,
        h,
        fill_color=fill_color,
        line_color=line_color,
        line_width=0.75,
        rounded=True,
        radius=0.5,
    )
    tf = shape.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.08)
    tf.margin_right = Inches(0.08)
    tf.margin_top = Inches(0.0)
    tf.margin_bottom = Inches(0.0)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = FONT_FAMILY
    r.font.size = Pt(font_size)
    r.font.bold = bold
    r.font.color.rgb = text_color
    return shape


def add_header_and_footer(slide, title, subtitle, slide_num):
    # Top Navy Banner
    add_rect(slide, 0.0, 0.0, 13.333, 1.00, fill_color=NAVY)
    # Emerald bottom accent strip
    add_rect(slide, 0.0, 1.00, 13.333, 0.045, fill_color=EMERALD)

    # Shield Icon Badge on Left
    shield = slide.shapes.add_shape(
        MSO_SHAPE.PENTAGON, Inches(0.45), Inches(0.20), Inches(0.50), Inches(0.58)
    )
    shield.rotation = 90
    shield.fill.solid()
    shield.fill.fore_color.rgb = EMERALD
    shield.line.color.rgb = WHITE
    shield.line.width = Pt(1.25)

    add_text_box(
        slide,
        0.45,
        0.25,
        0.50,
        0.44,
        text="SBI",
        font_size=10,
        color=WHITE,
        bold=True,
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
    )

    # Title & Subtitle
    add_text_box(
        slide,
        1.08,
        0.14,
        10.12,
        0.44,
        text=title,
        font_size=16.5 if len(title) > 78 else 18.0,
        color=WHITE,
        bold=True,
        valign=MSO_ANCHOR.MIDDLE,
    )
    add_text_box(
        slide,
        1.08,
        0.58,
        10.10,
        0.32,
        text=subtitle,
        font_size=11,
        color=SLATE_HEADER_SUB,
        italic=True,
        valign=MSO_ANCHOR.MIDDLE,
    )

    # Right Badge inside Header
    add_pill(
        slide,
        11.28,
        0.22,
        1.62,
        0.28,
        "SBI LIFE IDEATIONX 3.0",
        fill_color=NAVY_CARD,
        text_color=WHITE,
        font_size=8,
        bold=True,
        line_color=RGBColor(0x3B, 0x59, 0x98),
    )
    add_text_box(
        slide,
        11.28,
        0.54,
        1.62,
        0.24,
        text=f"ROUND 1 • SLIDE {slide_num} OF 2",
        font_size=8,
        color=EMERALD_BRIGHT,
        bold=True,
        align=PP_ALIGN.CENTER,
    )

    # Footer Hairline & Text
    add_rect(slide, 0.45, 7.12, 12.433, 0.012, fill_color=RULE)
    add_text_box(
        slide,
        0.45,
        7.16,
        11.40,
        0.24,
        text=(
            f"SBI Life IdeationX 3.0 | Team {TEAM_NAME} — {INSTITUTE} | "
            "Confidential Concept Submission"
        ),
        font_size=8.5,
        color=TEXT_LIGHT,
        valign=MSO_ANCHOR.MIDDLE,
    )
    add_text_box(
        slide,
        12.00,
        7.16,
        0.88,
        0.24,
        text=f"{slide_num} / 2",
        font_size=9,
        color=NAVY,
        bold=True,
        align=PP_ALIGN.RIGHT,
        valign=MSO_ANCHOR.MIDDLE,
    )


def build_slide_1(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, CANVAS)

    add_header_and_footer(
        slide,
        title="Pitaji Ki Guarantee: Turning Education Loan Anxiety into 30-Year Retail Term Retention",
        subtitle="Pitaji ka bojh, ab SBI Life ka bharosa — A 2-Stage Group-to-Retail Conversion Engine for Gen Z",
        slide_num=1,
    )

    # ==========================================================================
    # ZONE 1 (Top-Left): Crimson Accent Card — The Behavioral & Market Gap
    # ==========================================================================
    add_rect(
        slide,
        0.45,
        1.22,
        5.42,
        3.84,
        fill_color=WHITE,
        line_color=BORDER,
        line_width=1.0,
        rounded=True,
        radius=0.03,
    )
    add_rect(slide, 0.45, 1.22, 5.42, 0.07, fill_color=CRIMSON)

    add_pill(
        slide,
        0.66,
        1.40,
        2.38,
        0.26,
        "THE BEHAVIORAL & MARKET GAP",
        fill_color=TINT_CRIMSON,
        text_color=CRIMSON,
        font_size=8,
        line_color=RGBColor(0xFC, 0xA5, 0xA5),
    )
    add_text_box(
        slide,
        0.66,
        1.72,
        5.00,
        0.34,
        text="Why Gen Z Ignores Term Plans — & Parents Carry the Risk",
        font_size=13,
        color=NAVY,
        bold=True,
    )

    gap_items = [
        (
            "01",
            "The Myth vs. Reality:",
            " 18–22-year-old students ignore traditional term insurance because they don't fear mortality—",
            "they fear burdening their parents",
            ", who co-sign loans and pledge life-savings FDs or home papers (mandatory for >₹7.5L under RBI/SBI norms).",
        ),
        (
            "02",
            "The Moratorium Trap:",
            " During the 4-year course + 1-year moratorium, ",
            "0% principal is repaid",
            "—leaving parents exposed to 100% of the sanctioned loan liability (₹12L–₹22L) throughout college.",
        ),
        (
            "03",
            "SBI Life's Acquisition Bottleneck:",
            " Acquiring 22-year-old retail term buyers in the open market carries ",
            "high CAC, medical underwriting drop-offs",
            ", and fierce aggregator competition.",
        ),
    ]

    item_y = 2.15
    for num, lead, part1, bold_mid, part2 in gap_items:
        # Subtle item card
        add_rect(
            slide,
            0.66,
            item_y,
            5.00,
            0.88,
            fill_color=CANVAS,
            line_color=BORDER,
            line_width=0.75,
            rounded=True,
            radius=0.08,
        )
        # Number circle
        badge = add_rect(
            slide,
            0.78,
            item_y + 0.14,
            0.30,
            0.28,
            fill_color=CRIMSON,
            rounded=True,
            radius=0.35,
        )
        tf_b = badge.text_frame
        tf_b.margin_left = tf_b.margin_right = tf_b.margin_top = tf_b.margin_bottom = 0
        tf_b.vertical_anchor = MSO_ANCHOR.MIDDLE
        pb = tf_b.paragraphs[0]
        pb.alignment = PP_ALIGN.CENTER
        rb = pb.add_run()
        rb.text = num
        rb.font.name = FONT_FAMILY
        rb.font.size = Pt(8.5)
        rb.font.bold = True
        rb.font.color.rgb = WHITE

        tb = slide.shapes.add_textbox(
            Inches(1.18), Inches(item_y + 0.08), Inches(4.36), Inches(0.76)
        )
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        add_rich_paragraph(
            tf,
            [
                (lead, 9.5, NAVY, True, False),
                (part1, 9.2, TEXT_DARK, False, False),
                (bold_mid, 9.2, CRIMSON, True, False),
                (part2, 9.2, TEXT_DARK, False, False),
            ],
            first=True,
            space_after=0,
            line_spacing=1.14,
        )
        item_y += 0.95

    # ==========================================================================
    # ZONE 2 (Top-Right): Navy -> Emerald 2-Stage Architecture
    # ==========================================================================
    add_rect(
        slide,
        6.07,
        1.22,
        6.81,
        3.84,
        fill_color=WHITE,
        line_color=BORDER,
        line_width=1.0,
        rounded=True,
        radius=0.03,
    )
    # Split top bar: Navy -> Emerald
    add_rect(slide, 6.07, 1.22, 3.405, 0.07, fill_color=NAVY)
    add_rect(slide, 9.475, 1.22, 3.405, 0.07, fill_color=EMERALD)

    add_pill(
        slide,
        6.28,
        1.40,
        2.95,
        0.26,
        '2-STAGE "GROUP-TO-RETAIL" ARCHITECTURE',
        fill_color=TINT_EMERALD,
        text_color=EMERALD,
        font_size=8,
        line_color=RGBColor(0x6E, 0xE7, 0xB7),
    )
    add_text_box(
        slide,
        6.28,
        1.72,
        6.40,
        0.34,
        text="Protect Parents in College → Auto-Convert Graduate on First Salary",
        font_size=13,
        color=NAVY,
        bold=True,
    )

    # Stage 1 Sub-Card
    add_rect(
        slide,
        6.28,
        2.12,
        3.04,
        2.78,
        fill_color=TINT_NAVY,
        line_color=NAVY,
        line_width=1.25,
        rounded=True,
        radius=0.05,
    )
    add_rect(slide, 6.28, 2.12, 3.04, 0.44, fill_color=NAVY)
    add_text_box(
        slide,
        6.40,
        2.15,
        2.80,
        0.38,
        text="STAGE 1 • AGE 18–22 (IN COLLEGE)\nGroup Credit-Life Loan Shield",
        font_size=8.8,
        color=WHITE,
        bold=True,
        valign=MSO_ANCHOR.MIDDLE,
        line_spacing=1.05,
    )

    tb_s1 = slide.shapes.add_textbox(
        Inches(6.42), Inches(2.65), Inches(2.76), Inches(2.16)
    )
    tf_s1 = tb_s1.text_frame
    tf_s1.word_wrap = True
    tf_s1.margin_left = tf_s1.margin_right = tf_s1.margin_top = tf_s1.margin_bottom = 0
    add_rich_paragraph(
        tf_s1,
        [
            ("• Auto-Attached at Sanction: ", 9.2, NAVY, True, False),
            (
                "SBI is Master Policyholder (~0.09% p.a. bundled in loan).",
                9.2,
                TEXT_DARK,
                False,
                False,
            ),
        ],
        first=True,
        space_after=7,
    )
    add_rich_paragraph(
        tf_s1,
        [
            ("• 100% Principal Shield: ", 9.2, NAVY, True, False),
            (
                "Settles full unpaid loan balance if tragedy strikes; parent's FD/house stays 100% untouched.",
                9.2,
                TEXT_DARK,
                False,
                False,
            ),
        ],
        space_after=7,
    )
    add_rich_paragraph(
        tf_s1,
        [
            ("• Emotional Hook: ", 9.2, NAVY, True, False),
            ("Instant ", 9.2, TEXT_DARK, False, False),
            ('"Guarantee Shield Certificate"', 9.2, EMERALD, True, False),
            (
                " sent to Pitaji/Mummy via WhatsApp & DigiLocker.",
                9.2,
                TEXT_DARK,
                False,
                False,
            ),
        ],
        space_after=0,
    )

    # Arrow between Stage 1 and Stage 2
    add_chevron(slide, 9.36, 3.30, 0.24, 0.42, EMERALD)

    # Stage 2 Sub-Card
    add_rect(
        slide,
        9.64,
        2.12,
        3.04,
        2.78,
        fill_color=TINT_EMERALD,
        line_color=EMERALD,
        line_width=1.25,
        rounded=True,
        radius=0.05,
    )
    add_rect(slide, 9.64, 2.12, 3.04, 0.44, fill_color=EMERALD)
    add_text_box(
        slide,
        9.76,
        2.15,
        2.80,
        0.38,
        text="STAGE 2 • AGE 22 (FIRST SALARY DAY)\n1-Tap Zero-Medical Retail Conversion",
        font_size=8.8,
        color=WHITE,
        bold=True,
        valign=MSO_ANCHOR.MIDDLE,
        line_spacing=1.05,
    )

    tb_s2 = slide.shapes.add_textbox(
        Inches(9.78), Inches(2.65), Inches(2.76), Inches(2.16)
    )
    tf_s2 = tb_s2.text_frame
    tf_s2.word_wrap = True
    tf_s2.margin_left = tf_s2.margin_right = tf_s2.margin_top = tf_s2.margin_bottom = 0
    add_rich_paragraph(
        tf_s2,
        [
            ("• Salary-Day Trigger: ", 9.2, EMERALD, True, False),
            (
                "Auto-fires when first salary credits to graduate's SBI Savings A/C.",
                9.2,
                TEXT_DARK,
                False,
                False,
            ),
        ],
        first=True,
        space_after=6,
    )
    add_rich_paragraph(
        tf_s2,
        [
            ("• 30-Yr (Till 52) / Till 60 Level Term: ", 9.2, EMERALD, True, False),
            (
                "1x base cover (capped at loan) + up to 2x top-up.",
                9.2,
                TEXT_DARK,
                False,
                False,
            ),
        ],
        space_after=7,
    )
    add_rich_paragraph(
        tf_s2,
        [
            (
                "✓ Zero Fresh Medical Checkups\n✓ Locked Age-22 Rate (₹11/L/mo + GST)\n✓ 1-Tap e-NACH Auto-Debit",
                8.9,
                NAVY,
                True,
                False,
            ),
        ],
        space_after=0,
        line_spacing=1.18,
    )

    # ==========================================================================
    # ZONE 3 (Bottom Strip): Persona Unit Walkthrough (Aarav Sharma)
    # ==========================================================================
    add_rect(
        slide,
        0.45,
        5.22,
        12.433,
        1.76,
        fill_color=WHITE,
        line_color=BORDER,
        line_width=1.0,
        rounded=True,
        radius=0.04,
    )
    add_rect(slide, 0.45, 5.22, 0.08, 1.76, fill_color=NAVY)

    add_pill(
        slide,
        0.68,
        5.34,
        2.30,
        0.25,
        "REAL PERSONA UNIT WALKTHROUGH",
        fill_color=TINT_NAVY,
        text_color=NAVY,
        font_size=7.8,
        line_color=RULE,
    )
    add_text_box(
        slide,
        3.10,
        5.32,
        6.80,
        0.28,
        text="Aarav Sharma (B.Tech, NIT Trichy) — ₹12L Education Loan to Age-52 Protection",
        font_size=11.5,
        color=NAVY,
        bold=True,
        valign=MSO_ANCHOR.MIDDLE,
    )
    add_pill(
        slide,
        10.10,
        5.34,
        2.58,
        0.26,
        "OUTCOME: ₹132–₹264/MO (+ GST)",
        fill_color=TINT_EMERALD,
        text_color=EMERALD,
        font_size=8.2,
        line_color=RGBColor(0x6E, 0xE7, 0xB7),
    )

    steps = [
        (
            "1. SANCTION (AGE 18)",
            "₹12,00,000 Loan",
            "Father's ₹15L Retirement FD Pledged",
            TINT_CRIMSON,
            CRIMSON,
            CRIMSON,
            TEXT_DARK,
        ),
        (
            "2. STAGE 1 (MORATORIUM)",
            "₹12L Loan Shield",
            "0% Repaid in College + DigiLocker Cert",
            TINT_NAVY,
            NAVY,
            NAVY,
            TEXT_DARK,
        ),
        (
            "3. STAGE 2 (1ST SALARY ₹65k)",
            "1-Tap Conversion",
            "₹12L–₹24L Personal Level-Term Plan",
            TINT_EMERALD,
            EMERALD,
            EMERALD,
            TEXT_DARK,
        ),
        (
            "4. LIFELONG OUTCOME",
            "₹132–₹264 / mo",
            "+ GST • Zero Medicals • Till Age 52",
            EMERALD,
            EMERALD,
            WHITE,
            TINT_EMERALD_SOFT,
        ),
    ]

    sx = 0.68
    sw = 2.78
    for idx, (tag, headline, detail, bg_c, border_c, title_c, sub_c) in enumerate(steps):
        add_rect(
            slide,
            sx,
            5.72,
            sw,
            1.10,
            fill_color=bg_c,
            line_color=border_c,
            line_width=1.25,
            rounded=True,
            radius=0.08,
        )
        add_text_box(
            slide,
            sx + 0.14,
            5.80,
            sw - 0.28,
            0.22,
            text=tag,
            font_size=8,
            color=TINT_EMERALD_SOFT if idx == 3 else border_c,
            bold=True,
        )
        add_text_box(
            slide,
            sx + 0.14,
            6.05,
            sw - 0.28,
            0.34,
            text=headline,
            font_size=13.5,
            color=title_c,
            bold=True,
        )
        add_text_box(
            slide,
            sx + 0.14,
            6.44,
            sw - 0.28,
            0.30,
            text=detail,
            font_size=8.8,
            color=sub_c,
            bold=(idx == 3),
        )
        if idx < 3:
            add_chevron(slide, sx + sw + 0.06, 6.13, 0.16, 0.28, NAVY if idx == 0 else EMERALD)
        sx += sw + 0.28


def add_hyperlink_to_shape_and_text(shape, run, url):
    shape.click_action.hyperlink.address = url
    run.hyperlink.address = url


def draw_wireframe_preview(slide, x, y, w, h):
    # Mini browser frame inside the dark navy showcase card
    add_rect(
        slide,
        x,
        y,
        w,
        h,
        fill_color=CANVAS,
        line_color=RGBColor(0x47, 0x55, 0x69),
        line_width=0.75,
        rounded=True,
        radius=0.05,
    )
    # Mini browser header
    add_rect(slide, x, y, w, 0.30, fill_color=NAVY_DARK)
    add_text_box(
        slide,
        x + 0.12,
        y + 0.04,
        w - 0.24,
        0.22,
        text="● ● ●   Pitaji Ki Guarantee • Live React UI",
        font_size=7.5,
        color=WHITE,
        bold=True,
        valign=MSO_ANCHOR.MIDDLE,
    )

    # Mini Collateral Flip Row (Red Risk -> Green Shielded)
    col_w = (w - 0.34) / 2
    add_rect(
        slide,
        x + 0.12,
        y + 0.40,
        col_w,
        0.74,
        fill_color=CRIMSON,
        rounded=True,
        radius=0.08,
    )
    add_text_box(
        slide,
        x + 0.18,
        y + 0.45,
        col_w - 0.12,
        0.64,
        text="WITHOUT COVER\nAT RISK: ₹12L FD\nParent Liable",
        font_size=7.3,
        color=WHITE,
        bold=True,
        line_spacing=1.15,
    )

    add_rect(
        slide,
        x + 0.22 + col_w,
        y + 0.40,
        col_w,
        0.74,
        fill_color=EMERALD,
        rounded=True,
        radius=0.08,
    )
    add_text_box(
        slide,
        x + 0.28 + col_w,
        y + 0.45,
        col_w - 0.12,
        0.64,
        text="SHIELDED ON\n100% SHIELDED\nFD Untouched ✓",
        font_size=7.3,
        color=WHITE,
        bold=True,
        line_spacing=1.15,
    )

    # Mini DigiLocker Certificate Box
    add_rect(
        slide,
        x + 0.12,
        y + 1.24,
        w - 0.24,
        0.82,
        fill_color=WHITE,
        line_color=EMERALD,
        line_width=1.0,
        rounded=True,
        radius=0.06,
    )
    add_text_box(
        slide,
        x + 0.20,
        y + 1.28,
        w - 0.90,
        0.74,
        text="DigiLocker Guarantee Shield\nPolicy: SBIL-EDU-2026-00482 • ₹12,00,000\nDIGITALLY SIGNED • IRDAI COMPLIANT",
        font_size=7.2,
        color=NAVY,
        bold=True,
        line_spacing=1.22,
    )
    # Mini QR square
    add_rect(
        slide,
        x + w - 0.62,
        y + 1.42,
        0.42,
        0.42,
        fill_color=NAVY,
        line_color=BORDER,
        line_width=0.75,
        rounded=True,
        radius=0.05,
    )
    add_text_box(
        slide,
        x + w - 0.62,
        y + 1.42,
        0.42,
        0.42,
        text="QR",
        font_size=8,
        color=WHITE,
        bold=True,
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
    )

    # Mini Salary Conversion Engine Box
    add_rect(
        slide,
        x + 0.12,
        y + 2.16,
        w - 0.24,
        0.82,
        fill_color=TINT_EMERALD,
        line_color=EMERALD,
        line_width=1.0,
        rounded=True,
        radius=0.06,
    )
    add_text_box(
        slide,
        x + 0.20,
        y + 2.21,
        w - 0.40,
        0.72,
        text="SBI SMS: A/c XX4821 Credited Rs.65,000\n✓ Zero Medicals • ✓ Age-22 Locked Rate\n30-Yr Term Activated • ₹132/mo (+ GST)",
        font_size=7.3,
        color=NAVY,
        bold=True,
        line_spacing=1.22,
    )


def build_slide_2(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, CANVAS)

    add_header_and_footer(
        slide,
        title="Commercial Viability & Bancassurance Moat: ~₹0 CAC, 88%+ Persistency, High LTV",
        subtitle="Built exclusively for SBI's 40,000+ branch network, 3.1 Lakh agents, and YONO/DigiLocker rails",
        slide_num=2,
    )

    # ==========================================================================
    # ZONE 1 (Top KPI Row): 4 Boardroom Unit Economics Cards
    # ==========================================================================
    kpis = [
        (
            "~₹0",
            "Acquisition Cost (CAC)",
            "Embedded inside SBI's existing education loan sanction funnel—zero digital ad spend.",
            EMERALD,
            NAVY,
        ),
        (
            "0 Tests",
            "Medical Friction",
            "Pre-priced conversion capped at sanctioned loan eliminates blood/ECG drop-offs & anti-selection.",
            NAVY,
            NAVY,
        ),
        (
            "88%+",
            "Projected 13th-Mo Persistency",
            "Salary-day e-NACH auto-debit mandate on the graduate's primary SBI salary account.",
            EMERALD,
            EMERALD,
        ),
        (
            "₹41,818–₹83,635+",
            "30-Year Retail LTV",
            "Per ₹12L–₹24L policy (₹1,584–₹3,168/yr × 30 yrs × 88%), plus life-stage rider upsells.",
            NAVY,
            EMERALD,
        ),
    ]

    kx = 0.45
    kw = 2.93
    kgap = 0.237
    for idx, (metric, label, desc, bar_c, metric_c) in enumerate(kpis):
        card_bg = TINT_EMERALD if idx == 3 else WHITE
        border_c = EMERALD if idx == 3 else BORDER
        add_rect(
            slide,
            kx,
            1.22,
            kw,
            1.54,
            fill_color=card_bg,
            line_color=border_c,
            line_width=1.25 if idx == 3 else 1.0,
            rounded=True,
            radius=0.05,
        )
        add_rect(slide, kx, 1.22, kw, 0.065, fill_color=bar_c)
        add_text_box(
            slide,
            kx + 0.16,
            1.35,
            kw - 0.32,
            0.40,
            text=metric,
            font_size=18.5 if idx == 3 else 23,
            color=metric_c,
            bold=True,
            valign=MSO_ANCHOR.MIDDLE,
        )
        add_text_box(
            slide,
            kx + 0.16,
            1.78,
            kw - 0.32,
            0.24,
            text=label,
            font_size=10,
            color=NAVY,
            bold=True,
        )
        add_text_box(
            slide,
            kx + 0.16,
            2.04,
            kw - 0.32,
            0.64,
            text=desc,
            font_size=8.6,
            color=TEXT_MUTED,
            line_spacing=1.16,
        )
        kx += kw + kgap

    # ==========================================================================
    # ZONE 2 (Middle-Left): SBI Ecosystem Synergy & Actuarial Safeguards
    # ==========================================================================
    # Card 2A: Bancassurance & Agent Flywheel
    add_rect(
        slide,
        0.45,
        2.94,
        5.12,
        1.94,
        fill_color=WHITE,
        line_color=BORDER,
        line_width=1.0,
        rounded=True,
        radius=0.04,
    )
    add_rect(slide, 0.45, 2.94, 0.08, 1.94, fill_color=NAVY)
    add_pill(
        slide,
        0.68,
        3.08,
        2.45,
        0.24,
        "SBI GROUP ECOSYSTEM SYNERGY",
        fill_color=TINT_NAVY,
        text_color=NAVY,
        font_size=7.8,
        line_color=RULE,
    )
    add_text_box(
        slide,
        0.68,
        3.36,
        4.70,
        0.28,
        text="Bancassurance Distribution & 3.1L Agent Upsell Flywheel",
        font_size=12,
        color=NAVY,
        bold=True,
    )
    tb_eco = slide.shapes.add_textbox(
        Inches(0.68), Inches(3.68), Inches(4.70), Inches(1.12)
    )
    tf_eco = tb_eco.text_frame
    tf_eco.word_wrap = True
    tf_eco.margin_left = tf_eco.margin_right = tf_eco.margin_top = tf_eco.margin_bottom = 0
    add_rich_paragraph(
        tf_eco,
        [
            ("• 40,000+ SBI Branches: ", 9.3, NAVY, True, False),
            (
                "Hand the Guarantee Shield to parents at loan sanction—turning routine paperwork into an emotional family trust moment.",
                9.2,
                TEXT_DARK,
                False,
                False,
            ),
        ],
        first=True,
        space_after=6,
    )
    add_rich_paragraph(
        tf_eco,
        [
            ("• 3.1 Lakh SBI Life Agents: ", 9.3, EMERALD, True, False),
            (
                "Receive warm, pre-qualified post-graduation leads for marriage, critical illness, and whole-life (age 85/99) upgrades.",
                9.2,
                TEXT_DARK,
                False,
                False,
            ),
        ],
        space_after=0,
    )

    # Card 2B: Actuarial & IRDAI Safeguards
    add_rect(
        slide,
        0.45,
        5.04,
        5.12,
        1.94,
        fill_color=WHITE,
        line_color=BORDER,
        line_width=1.0,
        rounded=True,
        radius=0.04,
    )
    add_rect(slide, 0.45, 5.04, 0.08, 1.94, fill_color=EMERALD)
    add_pill(
        slide,
        0.68,
        5.18,
        2.55,
        0.24,
        "ACTUARIAL & IRDAI SAFEGUARDS",
        fill_color=TINT_EMERALD,
        text_color=EMERALD,
        font_size=7.8,
        line_color=RGBColor(0x6E, 0xE7, 0xB7),
    )
    add_text_box(
        slide,
        0.68,
        5.46,
        4.70,
        0.28,
        text="Anti-Selection Controls & Regulatory Readiness",
        font_size=12,
        color=NAVY,
        bold=True,
    )
    tb_act = slide.shapes.add_textbox(
        Inches(0.68), Inches(5.78), Inches(4.70), Inches(1.12)
    )
    tf_act = tb_act.text_frame
    tf_act.word_wrap = True
    tf_act.margin_left = tf_act.margin_right = tf_act.margin_top = tf_act.margin_bottom = 0
    add_rich_paragraph(
        tf_act,
        [
            ("• 1x Anti-Selection Cap: ", 9.3, NAVY, True, False),
            (
                "Guaranteed-issue conversion is strictly capped at sanctioned loan value (2x optional top-up remains priced cleanly).",
                9.1,
                TEXT_DARK,
                False,
                False,
            ),
        ],
        first=True,
        space_after=5,
    )
    add_rich_paragraph(
        tf_act,
        [
            ("• Continuous Cover & IRDAI Compliance: ", 9.3, EMERALD, True, False),
            (
                "Requires active Stage 1 group cover during college; built on IRDAI Reg. 111 master-policy, GST & 80C/10(10D) norms.",
                9.1,
                TEXT_DARK,
                False,
                False,
            ),
        ],
        space_after=0,
    )

    # ==========================================================================
    # ZONE 3 (Middle-Right Hero Box): Interactive Prototype & Video Links
    # ==========================================================================
    add_rect(
        slide,
        5.77,
        2.94,
        7.11,
        4.04,
        fill_color=NAVY,
        line_color=EMERALD,
        line_width=1.5,
        rounded=True,
        radius=0.04,
    )

    add_pill(
        slide,
        5.99,
        3.10,
        3.25,
        0.25,
        "INTERACTIVE PROTOTYPE & JURY DEMO VIDEO",
        fill_color=EMERALD,
        text_color=WHITE,
        font_size=7.8,
    )
    add_text_box(
        slide,
        5.99,
        3.40,
        6.68,
        0.28,
        text="Test the Working React App & Watch the 75-Second Walkthrough",
        font_size=12.5,
        color=WHITE,
        bold=True,
    )

    # Left Sub-column inside Hero Box: 2 Clickable Action Badges + 3-Step Judge Flow
    # Action Badge 1: Live Interactive Prototype
    badge1 = add_rect(
        slide,
        5.99,
        3.78,
        3.28,
        0.78,
        fill_color=TINT_EMERALD,
        line_color=EMERALD_BRIGHT,
        line_width=1.25,
        rounded=True,
        radius=0.08,
    )
    tf_b1 = badge1.text_frame
    tf_b1.word_wrap = True
    tf_b1.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf_b1.margin_left = Inches(0.14)
    tf_b1.margin_right = Inches(0.12)
    tf_b1.margin_top = Inches(0.06)
    tf_b1.margin_bottom = Inches(0.06)
    p1a = tf_b1.paragraphs[0]
    p1a.alignment = PP_ALIGN.LEFT
    p1a.space_after = Pt(2)
    r1a = p1a.add_run()
    r1a.text = "▶ LIVE INTERACTIVE PROTOTYPE"
    r1a.font.name = FONT_FAMILY
    r1a.font.size = Pt(9.2)
    r1a.font.bold = True
    r1a.font.color.rgb = EMERALD

    p1b = tf_b1.add_paragraph()
    p1b.alignment = PP_ALIGN.LEFT
    p1b.space_after = Pt(1)
    r1b = p1b.add_run()
    r1b.text = PROTOTYPE_URL
    r1b.font.name = FONT_FAMILY
    r1b.font.size = Pt(8.8)
    r1b.font.bold = True
    r1b.font.underline = True
    r1b.font.color.rgb = NAVY
    add_hyperlink_to_shape_and_text(badge1, r1b, PROTOTYPE_URL)

    p1c = tf_b1.add_paragraph()
    p1c.alignment = PP_ALIGN.LEFT
    r1c = p1c.add_run()
    r1c.text = "Local fallback: http://localhost:5173/"
    r1c.font.name = FONT_FAMILY
    r1c.font.size = Pt(7.5)
    r1c.font.color.rgb = TEXT_MUTED

    # Action Badge 2: 75-Second Jury Video Walkthrough
    badge2 = add_rect(
        slide,
        5.99,
        4.66,
        3.28,
        0.78,
        fill_color=WHITE,
        line_color=BORDER,
        line_width=1.0,
        rounded=True,
        radius=0.08,
    )
    tf_b2 = badge2.text_frame
    tf_b2.word_wrap = True
    tf_b2.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf_b2.margin_left = Inches(0.14)
    tf_b2.margin_right = Inches(0.12)
    tf_b2.margin_top = Inches(0.06)
    tf_b2.margin_bottom = Inches(0.06)
    p2a = tf_b2.paragraphs[0]
    p2a.alignment = PP_ALIGN.LEFT
    p2a.space_after = Pt(2)
    r2a = p2a.add_run()
    r2a.text = "▶ 75-SECOND JURY VIDEO WALKTHROUGH"
    r2a.font.name = FONT_FAMILY
    r2a.font.size = Pt(9.0)
    r2a.font.bold = True
    r2a.font.color.rgb = NAVY

    p2b = tf_b2.add_paragraph()
    p2b.alignment = PP_ALIGN.LEFT
    p2b.space_after = Pt(1)
    r2b = p2b.add_run()
    r2b.text = VIDEO_URL
    r2b.font.name = FONT_FAMILY
    r2b.font.size = Pt(8.6)
    r2b.font.bold = True
    r2b.font.underline = True
    r2b.font.color.rgb = EMERALD
    add_hyperlink_to_shape_and_text(badge2, r2b, VIDEO_URL)

    p2c = tf_b2.add_paragraph()
    p2c.alignment = PP_ALIGN.LEFT
    r2c = p2c.add_run()
    r2c.text = "Sample link • Clickable in PPTX & PDF"
    r2c.font.name = FONT_FAMILY
    r2c.font.size = Pt(7.5)
    r2c.font.color.rgb = TEXT_LIGHT

    # 3-Step Judge Test Flow Card
    add_rect(
        slide,
        5.99,
        5.54,
        3.28,
        1.28,
        fill_color=NAVY_CARD,
        line_color=RGBColor(0x3B, 0x59, 0x98),
        line_width=0.75,
        rounded=True,
        radius=0.06,
    )
    add_text_box(
        slide,
        6.12,
        5.60,
        3.02,
        0.22,
        text="3-STEP JURY TEST FLOW",
        font_size=8.2,
        color=EMERALD_BRIGHT,
        bold=True,
    )
    add_text_box(
        slide,
        6.12,
        5.84,
        3.02,
        0.92,
        text=(
            "(1) Toggle Without Cover vs. Pitaji Ki Guarantee to see Pitaji's FD flip Red → Green Shielded\n"
            "(2) Send WhatsApp / DigiLocker Shield Certificate\n"
            "(3) Click Simulate First Salary Credit for 1-tap zero-medical conversion"
        ),
        font_size=8.0,
        color=WHITE,
        line_spacing=1.18,
    )

    # Right Sub-column inside Hero Box: Screenshot if available, else Vector Wireframe
    if PREVIEW_IMG_PATH.exists():
        slide.shapes.add_picture(
            str(PREVIEW_IMG_PATH),
            Inches(9.42),
            Inches(3.78),
            width=Inches(3.26),
            height=Inches(3.04),
        )
    else:
        draw_wireframe_preview(slide, 9.42, 3.78, 3.26, 3.04)


def export_pdf_via_powerpoint(pptx_path: Path, pdf_path: Path):
    ps_script = f"""
$ErrorActionPreference = 'Stop'
$ppt = New-Object -ComObject PowerPoint.Application
$pres = $null
try {{
    $pres = $ppt.Presentations.Open('{str(pptx_path)}', $true, $false, $false)
    # 32 = ppSaveAsPDF
    $pres.SaveAs('{str(pdf_path)}', 32)
}} finally {{
    if ($pres -ne $null) {{ $pres.Close() }}
    $ppt.Quit()
}}
"""
    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", ps_script],
        capture_output=True,
        text=True,
        check=True,
    )
    return result


def render_pdf_previews_and_verify_links(pdf_path: Path):
    pdf_doc = pdfium.PdfDocument(str(pdf_path))
    reader = PdfReader(str(pdf_path))
    print(f"PDF Pages: {len(pdf_doc)}")

    for i in range(len(pdf_doc)):
        page = pdf_doc[i]
        bitmap = page.render(scale=200 / 72)
        pil_image = bitmap.to_pil()
        png_path = OUTPUT_DIR / f"slide_{i + 1}_preview.png"
        pil_image.save(str(png_path))

        r_page = reader.pages[i]
        box = r_page.mediabox
        w_in = float(box.width) / 72.0
        h_in = float(box.height) / 72.0
        uris = []
        for annot in r_page.get("/Annots", []):
            obj = annot.get_object()
            if obj.get("/Subtype") == "/Link":
                action = obj.get("/A")
                if action and action.get("/URI"):
                    uris.append(str(action.get("/URI")))
        print(
            f"Slide {i + 1} -> {png_path.name} ({pil_image.width}x{pil_image.height}, "
            f"{w_in:.3f}\"x{h_in:.3f}\") | PDF Links: {uris}"
        )
    pdf_doc.close()


def main():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.500)

    build_slide_1(prs)
    build_slide_2(prs)

    prs.save(str(PPTX_PATH))
    print(f"Saved PPTX: {PPTX_PATH}")

    export_pdf_via_powerpoint(PPTX_PATH, PDF_PATH)
    print(f"Saved PDF:  {PDF_PATH}")

    render_pdf_previews_and_verify_links(PDF_PATH)


if __name__ == "__main__":
    main()
