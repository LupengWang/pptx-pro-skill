#!/usr/bin/env python3
"""
PPTX-Pro Slide Renderer & Contact Sheet Generator.

Converts a .pptx presentation to PDF via LibreOffice headless and renders
each slide to PNG via Poppler's pdftoppm, plus an optional tiled contact sheet
so multimodal Agents can visually inspect deck rhythm and individual slide craft.

Usage:
    python3 scripts/render_slides.py deck.pptx --out-dir ./qa_renders --contact-sheet
"""

from __future__ import annotations

import argparse
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import List

from PIL import Image, ImageDraw, ImageFont


def _find_binary(candidates: List[str]) -> str:
    for name in candidates:
        path = shutil.which(name)
        if path:
            return path
    raise RuntimeError(f"Required binary not found (tried: {', '.join(candidates)}).")


def build_contact_sheet(png_paths: List[Path], out_path: Path, cols: int = 2, thumb_w: int = 640) -> Path:
    if not png_paths:
        raise ValueError("No rendered slide PNGs to assemble.")

    thumbs: List[Image.Image] = []
    for p in png_paths:
        im = Image.open(p).convert("RGB")
        ratio = thumb_w / float(im.width)
        th = int(round(im.height * ratio))
        thumbs.append(im.resize((thumb_w, th), Image.Resampling.LANCZOS))

    thumb_h = max(t.height for t in thumbs)
    rows = math.ceil(len(thumbs) / float(cols))
    pad = 24
    label_h = 26
    sheet_w = cols * thumb_w + (cols + 1) * pad
    sheet_h = rows * (thumb_h + label_h) + (rows + 1) * pad

    sheet = Image.new("RGB", (sheet_w, sheet_h), (240, 242, 245))
    draw = ImageDraw.Draw(sheet)

    for idx, im in enumerate(thumbs):
        r = idx // cols
        c = idx % cols
        x = pad + c * (thumb_w + pad)
        y = pad + r * (thumb_h + label_h + pad)
        draw.rectangle([x - 1, y - 1, x + im.width, y + im.height], outline=(190, 196, 205), width=1)
        sheet.paste(im, (x, y))
        draw.text((x + 4, y + im.height + 5), f"Slide {idx + 1:02d} ({png_paths[idx].name})", fill=(40, 48, 60))

    sheet.save(str(out_path))
    return out_path


def render_pptx(
    pptx_path: Path,
    out_dir: Path,
    dpi: int = 150,
    contact_sheet: bool = True,
    cols: int = 2,
) -> List[Path]:
    soffice = _find_binary(["soffice", "libreoffice"])
    pdftoppm = _find_binary(["pdftoppm"])

    out_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        # Use isolated LibreOffice user profile to avoid lock conflicts in parallel runs
        profile_uri = (tmp / "lo_profile").as_uri()
        cmd_pdf = [
            soffice,
            f"-env:UserInstallation={profile_uri}",
            "--headless",
            "--convert-to",
            "pdf",
            "--outdir",
            str(tmp),
            str(pptx_path.resolve()),
        ]
        res = subprocess.run(cmd_pdf, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"LibreOffice PDF export failed:\n{res.stderr}\n{res.stdout}")

        pdf_candidates = list(tmp.glob("*.pdf"))
        if not pdf_candidates:
            raise RuntimeError("LibreOffice completed but no PDF was generated.")
        pdf_path = pdf_candidates[0]

        prefix = tmp / "slide"
        cmd_png = [pdftoppm, "-png", "-r", str(dpi), str(pdf_path), str(prefix)]
        res2 = subprocess.run(cmd_png, capture_output=True, text=True)
        if res2.returncode != 0:
            raise RuntimeError(f"pdftoppm rendering failed:\n{res2.stderr}")

        raw_pngs = sorted(tmp.glob("slide-*.png"), key=lambda p: int(p.stem.split("-")[-1]))
        final_pngs: List[Path] = []
        for idx, src in enumerate(raw_pngs, start=1):
            dst = out_dir / f"slide-{idx:02d}.png"
            shutil.copy2(src, dst)
            final_pngs.append(dst)

    if contact_sheet and final_pngs:
        build_contact_sheet(final_pngs, out_dir / "contact_sheet.png", cols=cols)

    return final_pngs


def main() -> int:
    parser = argparse.ArgumentParser(description="Render .pptx slides to PNGs and an optional contact sheet.")
    parser.add_argument("pptx", help="Path to the .pptx file")
    parser.add_argument("--out-dir", default="./qa_renders", help="Output directory for PNG images")
    parser.add_argument("--dpi", type=int, default=150, help="Rendering resolution (default 150)")
    parser.add_argument("--contact-sheet", action="store_true", help="Also generate contact_sheet.png")
    parser.add_argument("--cols", type=int, default=2, help="Columns in contact sheet")
    args = parser.parse_args()

    pngs = render_pptx(Path(args.pptx), Path(args.out_dir), dpi=args.dpi, contact_sheet=args.contact_sheet, cols=args.cols)
    print(f"Rendered {len(pngs)} slide(s) to {Path(args.out_dir).resolve()}:")
    for p in pngs:
        print(f"  - {p}")
    if args.contact_sheet:
        print(f"  - {Path(args.out_dir) / 'contact_sheet.png'} (overview grid)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
