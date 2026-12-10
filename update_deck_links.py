import shutil
import subprocess
from pathlib import Path

import pypdfium2 as pdfium
from pypdf import PdfReader
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT_DIR = Path(__file__).resolve().parent
SRC_PPTX = ROOT_DIR / "AIT_Pune_Aapka Jeevan Sathi.pptx"
ALT_PPTX = ROOT_DIR / "AIT Pune_Aapka Jeevan Sathi.pptx"
OUT_PDF = ROOT_DIR / "AIT Pune_Aapka Jeevan Sathi.pdf"

PROTOTYPE_URL = "https://pitaji-ki-guarantee.onrender.com/"
VIDEO_URL = "https://drive.google.com/file/d/1kuovMUPJujo6Z-6gGXLWtUby8VVJ4iZ9/view?usp=sharing"

NAVY = RGBColor(0x14, 0x28, 0x50)
EMERALD = RGBColor(0x1B, 0x7A, 0x56)
EMERALD_BORDER = RGBColor(0x34, 0xD3, 0x99)
TINT_EMERALD = RGBColor(0xEC, 0xFD, 0xF5)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BORDER_SLATE = RGBColor(0xCB, 0xD5, 0xE1)


def find_shape(slide, name):
    for sh in slide.shapes:
        if sh.name == name:
            return sh
    return None


def remove_shape(sh):
    if sh is not None:
        sh._element.getparent().remove(sh._element)


def configure_button_text(
    tb_shape, label, url, label_color, url_font_pt, y_in, h_in, url_font_name="Calibri"
):
    tb_shape.left = Inches(7.10)
    tb_shape.top = Inches(y_in)
    tb_shape.width = Inches(5.60)
    tb_shape.height = Inches(h_in)
    tb_shape.fill.background()
    tb_shape.line.fill.background()
    tb_shape.click_action.hyperlink.address = url

    tf = tb_shape.text_frame
    tf.clear()
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.01)
    tf.margin_bottom = Inches(0.01)

    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.LEFT
    p1.space_after = Pt(1)
    r1 = p1.add_run()
    r1.text = label
    r1.font.name = "Calibri"
    r1.font.size = Pt(8.5)
    r1.font.bold = True
    r1.font.color.rgb = label_color

    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.LEFT
    p2.space_after = Pt(0)
    r2 = p2.add_run()
    r2.text = url
    r2.font.name = url_font_name
    r2.font.size = Pt(url_font_pt)
    r2.font.bold = True
    r2.font.underline = True
    r2.font.color.rgb = NAVY
    r2.hyperlink.address = url


def update_deck():
    prs = Presentation(str(SRC_PPTX))
    slide2 = prs.slides[1]

    # 1. Remove the two solid black square/picture link overlays
    remove_shape(find_shape(slide2, "Button 1 link"))
    remove_shape(find_shape(slide2, "Button 2 link"))

    # 2. Shift 3-Step Jury Test Guide slightly up to give clean stacked button space
    guide_title = find_shape(slide2, "Guide title")
    if guide_title:
        guide_title.top = Inches(4.56)
        guide_title.height = Inches(0.24)

    step_tops = {1: 4.85, 2: 5.19, 3: 5.53}
    for i, top_in in step_tops.items():
        for prefix in ("Step badge", "Step number", "Step text"):
            sh = find_shape(slide2, f"{prefix} {i}")
            if sh:
                sh.top = Inches(top_in)
                sh.height = Inches(0.28)

    # 3. Update Button 1 (Live Prototype) — full right-column width, crisp contrast
    btn1_bg = find_shape(slide2, "Button live prototype")
    btn1_bg.left = Inches(7.00)
    btn1_bg.top = Inches(5.90)
    btn1_bg.width = Inches(5.78)
    btn1_bg.height = Inches(0.47)
    btn1_bg.shadow.inherit = False
    if btn1_bg.adjustments:
        btn1_bg.adjustments[0] = 0.14
    btn1_bg.fill.solid()
    btn1_bg.fill.fore_color.rgb = TINT_EMERALD
    btn1_bg.line.color.rgb = EMERALD_BORDER
    btn1_bg.line.width = Pt(1.25)
    btn1_bg.click_action.hyperlink.address = PROTOTYPE_URL

    btn1_txt = find_shape(slide2, "Button 1 text")
    configure_button_text(
        btn1_txt,
        label="LIVE PROTOTYPE:",
        url=PROTOTYPE_URL,
        label_color=EMERALD,
        url_font_pt=10.0,
        y_in=5.90,
        h_in=0.47,
    )

    # 4. Update Button 2 (75s Video Walkthrough) — full right-column width, crisp 9.5pt single-line URL
    btn2_bg = find_shape(slide2, "Button video")
    btn2_bg.left = Inches(7.00)
    btn2_bg.top = Inches(6.43)
    btn2_bg.width = Inches(5.78)
    btn2_bg.height = Inches(0.47)
    btn2_bg.shadow.inherit = False
    if btn2_bg.adjustments:
        btn2_bg.adjustments[0] = 0.14
    btn2_bg.fill.solid()
    btn2_bg.fill.fore_color.rgb = WHITE
    btn2_bg.line.color.rgb = BORDER_SLATE
    btn2_bg.line.width = Pt(1.0)
    btn2_bg.click_action.hyperlink.address = VIDEO_URL

    btn2_txt = find_shape(slide2, "Button 2 text")
    configure_button_text(
        btn2_txt,
        label="75s VIDEO WALKTHROUGH:",
        url=VIDEO_URL,
        label_color=NAVY,
        url_font_pt=9.5,
        y_in=6.43,
        h_in=0.47,
    )

    prs.save(str(SRC_PPTX))
    shutil.copy2(SRC_PPTX, ALT_PPTX)
    print(f"Saved updated PPTX: {SRC_PPTX.name} & {ALT_PPTX.name}")


def export_and_verify():
    ps_script = f"""
$ErrorActionPreference = 'Stop'
$ppt = New-Object -ComObject PowerPoint.Application
$pres = $null
try {{
    $pres = $ppt.Presentations.Open('{str(SRC_PPTX)}', $true, $false, $false)
    $pres.SaveAs('{str(OUT_PDF)}', 32)
}} finally {{
    if ($pres -ne $null) {{ $pres.Close() }}
    $ppt.Quit()
}}
"""
    subprocess.run(["powershell", "-NoProfile", "-Command", ps_script], check=True)
    print(f"Exported PDF: {OUT_PDF.name}")

    pdf_doc = pdfium.PdfDocument(str(OUT_PDF))
    reader = PdfReader(str(OUT_PDF))
    for i in range(len(pdf_doc)):
        img = pdf_doc[i].render(scale=200 / 72).to_pil()
        out_png = ROOT_DIR / f"slide_{i + 1}_preview.png"
        img.save(str(out_png))

        uris = []
        for annot in reader.pages[i].get("/Annots", []):
            obj = annot.get_object()
            if obj.get("/Subtype") == "/Link" and obj.get("/A") and obj["/A"].get("/URI"):
                uris.append(str(obj["/A"]["/URI"]))
        print(f"Slide {i + 1} -> {out_png.name} ({img.width}x{img.height}) | Links: {uris}")
    pdf_doc.close()


if __name__ == "__main__":
    update_deck()
    export_and_verify()
