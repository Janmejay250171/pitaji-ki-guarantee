import shutil
import subprocess
from pathlib import Path

import numpy as np
import pypdfium2 as pdfium
from PIL import Image
from pypdf import PdfReader
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT_DIR = Path(__file__).resolve().parent
SRC_PPTX = ROOT_DIR / "AIT Pune_Aapka Jeevan Sathi.pptx"
ALT_PPTX = ROOT_DIR / "AIT_Pune_Aapka Jeevan Sathi.pptx"
OUT_PDF = ROOT_DIR / "AIT Pune_Aapka Jeevan Sathi.pdf"
CREST_PNG = ROOT_DIR / "public" / "pitaji-shield-crest.png"
WM_PNG = ROOT_DIR / "_crest_watermark.png"

GOLD = RGBColor(0xF6, 0xD3, 0x65)
SLATE_SUB = RGBColor(0xCB, 0xD5, 0xE1)

PROTOTYPE_URL = "https://pitaji-ki-guarantee.onrender.com/"
VIDEO_URL = "https://drive.google.com/file/d/1kuovMUPJujo6Z-6gGXLWtUby8VVJ4iZ9/view?usp=sharing"


def find_shape(slide, name):
    for sh in slide.shapes:
        if sh.name == name:
            return sh
    return None


def make_watermark_png():
    crest = Image.open(CREST_PNG).convert("RGBA")
    arr = np.array(crest, dtype=np.float32)
    arr[:, :, 3] = arr[:, :, 3] * 0.075  # Subtle ~4-5% perceived watermark on dark navy
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA").save(WM_PNG)


def add_header_brand_lockup(slide, title_font_pt):
    # Narrow the main action title slightly so it never collides with top-right lockup
    title_shape = slide.shapes[0]
    title_shape.width = Inches(10.15)
    for p in title_shape.text_frame.paragraphs:
        for r in p.runs:
            r.font.size = Pt(title_font_pt)

    # Stacked label on top-right
    tb = slide.shapes.add_textbox(
        Inches(10.65), Inches(0.20), Inches(1.66), Inches(0.52)
    )
    tb.name = "Header Brand Label"
    tf = tb.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.RIGHT
    p1.space_after = Pt(1)
    r1 = p1.add_run()
    r1.text = "PITAJI KI GUARANTEE"
    r1.font.name = "Calibri"
    r1.font.size = Pt(9.5)
    r1.font.bold = True
    r1.font.color.rgb = GOLD

    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.RIGHT
    r2 = p2.add_run()
    r2.text = "SBI Life IdeationX 3.0"
    r2.font.name = "Calibri"
    r2.font.size = Pt(8.2)
    r2.font.bold = False
    r2.font.color.rgb = SLATE_SUB

    # Cleaned Shield Crest (0.55" x 0.65" proportional)
    pic = slide.shapes.add_picture(
        str(CREST_PNG), Inches(12.38), Inches(0.14), width=Inches(0.55), height=Inches(0.65)
    )
    pic.name = "Header Shield Crest"


def apply_brand_placements():
    make_watermark_png()
    prs = Presentation(str(SRC_PPTX))

    # Remove previously added lockup/crests if re-run
    for slide in prs.slides:
        for nm in [
            "Header Brand Label",
            "Header Shield Crest",
            "Connector Shield Crest",
            "DigiLocker Seal Crest",
            "Slide 2 Crest Watermark",
        ]:
            sh = find_shape(slide, nm)
            if sh is not None:
                sh._element.getparent().remove(sh._element)

    # 1. Top-Right Header Brand Lockup on both Slide 1 & Slide 2
    s1 = prs.slides[0]
    s2 = prs.slides[1]
    add_header_brand_lockup(s1, title_font_pt=17.5)
    add_header_brand_lockup(s2, title_font_pt=18.5)

    # 2. Slide 1: Center Connector Emblem inside Stage 1 -> Stage 2 Trigger Pill
    pill_bg = find_shape(s1, "Auto-trigger badge")
    pill_txt = find_shape(s1, "Auto-trigger text")
    if pill_bg and pill_txt:
        pill_bg.top = Inches(3.06)
        pill_bg.height = Inches(0.42)
        crest_c = s1.shapes.add_picture(
            str(CREST_PNG), Inches(6.62), Inches(3.07), width=Inches(0.35), height=Inches(0.41)
        )
        crest_c.name = "Connector Shield Crest"

        pill_txt.left = Inches(7.04)
        pill_txt.top = Inches(3.06)
        pill_txt.width = Inches(5.22)
        pill_txt.height = Inches(0.42)
        tf = pill_txt.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        if p.runs:
            p.runs[0].text = "FIRST SALARY DAY: Group Shield Converts to 30-Yr Retail Term"
            p.runs[0].font.size = Pt(10.0)
            p.runs[0].font.bold = True

    # 3. Slide 2: Mini Crest Seal inside DigiLocker Certificate Card + Subtle Watermark
    seal = s2.shapes.add_picture(
        str(CREST_PNG), Inches(4.11), Inches(5.88), width=Inches(0.28), height=Inches(0.33)
    )
    seal.name = "DigiLocker Seal Crest"

    wm = s2.shapes.add_picture(
        str(WM_PNG), Inches(11.92), Inches(4.56), width=Inches(0.88), height=Inches(1.05)
    )
    wm.name = "Slide 2 Crest Watermark"

    prs.save(str(SRC_PPTX))
    try:
        shutil.copy2(SRC_PPTX, ALT_PPTX)
        print(f"Updated PPTX: {SRC_PPTX.name} & {ALT_PPTX.name}")
    except PermissionError:
        print(f"Updated PPTX: {SRC_PPTX.name} (skipped {ALT_PPTX.name} while open in PowerPoint)")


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
        print(f"Slide {i + 1} -> {out_png.name} ({img.width}x{img.height}) | Links: {set(uris)}")
    pdf_doc.close()

    if WM_PNG.exists():
        WM_PNG.unlink()


if __name__ == "__main__":
    apply_brand_placements()
    export_and_verify()
