"""Generate realistic files a user can upload to PolicyForge:

  - Two company-styled PDFs (a payer "medical coverage policy" and its update).
  - Two clumsy scanned images (rotated, noisy, blurry, uneven lighting) to show
    OCR working on messy real-world documents.

Output: PolicyForge/sample_uploads/
Run from the repo root:  python scripts/build_upload_samples.py
"""
from pathlib import Path

import fitz  # PyMuPDF
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "sample_uploads"
OUT.mkdir(parents=True, exist_ok=True)

TEAL = (0.04, 0.30, 0.36)
GRAY = (0.4, 0.4, 0.4)
DARK = (0.10, 0.10, 0.12)

BODY_V1 = """1. Purpose
This policy describes the coverage criteria for screening colonoscopy for the early
detection of colorectal cancer in asymptomatic members.

2. Covered Procedure Codes
This policy applies to screening colonoscopy billed under CPT 45378 and HCPCS G0121.

3. Coverage Criteria
3.1 Average-risk members
Screening colonoscopy is covered for average-risk members who are 50 years of age and
older, once every 120 months (10 years).

3.2 High-risk members
For members at high risk of colorectal cancer, screening colonoscopy is covered once
every 24 months.

4. Limitations and Exclusions
Screening colonoscopy is not covered if a screening colonoscopy was already performed
within the applicable interval described above.

5. References
USPSTF Colorectal Cancer Screening Recommendation; CMS National Coverage Determination 210.3.
"""

BODY_V2 = BODY_V1.replace("50 years of age and\nolder", "45 years of age and\nolder")


def company_pdf(path: Path, version: str, effective: str, body: str, change_note: str = "") -> None:
    doc = fitz.open()
    page = doc.new_page()
    w = page.rect.width

    page.draw_rect(fitz.Rect(0, 0, w, 72), color=TEAL, fill=TEAL)
    page.insert_text((40, 34), "SUMMIT HEALTH PLAN", fontsize=18, fontname="hebo", color=(1, 1, 1))
    page.insert_text((40, 56), "Medical Coverage Policy", fontsize=11, fontname="helv", color=(0.9, 0.95, 0.95))

    y = 104
    page.insert_text((40, y), "Screening Colonoscopy for Colorectal Cancer", fontsize=15,
                     fontname="hebo", color=DARK)
    y += 20
    page.insert_text((40, y), f"Policy Number: CP-GI-014    Version: {version}    Effective: {effective}",
                     fontsize=9, fontname="helv", color=GRAY)
    y += 12
    page.draw_line((40, y), (w - 40, y), color=(0.8, 0.8, 0.8), width=1)

    page.insert_textbox(fitz.Rect(40, y + 14, w - 40, 740), body, fontsize=10.5,
                        fontname="helv", color=DARK, align=0)

    if change_note:
        page.insert_textbox(fitz.Rect(40, 744, w - 40, 778), change_note, fontsize=9,
                            fontname="hebo", color=TEAL)

    page.draw_line((40, 792), (w - 40, 792), color=(0.8, 0.8, 0.8), width=1)
    page.insert_text((40, 806), "Confidential and Proprietary - Summit Health Plan",
                     fontsize=8, fontname="helv", color=GRAY)
    page.insert_text((w - 92, 806), "Page 1 of 1", fontsize=8, fontname="helv", color=GRAY)
    doc.save(path)
    doc.close()


def _font(size: int):
    for name in ("arial.ttf", "DejaVuSans.ttf", "Verdana.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def render_text_image(text: str, width: int = 1000) -> Image.Image:
    font = _font(20)
    margin, line_h = 55, 28
    lines = text.splitlines()
    height = margin * 2 + line_h * (len(lines) + 1)
    img = Image.new("RGB", (width, height), (252, 250, 245))
    draw = ImageDraw.Draw(img)
    y = margin
    for line in lines:
        draw.text((margin, y), line, fill=(15, 15, 15), font=font)
        y += line_h
    return img


def degrade(img: Image.Image, rotate: float, noise: float, blur: float, seed: int,
            stain: bool = False) -> Image.Image:
    img = img.rotate(rotate, expand=True, fillcolor=(245, 243, 238))
    if stain:
        overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(overlay)
        cx, cy = int(img.size[0] * 0.7), int(img.size[1] * 0.35)
        d.ellipse([cx - 90, cy - 60, cx + 90, cy + 60], fill=(120, 90, 60, 55))
        img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    if blur:
        img = img.filter(ImageFilter.GaussianBlur(blur))
    arr = np.array(img).astype(np.int16)
    rng = np.random.default_rng(seed)
    arr += rng.normal(0, noise, arr.shape).astype(np.int16)
    h, w = arr.shape[:2]
    gradient = np.linspace(0.82, 1.08, w).reshape(1, w, 1)  # uneven lighting
    arr = np.clip(arr * gradient, 0, 255).astype(np.uint8)
    return Image.fromarray(arr)


def main() -> None:
    company_pdf(OUT / "summit_colonoscopy_v1.pdf", "1.0", "2018-01-01", BODY_V1)
    company_pdf(OUT / "summit_colonoscopy_v2.pdf", "2.0", "2022-01-01", BODY_V2,
                change_note="Revision 2.0: average-risk start age lowered from 50 to 45 "
                            "per the 2021 USPSTF recommendation.")

    base = render_text_image(BODY_V1)
    degrade(base, rotate=3.2, noise=15, blur=0.7, seed=1).save(OUT / "clumsy_scan_1.jpg", quality=58)
    degrade(base, rotate=-4.0, noise=24, blur=1.1, seed=2, stain=True).save(OUT / "clumsy_scan_2.png")

    (OUT / "README.md").write_text(
        "# Sample files to upload\n\n"
        "Use these with the **Upload your own** option in the app.\n\n"
        "- `summit_colonoscopy_v1.pdf` - a realistic payer policy (original)\n"
        "- `summit_colonoscopy_v2.pdf` - the updated version (start age 50 -> 45)\n"
        "- `clumsy_scan_1.jpg`, `clumsy_scan_2.png` - messy scanned images to test OCR\n",
        encoding="utf-8",
    )
    print(f"Wrote sample uploads to {OUT}")


if __name__ == "__main__":
    main()
