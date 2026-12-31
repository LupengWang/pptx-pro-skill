#!/usr/bin/env python3
"""
PPTX-Pro Template Style Extractor.

Reverse-engineers an existing corporate .pptx template or reference deck into
a reusable PPTX-Pro StyleToken JSON (extracting slide dimensions, theme color
scheme, dominant shape/text colors, Latin & CJK East Asian fonts).

Usage:
    python3 scripts/extract_style.py corporate_template.pptx -o custom_style.json
"""

from __future__ import annotations

import argparse
import json
import sys
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional
import xml.etree.ElementTree as ET

from pptx import Presentation
from pptx.oxml.ns import qn

from deck_engine import blend_hex, is_dark_color, load_style

EMU_PER_INCH = 914400.0
NS_A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"


def _extract_theme_colors(pptx_path: Path) -> Dict[str, str]:
    colors: Dict[str, str] = {}
    with zipfile.ZipFile(pptx_path, "r") as zf:
        theme_files = [n for n in zf.namelist() if n.startswith("ppt/theme/theme") and n.endswith(".xml")]
        if not theme_files:
            return colors
        root = ET.fromstring(zf.read(theme_files[0]))
        clr_scheme = root.find(f".//{NS_A}clrScheme")
        if clr_scheme is None:
            return colors
        for child in clr_scheme:
            tag = child.tag.replace(NS_A, "")
            srgb = child.find(f"{NS_A}srgbClr")
            sys_clr = child.find(f"{NS_A}sysClr")
            if srgb is not None and srgb.attrib.get("val"):
                colors[tag] = "#" + srgb.attrib["val"].upper()
            elif sys_clr is not None and sys_clr.attrib.get("lastClr"):
                colors[tag] = "#" + sys_clr.attrib["lastClr"].upper()
    return colors


def _saturation(hex_color: str) -> float:
    h = hex_color.strip().lstrip("#")
    if len(h) != 6:
        return 0.0
    r, g, b = [int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
    hi, lo = max(r, g, b), min(r, g, b)
    return 0.0 if hi == 0 else (hi - lo) / hi


def extract_style_from_pptx(pptx_path: Path, name: Optional[str] = None) -> Dict[str, Any]:
    prs = Presentation(str(pptx_path))
    theme = _extract_theme_colors(pptx_path)

    latin_fonts: Counter[str] = Counter()
    cjk_fonts: Counter[str] = Counter()
    brand_colors: Counter[str] = Counter()
    bg_colors: List[str] = []

    for s_idx, slide in enumerate(prs.slides):
        try:
            if slide.background.fill.type is not None and slide.background.fill.fore_color and slide.background.fill.fore_color.rgb:
                bg_hex = "#" + str(slide.background.fill.fore_color.rgb).upper()
                bg_colors.append(bg_hex)
                if _saturation(bg_hex) > 0.22:
                    brand_colors[bg_hex] += 4
        except Exception:
            pass
        for shape in slide.shapes:
            try:
                if shape.fill.type is not None and shape.fill.fore_color and shape.fill.fore_color.rgb:
                    fc = "#" + str(shape.fill.fore_color.rgb).upper()
                    if _saturation(fc) > 0.22:
                        brand_colors[fc] += 2
            except Exception:
                pass
            if shape.has_table:
                for cell in shape.table.rows[0].cells:
                    try:
                        if cell.fill.type is not None and cell.fill.fore_color and cell.fill.fore_color.rgb:
                            tc = "#" + str(cell.fill.fore_color.rgb).upper()
                            if _saturation(tc) > 0.22:
                                brand_colors[tc] += 3
                    except Exception:
                        pass
            if shape.has_text_frame:
                for p in shape.text_frame.paragraphs:
                    for r in p.runs:
                        if not r.text.strip():
                            continue
                        if r.font.name:
                            latin_fonts[r.font.name] += len(r.text)
                        rPr = r._r.find(qn("a:rPr"))
                        if rPr is not None:
                            ea = rPr.find(qn("a:ea"))
                            if ea is not None and ea.attrib.get("typeface"):
                                cjk_fonts[ea.attrib["typeface"]] += len(r.text)
                        try:
                            if r.font.color and r.font.color.rgb:
                                rc = "#" + str(r.font.color.rgb).upper()
                                if _saturation(rc) > 0.25:
                                    brand_colors[rc] += 1
                        except Exception:
                            pass

    # Start from clean base and override with extracted tokens
    token = load_style("mckinsey")
    slug = name or pptx_path.stem.lower().replace(" ", "_")
    token["name"] = slug
    token["display_name"] = f"Extracted Style: {pptx_path.name}"
    token["description"] = f"Auto-extracted StyleToken from reference presentation {pptx_path.name}."

    top_brand = [c for c, _ in brand_colors.most_common(6)]
    primary = top_brand[0] if len(top_brand) >= 1 else theme.get("accent1", token["palette"]["primary"])
    accent = top_brand[1] if len(top_brand) >= 2 else theme.get("accent2", token["palette"]["accent"])
    secondary = top_brand[2] if len(top_brand) >= 3 else blend_hex(primary, "#FFFFFF", 0.25)

    canvas = bg_colors[1] if len(bg_colors) > 1 else theme.get("lt1", "#FFFFFF")
    cover_bg = bg_colors[0] if bg_colors and is_dark_color(bg_colors[0]) else (primary if is_dark_color(primary) else theme.get("dk1", "#0F2B5B"))
    dark_canvas = is_dark_color(canvas)

    token["palette"]["canvas"] = canvas
    token["palette"]["primary"] = primary
    token["palette"]["secondary"] = secondary
    token["palette"]["accent"] = accent
    token["palette"]["cover_bg"] = cover_bg
    token["palette"]["cover_text"] = "#FFFFFF" if is_dark_color(cover_bg) else "#1E293B"
    token["palette"]["cover_subtext"] = "#CBD5E1" if is_dark_color(cover_bg) else "#475569"
    token["palette"]["text_primary"] = "#F1F5F9" if dark_canvas else "#1E293B"
    token["palette"]["surface"] = "#161E2E" if dark_canvas else blend_hex(canvas, primary, 0.04)
    token["palette"]["highlight_row"] = "#1E2D45" if dark_canvas else blend_hex(canvas, primary, 0.10)

    if len(top_brand) >= 3:
        token["palette"]["chart_series"] = (top_brand + ["#64748B", "#94A3B8"])[:6]
    else:
        chart_series = [theme[k] for k in ("accent1", "accent2", "accent3", "accent4", "accent5", "accent6") if k in theme]
        if len(chart_series) >= 4:
            token["palette"]["chart_series"] = chart_series

    if latin_fonts:
        top_latin = latin_fonts.most_common(1)[0][0]
        token["typography"]["font_latin"] = top_latin
        token["typography"]["font_title_latin"] = top_latin
    if cjk_fonts:
        top_cjk = cjk_fonts.most_common(1)[0][0]
        token["typography"]["font_cjk"] = top_cjk
        token["typography"]["font_title_cjk"] = top_cjk

    token["layout"]["slide_width"] = round(prs.slide_width / EMU_PER_INCH, 3)
    token["layout"]["slide_height"] = round(prs.slide_height / EMU_PER_INCH, 3)
    return token


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract a PPTX-Pro StyleToken JSON from an existing .pptx.")
    parser.add_argument("pptx", help="Reference .pptx file")
    parser.add_argument("-o", "--output", required=True, help="Output StyleToken JSON path")
    parser.add_argument("--name", default=None, help="Optional style slug name")
    args = parser.parse_args()

    token = extract_style_from_pptx(Path(args.pptx), name=args.name)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(token, f, ensure_ascii=False, indent=2)
    print(f"Extracted StyleToken saved to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
