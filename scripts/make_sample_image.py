"""Render the v1 policy text to a PNG so the demo can exercise the vision/OCR path
(reading a 'scanned' policy through a multimodal model).

Output: backend/sample_data/policy_scan.png
Run:    python scripts/make_sample_image.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "backend" / "sample_data" / "policy_v1.txt"
OUT = ROOT / "backend" / "sample_data" / "policy_scan.png"


def load_font(size: int):
    for name in ("arial.ttf", "DejaVuSans.ttf", "Verdana.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def main() -> None:
    text = SRC.read_text(encoding="utf-8")
    font = load_font(20)
    margin, line_h, width = 60, 30, 1000
    lines = text.splitlines()
    height = margin * 2 + line_h * (len(lines) + 1)

    img = Image.new("RGB", (width, height), (247, 245, 240))  # off-white "paper"
    draw = ImageDraw.Draw(img)
    y = margin
    for line in lines:
        draw.text((margin, y), line, fill=(20, 20, 20), font=font)
        y += line_h

    # A slight skew makes it look scanned without hurting legibility.
    img = img.rotate(0.4, expand=True, fillcolor=(247, 245, 240))
    img.save(OUT)
    print(f"Wrote {OUT} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
