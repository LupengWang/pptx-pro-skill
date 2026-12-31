#!/usr/bin/env python3
"""
PPTX-Pro Design-Token Driven Slide Engine (DeckBuilder).

Produces boardroom-grade .pptx presentations from any StyleToken preset
(mckinsey, huawei, brokerage, keynote_dark) or any dynamically compiled
custom StyleToken JSON / dict.

Key engineering guarantees:
- Precision 16:9 grid with Rect arithmetic (split_cols / split_rows / inset)
- Dual-script OOXML typography (<a:latin> + <a:ea> + <a:cs>) for crisp CJK
- CJK-aware text wrapping & overflow estimation with safe auto-shrink option
- Custom hairline XML table borders, cell padding, zebra/highlight rows
- Style-adaptive chrome, cards, KPI strips, banners, layered architecture
  stacks, chevron flows, 2x2 matrices, roadmaps, and native editable charts
"""

from __future__ import annotations

import copy
import json
import math
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple, Union

from PIL import Image
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls, qn
from pptx.util import Inches, Pt

SKILL_ROOT = Path(__file__).resolve().parent.parent
STYLES_DIR = SKILL_ROOT / "references" / "styles"

# ---------------------------------------------------------------------------
# StyleToken Loading & Merging
# ---------------------------------------------------------------------------

def _deep_merge(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    result = copy.deepcopy(base)
    for k, v in override.items():
        if isinstance(v, dict) and isinstance(result.get(k), dict):
            result[k] = _deep_merge(result[k], v)
        else:
            result[k] = copy.deepcopy(v)
    return result


_STYLE_ALIASES: Dict[str, str] = {
    "enterprise_tech": "enterprise_tech",
    "bigtech": "enterprise_tech",
    "big_tech": "enterprise_tech",
    "tech": "enterprise_tech",
    "科技大厂": "enterprise_tech",
    "huawei": "enterprise_tech",
    "华为": "enterprise_tech",
    "mckinsey": "mckinsey",
    "mbb": "mckinsey",
    "麦肯锡": "mckinsey",
    "brokerage": "brokerage",
    "research": "brokerage",
    "ib": "brokerage",
    "券商": "brokerage",
    "研报": "brokerage",
    "keynote_dark": "keynote_dark",
    "keynote": "keynote_dark",
    "dark": "keynote_dark",
}


def load_style(style: Union[str, Path, Dict[str, Any]] = "mckinsey") -> Dict[str, Any]:
    """Load a StyleToken from preset name/alias, JSON path, or custom dict."""
    default_path = STYLES_DIR / "mckinsey.json"
    with open(default_path, "r", encoding="utf-8") as f:
        base = json.load(f)

    if isinstance(style, dict):
        return _deep_merge(base, style)

    raw = str(style).strip()
    resolved = _STYLE_ALIASES.get(raw.lower(), raw)
    candidate_preset = STYLES_DIR / f"{resolved}.json"
    candidate_path = Path(raw)

    if candidate_preset.exists():
        with open(candidate_preset, "r", encoding="utf-8") as f:
            return _deep_merge(base, json.load(f))
    if candidate_path.exists():
        with open(candidate_path, "r", encoding="utf-8") as f:
            return _deep_merge(base, json.load(f))

    available = [p.stem for p in STYLES_DIR.glob("*.json") if p.stem != "schema"]
    raise FileNotFoundError(
        f"Style '{style}' not found. Built-in presets: {available}, "
        "or pass a path to a StyleToken JSON or a Python dict."
    )


def hex_to_rgb(hex_color: str) -> RGBColor:
    h = hex_color.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def relative_luminance(hex_color: str) -> float:
    h = hex_color.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    rgb = [int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def is_dark_color(hex_color: str) -> bool:
    return relative_luminance(hex_color) < 0.35


def blend_hex(hex_a: str, hex_b: str, ratio_b: float = 0.12) -> str:
    """Blend hex_a towards hex_b by ratio_b (0..1)."""
    ha = hex_a.strip().lstrip("#")
    hb = hex_b.strip().lstrip("#")
    ra, ga, ba = int(ha[0:2], 16), int(ha[2:4], 16), int(ha[4:6], 16)
    rb, gb, bb = int(hb[0:2], 16), int(hb[2:4], 16), int(hb[4:6], 16)
    r = int(round(ra * (1 - ratio_b) + rb * ratio_b))
    g = int(round(ga * (1 - ratio_b) + gb * ratio_b))
    b = int(round(ba * (1 - ratio_b) + bb * ratio_b))
    return f"#{r:02X}{g:02X}{b:02X}"


# ---------------------------------------------------------------------------
# Precision Grid Geometry
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Rect:
    """Immutable rectangle in inches for zero-overlap layout composition."""
    x: float
    y: float
    w: float
    h: float

    @property
    def right(self) -> float:
        return self.x + self.w

    @property
    def bottom(self) -> float:
        return self.y + self.h

    def inset(self, dx: float = 0.0, dy: Optional[float] = None) -> "Rect":
        if dy is None:
            dy = dx
        return Rect(self.x + dx, self.y + dy, max(0.05, self.w - 2 * dx), max(0.05, self.h - 2 * dy))

    def pad(self, left: float = 0.0, top: float = 0.0, right: float = 0.0, bottom: float = 0.0) -> "Rect":
        return Rect(
            self.x + left,
            self.y + top,
            max(0.05, self.w - left - right),
            max(0.05, self.h - top - bottom),
        )

    def split_cols(self, ratios: Sequence[float], gutter: float = 0.24) -> List["Rect"]:
        total = float(sum(ratios))
        avail = self.w - gutter * (len(ratios) - 1)
        rects: List[Rect] = []
        cursor = self.x
        for r in ratios:
            cw = avail * (r / total)
            rects.append(Rect(cursor, self.y, cw, self.h))
            cursor += cw + gutter
        return rects

    def split_rows(self, ratios: Sequence[float], gutter: float = 0.20) -> List["Rect"]:
        total = float(sum(ratios))
        avail = self.h - gutter * (len(ratios) - 1)
        rects: List[Rect] = []
        cursor = self.y
        for r in ratios:
            ch = avail * (r / total)
            rects.append(Rect(self.x, cursor, self.w, ch))
            cursor += ch + gutter
        return rects

    def take_top(self, height: float, gutter: float = 0.18) -> Tuple["Rect", "Rect"]:
        top_r = Rect(self.x, self.y, self.w, height)
        rem_r = Rect(self.x, self.y + height + gutter, self.w, max(0.1, self.h - height - gutter))
        return top_r, rem_r

    def take_bottom(self, height: float, gutter: float = 0.18) -> Tuple["Rect", "Rect"]:
        rem_h = max(0.1, self.h - height - gutter)
        top_r = Rect(self.x, self.y, self.w, rem_h)
        bot_r = Rect(self.x, self.y + rem_h + gutter, self.w, height)
        return top_r, bot_r


# ---------------------------------------------------------------------------
# CJK-Aware Text Sizing & Low-Level OOXML Helpers
# ---------------------------------------------------------------------------

_CJK_RE = re.compile(r"[\u3000-\u303f\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uff00-\uffef]")


def _char_em_width(ch: str) -> float:
    if _CJK_RE.match(ch):
        return 1.02
    if ch in "WM@#%&":
        return 0.78
    if ch in "il1.,:;!'|()[] ":
        return 0.34
    if ch.isupper():
        return 0.66
    return 0.54


def estimate_wrapped_lines(text: str, width_in: float, font_pt: float) -> int:
    if not text:
        return 0
    usable_pt = max(12.0, width_in * 72.0)
    total_lines = 0
    for para in text.split("\n"):
        if not para.strip():
            total_lines += 1
            continue
        em_sum = sum(_char_em_width(c) for c in para)
        para_pt = em_sum * font_pt
        total_lines += max(1, math.ceil(para_pt / usable_pt))
    return total_lines


def estimate_text_height(text: str, width_in: float, font_pt: float, line_spacing: float = 1.28) -> float:
    lines = estimate_wrapped_lines(text, width_in, font_pt)
    return (lines * font_pt * line_spacing) / 72.0


def set_run_font(
    run: Any,
    latin_font: str,
    cjk_font: str,
    size_pt: float,
    bold: bool = False,
    italic: bool = False,
    color_hex: Optional[str] = None,
) -> None:
    """Explicitly configure <a:latin>, <a:ea>, and <a:cs> so CJK never falls back to SimSun."""
    run.font.name = latin_font
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.italic = italic
    if color_hex:
        run.font.color.rgb = hex_to_rgb(color_hex)

    rPr = run._r.get_or_add_rPr()
    for tag, typeface in (("a:latin", latin_font), ("a:ea", cjk_font), ("a:cs", latin_font)):
        el = rPr.find(qn(tag))
        if el is None:
            el = parse_xml(f'<{tag} {nsdecls("a")} typeface="{typeface}"/>')
            rPr.append(el)
        else:
            el.set("typeface", typeface)


def set_shape_border(shape: Any, color_hex: Optional[str], width_pt: float = 0.75) -> None:
    if not color_hex or width_pt <= 0:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = hex_to_rgb(color_hex)
        shape.line.width = Pt(width_pt)


def set_shape_fill(shape: Any, color_hex: Optional[str]) -> None:
    if not color_hex:
        shape.fill.background()
    else:
        shape.fill.solid()
        shape.fill.fore_color.rgb = hex_to_rgb(color_hex)


def disable_shadow(shape: Any) -> None:
    shape.shadow.inherit = False
    spPr = shape._element.spPr
    for existing in spPr.findall(qn("a:effectLst")):
        spPr.remove(existing)
    spPr.append(parse_xml(f'<a:effectLst {nsdecls("a")}/>'))
    style_el = shape._element.find(qn("p:style"))
    if style_el is not None:
        eff_ref = style_el.find(qn("a:effectRef"))
        if eff_ref is not None:
            eff_ref.set("idx", "0")


def set_cell_borders(
    cell: Any,
    top: Optional[Tuple[str, float]] = None,
    bottom: Optional[Tuple[str, float]] = None,
    left: Optional[Tuple[str, float]] = None,
    right: Optional[Tuple[str, float]] = None,
) -> None:
    """Set crisp OOXML table cell borders. Each edge is (hex_color, pt_width) or None (no border)."""
    tcPr = cell._tc.get_or_add_tcPr()
    for edge_name, spec in (("lnT", top), ("lnB", bottom), ("lnL", left), ("lnR", right)):
        existing = tcPr.find(qn(f"a:{edge_name}"))
        if existing is not None:
            tcPr.remove(existing)
        if spec is None:
            ln = parse_xml(
                f'<a:{edge_name} {nsdecls("a")} w="0" cap="flat" cmpd="sng" algn="ctr">'
                f"<a:noFill/></a:{edge_name}>"
            )
        else:
            color_hex, width_pt = spec
            w_emu = int(round(width_pt * 12700))
            clean_hex = color_hex.strip().lstrip("#").upper()
            ln = parse_xml(
                f'<a:{edge_name} {nsdecls("a")} w="{w_emu}" cap="flat" cmpd="sng" algn="ctr">'
                f'<a:solidFill><a:srgbClr val="{clean_hex}"/></a:solidFill>'
                f'<a:prstDash val="solid"/></a:{edge_name}>'
            )
        tcPr.append(ln)


def set_cell_margins(cell: Any, left: float = 0.08, right: float = 0.08, top: float = 0.05, bottom: float = 0.05) -> None:
    cell.margin_left = Inches(left)
    cell.margin_right = Inches(right)
    cell.margin_top = Inches(top)
    cell.margin_bottom = Inches(bottom)


def _add_rect(
    slide: Any,
    rect: Rect,
    fill_hex: Optional[str] = None,
    border_hex: Optional[str] = None,
    border_pt: float = 0.75,
    corner_radius: float = 0.0,
) -> Any:
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if corner_radius > 0.005 else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(rect.x), Inches(rect.y), Inches(rect.w), Inches(rect.h))
    if corner_radius > 0.005 and len(shp.adjustments) > 0:
        # Clamp adjustment factor to keep rounded corners subtle regardless of aspect ratio
        min_dim = max(0.2, min(rect.w, rect.h))
        shp.adjustments[0] = min(0.22, corner_radius / min_dim)
    set_shape_fill(shp, fill_hex)
    set_shape_border(shp, border_hex, border_pt)
    disable_shadow(shp)
    return shp


def _add_line(slide: Any, x1: float, y1: float, x2: float, y2: float, color_hex: str, width_pt: float = 0.75) -> Any:
    """Draw a crisp horizontal or vertical hairline using a thin rectangle for exact LibreOffice/PPT parity."""
    thickness = max(0.008, width_pt / 72.0)
    if abs(y2 - y1) <= abs(x2 - x1):
        r = Rect(min(x1, x2), y1 - thickness / 2.0, max(0.01, abs(x2 - x1)), thickness)
    else:
        r = Rect(x1 - thickness / 2.0, min(y1, y2), thickness, max(0.01, abs(y2 - y1)))
    return _add_rect(slide, r, fill_hex=color_hex, border_hex=None, border_pt=0)


# ---------------------------------------------------------------------------
# Main DeckBuilder Engine
# ---------------------------------------------------------------------------

class DeckBuilder:
    """Design-token-driven executive PPTX generator."""

    def __init__(self, style: Union[str, Path, Dict[str, Any]] = "mckinsey") -> None:
        self.style: Dict[str, Any] = load_style(style)
        self.pal = self.style["palette"]
        self.typo = self.style["typography"]
        self.sizes = self.typo["sizes"]
        self.chrome = self.style["chrome"]
        self.comp = self.style["components"]
        self.layout = self.style["layout"]

        self.prs = Presentation()
        self.slide_w = float(self.layout.get("slide_width", 13.333))
        self.slide_h = float(self.layout.get("slide_height", 7.5))
        self.prs.slide_width = Inches(self.slide_w)
        self.prs.slide_height = Inches(self.slide_h)
        self.blank_layout = self.prs.slide_layouts[6]
        self.slide_count = 0

    # -- Typography convenience --

    @property
    def font_latin(self) -> str:
        return self.typo["font_latin"]

    @property
    def font_cjk(self) -> str:
        return self.typo["font_cjk"]

    @property
    def font_title_latin(self) -> str:
        return self.typo.get("font_title_latin", self.font_latin)

    @property
    def font_title_cjk(self) -> str:
        return self.typo.get("font_title_cjk", self.font_cjk)

    def _set_slide_bg(self, slide: Any, hex_color: str) -> None:
        bg = slide.background
        fill = bg.fill
        fill.solid()
        fill.fore_color.rgb = hex_to_rgb(hex_color)

    def content_rect(self) -> Rect:
        """Exact safe content area between header chrome and footer chrome."""
        mx = float(self.layout.get("margin_x", 0.60))
        top = float(self.layout.get("header_height", 1.22)) + 0.14
        bot = float(self.layout.get("footer_height", 0.48)) + 0.12
        return Rect(mx, top, self.slide_w - 2 * mx, self.slide_h - top - bot)

    def add_textbox(
        self,
        slide: Any,
        rect: Rect,
        text: str,
        font_size: Optional[float] = None,
        bold: bool = False,
        italic: bool = False,
        color_hex: Optional[str] = None,
        align: PP_ALIGN = PP_ALIGN.LEFT,
        valign: MSO_ANCHOR = MSO_ANCHOR.TOP,
        use_title_font: bool = False,
        line_spacing: float = 1.22,
        margin: Tuple[float, float, float, float] = (0.02, 0.02, 0.02, 0.02),
        auto_fit_shrink: bool = True,
    ) -> Any:
        fs = float(font_size if font_size is not None else self.sizes["body"])
        col = color_hex or self.pal["text_primary"]

        # Proactive CJK-aware shrink protection if text clearly exceeds height
        if auto_fit_shrink and text:
            inner_w = max(0.2, rect.w - margin[0] - margin[2])
            inner_h = max(0.15, rect.h - margin[1] - margin[3])
            while fs > 8.5 and estimate_text_height(text, inner_w, fs, line_spacing) > inner_h * 1.08:
                fs = round(fs - 0.5, 1)

        tb = slide.shapes.add_textbox(Inches(rect.x), Inches(rect.y), Inches(rect.w), Inches(rect.h))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = valign
        tf.margin_left = Inches(margin[0])
        tf.margin_top = Inches(margin[1])
        tf.margin_right = Inches(margin[2])
        tf.margin_bottom = Inches(margin[3])

        lines = text.split("\n")
        for idx, line in enumerate(lines):
            p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
            p.alignment = align
            p.line_spacing = line_spacing
            run = p.add_run()
            run.text = line
            set_run_font(
                run,
                self.font_title_latin if use_title_font else self.font_latin,
                self.font_title_cjk if use_title_font else self.font_cjk,
                fs,
                bold=bold,
                italic=italic,
                color_hex=col,
            )
        return tb

    def add_rich_bullets(
        self,
        slide: Any,
        rect: Rect,
        items: Sequence[Union[str, Tuple[str, str]]],
        font_size: Optional[float] = None,
        color_hex: Optional[str] = None,
        lead_color_hex: Optional[str] = None,
        bullet_char: str = "▪",
        numbered: bool = False,
        space_after_pt: float = 6.0,
        line_spacing: float = 1.24,
        margin: Tuple[float, float, float, float] = (0.04, 0.04, 0.04, 0.04),
    ) -> Any:
        """Add structured bullets supporting ('Bold Lead', 'Body text') tuples or plain strings."""
        fs = float(font_size if font_size is not None else self.sizes["body"])
        col = color_hex or self.pal["text_primary"]
        lcol = lead_color_hex or self.pal["primary"]
        if is_dark_color(self.pal["canvas"]) and lead_color_hex is None:
            lcol = self.pal["primary"]

        # Estimate height and auto-fit slightly if needed
        inner_w = max(0.3, rect.w - margin[0] - margin[2])
        inner_h = max(0.2, rect.h - margin[1] - margin[3])

        def _total_h(size_pt: float) -> float:
            h_sum = 0.0
            for item in items:
                txt = f"{bullet_char} {item[0]}：{item[1]}" if isinstance(item, tuple) else f"{bullet_char} {item}"
                h_sum += estimate_text_height(txt, inner_w, size_pt, line_spacing) + (space_after_pt / 72.0)
            return h_sum

        while fs > 8.5 and _total_h(fs) > inner_h * 1.08:
            fs = round(fs - 0.5, 1)
            space_after_pt = max(3.0, space_after_pt - 0.6)

        tb = slide.shapes.add_textbox(Inches(rect.x), Inches(rect.y), Inches(rect.w), Inches(rect.h))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(margin[0])
        tf.margin_top = Inches(margin[1])
        tf.margin_right = Inches(margin[2])
        tf.margin_bottom = Inches(margin[3])

        for idx, item in enumerate(items):
            p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
            p.line_spacing = line_spacing
            p.space_after = Pt(space_after_pt if idx < len(items) - 1 else 0)

            prefix = f"{idx + 1}. " if numbered else (f"{bullet_char} " if bullet_char else "")
            if prefix:
                r_pre = p.add_run()
                r_pre.text = prefix
                set_run_font(r_pre, self.font_latin, self.font_cjk, fs, bold=True, color_hex=lcol)

            if isinstance(item, tuple) and len(item) >= 2:
                lead, body = item[0], item[1]
                sep = "：" if _CJK_RE.search(lead + body) else ": "
                r_lead = p.add_run()
                r_lead.text = f"{lead}{sep}"
                set_run_font(r_lead, self.font_latin, self.font_cjk, fs, bold=True, color_hex=lcol if numbered else col)
                r_body = p.add_run()
                r_body.text = body
                set_run_font(r_body, self.font_latin, self.font_cjk, fs, bold=False, color_hex=col)
            else:
                r_body = p.add_run()
                r_body.text = str(item)
                set_run_font(r_body, self.font_latin, self.font_cjk, fs, bold=False, color_hex=col)
        return tb

    # -----------------------------------------------------------------------
    # Slide Scaffolding: Cover, Section Divider, Standard Content Slide
    # -----------------------------------------------------------------------

    def add_cover(
        self,
        title: str,
        subtitle: str = "",
        meta_lines: Optional[Sequence[str]] = None,
        tag: Optional[str] = None,
    ) -> Any:
        """Create an executive cover slide styled according to the active StyleToken."""
        slide = self.prs.slides.add_slide(self.blank_layout)
        self.slide_count += 1

        cover_bg = self.pal["cover_bg"]
        cover_text = self.pal["cover_text"]
        cover_sub = self.pal["cover_subtext"]
        self._set_slide_bg(slide, cover_bg)

        dark_cover = is_dark_color(cover_bg)
        accent_bar_color = self.pal["primary"] if self.chrome.get("top_accent_bar") else self.pal["accent"]

        # Geometric architectural accent motif on right/left
        if self.chrome.get("top_accent_bar"):
            _add_rect(slide, Rect(0, 0, self.slide_w, 0.10), fill_hex=self.pal["primary"], border_hex=None, border_pt=0)
            _add_rect(slide, Rect(self.slide_w - 0.35, 0.10, 0.35, self.slide_h - 0.10),
                      fill_hex=blend_hex(cover_bg, self.pal["primary"], 0.25), border_hex=None, border_pt=0)
        else:
            # Subtle geometric corner panel for consulting / brokerage / keynote authority
            panel_color = blend_hex(cover_bg, self.pal["secondary"], 0.20 if dark_cover else 0.10)
            _add_rect(slide, Rect(self.slide_w - 3.1, 0, 3.1, self.slide_h), fill_hex=panel_color, border_hex=None, border_pt=0)
            _add_rect(slide, Rect(self.slide_w - 3.1, 0, 0.06, self.slide_h), fill_hex=accent_bar_color, border_hex=None, border_pt=0)

        # Left vertical or horizontal accent rule
        left_x = 0.85
        if tag:
            self.add_textbox(
                slide,
                Rect(left_x, 1.35, 8.8, 0.38),
                tag.upper() if not _CJK_RE.search(tag) else tag,
                font_size=11,
                bold=True,
                color_hex=accent_bar_color,
            )

        _add_rect(slide, Rect(left_x, 1.85, 1.1, 0.06), fill_hex=accent_bar_color, border_hex=None, border_pt=0)

        # Main Title
        self.add_textbox(
            slide,
            Rect(left_x, 2.10, 9.0, 2.10),
            title,
            font_size=self.sizes.get("cover_title", 34),
            bold=True,
            color_hex=cover_text,
            use_title_font=True,
            line_spacing=1.18,
        )

        # Subtitle
        if subtitle:
            self.add_textbox(
                slide,
                Rect(left_x, 4.30, 8.8, 1.05),
                subtitle,
                font_size=self.sizes.get("cover_subtitle", 16),
                bold=False,
                color_hex=cover_sub,
                line_spacing=1.32,
            )

        # Bottom Metadata
        if meta_lines:
            _add_line(slide, left_x, 5.85, left_x + 8.4, 5.85, blend_hex(cover_bg, cover_text, 0.25), 0.75)
            meta_txt = "   |   ".join(meta_lines)
            self.add_textbox(
                slide,
                Rect(left_x, 6.02, 9.0, 0.55),
                meta_txt,
                font_size=10.5,
                color_hex=cover_sub,
            )
        return slide

    def add_divider(
        self,
        number: str,
        title: str,
        subtitle: str = "",
        agenda_items: Optional[Sequence[str]] = None,
        active_idx: Optional[int] = None,
    ) -> Any:
        """Create a crisp chapter / section divider slide."""
        slide = self.prs.slides.add_slide(self.blank_layout)
        self.slide_count += 1

        bg = self.pal["cover_bg"]
        fg = self.pal["cover_text"]
        sub_fg = self.pal["cover_subtext"]
        accent = self.pal["primary"] if self.chrome.get("top_accent_bar") else self.pal["accent"]
        self._set_slide_bg(slide, bg)

        if self.chrome.get("top_accent_bar"):
            _add_rect(slide, Rect(0, 0, self.slide_w, 0.08), fill_hex=self.pal["primary"], border_hex=None, border_pt=0)

        # Large chapter number
        self.add_textbox(
            slide,
            Rect(0.85, 1.55, 2.2, 1.25),
            number,
            font_size=54,
            bold=True,
            color_hex=accent,
            use_title_font=True,
        )
        _add_rect(slide, Rect(0.85, 2.90, 1.0, 0.05), fill_hex=accent, border_hex=None, border_pt=0)

        title_w = 7.0 if agenda_items else 10.8
        self.add_textbox(
            slide,
            Rect(0.85, 3.15, title_w, 1.60),
            title,
            font_size=30,
            bold=True,
            color_hex=fg,
            use_title_font=True,
            line_spacing=1.20,
        )
        if subtitle:
            self.add_textbox(
                slide,
                Rect(0.85, 4.85, title_w, 1.0),
                subtitle,
                font_size=14,
                color_hex=sub_fg,
                line_spacing=1.32,
            )

        # Optional right-side agenda tracker
        if agenda_items:
            panel_x = 8.45
            panel_bg = blend_hex(bg, fg, 0.07)
            _add_rect(slide, Rect(panel_x, 1.2, 4.1, 5.1), fill_hex=panel_bg, border_hex=None, border_pt=0)
            y_cur = 1.55
            step_h = min(0.85, 4.3 / max(1, len(agenda_items)))
            for i, ag in enumerate(agenda_items):
                is_active = (active_idx == i)
                if is_active:
                    _add_rect(slide, Rect(panel_x, y_cur - 0.05, 0.07, step_h - 0.12), fill_hex=accent, border_hex=None, border_pt=0)
                self.add_textbox(
                    slide,
                    Rect(panel_x + 0.25, y_cur, 3.65, step_h - 0.08),
                    f"0{i + 1}  {ag}",
                    font_size=12.5 if is_active else 11,
                    bold=is_active,
                    color_hex=fg if is_active else sub_fg,
                )
                y_cur += step_h
        return slide

    def add_slide(
        self,
        title: str,
        kicker: Optional[str] = None,
        tracker: Optional[str] = None,
        source: Optional[str] = None,
        badge: Optional[str] = None,
    ) -> Any:
        """Create a content slide with style-exact header, divider, and footer chrome."""
        slide = self.prs.slides.add_slide(self.blank_layout)
        self.slide_count += 1
        self._set_slide_bg(slide, self.pal["canvas"])

        mx = float(self.layout.get("margin_x", 0.60))
        hdr_h = float(self.layout.get("header_height", 1.22))
        ftr_h = float(self.layout.get("footer_height", 0.48))
        header_style = self.chrome.get("header_style", "clean_rule")
        usable_w = self.slide_w - 2 * mx

        # Optional top accent strip (Huawei / Corporate / Gov)
        top_offset = 0.0
        if self.chrome.get("top_accent_bar"):
            bar_h = float(self.chrome.get("top_accent_height", 0.06))
            _add_rect(slide, Rect(0, 0, self.slide_w, bar_h), fill_hex=self.pal["primary"], border_hex=None, border_pt=0)
            top_offset = bar_h

        # Optional Kicker (Eyebrow) & Right Tracker / Rating Badge
        title_y = top_offset + 0.16
        right_reserved = 0.0
        has_top_row = False

        if badge:
            badge_w = min(3.4, max(1.8, len(badge) * 0.14 + 0.45))
            right_reserved = badge_w + 0.18
            _add_rect(
                slide,
                Rect(self.slide_w - mx - badge_w, top_offset + 0.22, badge_w, 0.36),
                fill_hex=self.pal["highlight_row"],
                border_hex=self.pal["accent"],
                border_pt=0.75,
                corner_radius=0.04,
            )
            self.add_textbox(
                slide,
                Rect(self.slide_w - mx - badge_w, top_offset + 0.22, badge_w, 0.36),
                badge,
                font_size=9.5,
                bold=True,
                color_hex=self.pal["primary"],
                align=PP_ALIGN.CENTER,
                valign=MSO_ANCHOR.MIDDLE,
            )
        elif tracker and self.chrome.get("show_tracker", False):
            trk_w = 4.6
            self.add_textbox(
                slide,
                Rect(self.slide_w - mx - trk_w, top_offset + 0.10, trk_w, 0.24),
                tracker,
                font_size=8.8,
                bold=False,
                color_hex=self.pal["text_muted"],
                align=PP_ALIGN.RIGHT,
            )
            has_top_row = True

        if kicker and self.chrome.get("show_kicker", True):
            kicker_color = self.pal["secondary"] if not is_dark_color(self.pal["canvas"]) else self.pal["primary"]
            self.add_textbox(
                slide,
                Rect(mx, top_offset + 0.12, usable_w - 4.7, 0.24),
                kicker,
                font_size=self.sizes.get("kicker", 9.5),
                bold=True,
                color_hex=kicker_color,
            )
            has_top_row = True

        if has_top_row:
            title_y = top_offset + 0.36

        # Header Style Variations
        title_x = mx
        title_w = usable_w - right_reserved
        title_h = max(0.54, hdr_h - title_y - 0.08)

        if header_style == "accent_pill":
            pill_h = min(0.42, title_h - 0.12)
            pill_y = title_y + (title_h - pill_h) / 2.0
            _add_rect(slide, Rect(mx, pill_y, 0.08, pill_h),
                      fill_hex=self.pal["primary"], border_hex=None, border_pt=0)
            title_x = mx + 0.18
            title_w -= 0.18

        title_color = self.pal["text_primary"] if header_style in ("accent_pill", "minimal_none") else self.pal["primary"]
        if is_dark_color(self.pal["canvas"]):
            title_color = self.pal["text_primary"]

        self.add_textbox(
            slide,
            Rect(title_x, title_y, title_w, title_h),
            title,
            font_size=self.sizes.get("title", 19),
            bold=True,
            color_hex=title_color,
            use_title_font=True,
            valign=MSO_ANCHOR.MIDDLE,
            line_spacing=1.15,
            margin=(0.0, 0.0, 0.0, 0.0),
        )

        # Header Divider Rules
        rule_y = hdr_h
        if header_style == "clean_rule":
            _add_line(slide, mx, rule_y, self.slide_w - mx, rule_y, self.pal["border"], 0.85)
        elif header_style == "accent_pill":
            _add_line(slide, mx, rule_y, self.slide_w - mx, rule_y, self.pal["border"], 0.75)
        elif header_style == "double_tone_rule":
            _add_line(slide, mx, rule_y, self.slide_w - mx, rule_y, self.pal["border"], 0.85)
            _add_rect(slide, Rect(mx, rule_y - 0.015, 1.85, 0.035), fill_hex=self.pal["accent"], border_hex=None, border_pt=0)

        # Footer Chrome
        ftr_y = self.slide_h - ftr_h
        if self.chrome.get("show_footer_rule", True):
            _add_line(slide, mx, ftr_y, self.slide_w - mx, ftr_y, self.pal["border"], 0.5)

        if source:
            src_prefix = self.chrome.get("source_prefix", "资料来源：")
            src_text = source if source.startswith(("资料来源", "数据来源", "Source", "Note", "注")) else f"{src_prefix}{source}"
            self.add_textbox(
                slide,
                Rect(mx, ftr_y + 0.06, usable_w - 2.6, ftr_h - 0.10),
                src_text,
                font_size=self.sizes.get("footnote", 8.0),
                color_hex=self.pal["text_muted"],
                valign=MSO_ANCHOR.MIDDLE,
            )

        brand = self.chrome.get("brand_label", "")
        right_footer = f"{brand}   |   {self.slide_count}" if brand else str(self.slide_count)
        self.add_textbox(
            slide,
            Rect(self.slide_w - mx - 2.6, ftr_y + 0.06, 2.6, ftr_h - 0.10),
            right_footer,
            font_size=self.sizes.get("footnote", 8.0),
            bold=False,
            color_hex=self.pal["text_muted"],
            align=PP_ALIGN.RIGHT,
            valign=MSO_ANCHOR.MIDDLE,
        )
        return slide

    # -----------------------------------------------------------------------
    # Reusable Executive Visual Components
    # -----------------------------------------------------------------------

    def add_banner(
        self,
        slide: Any,
        rect: Rect,
        text: str,
        lead_in: Optional[str] = None,
        accent_color: Optional[str] = None,
    ) -> Any:
        """Executive takeaway banner (核心观点横幅) with strong left accent bar."""
        acc = accent_color or self.pal["primary"]
        cr = float(self.comp.get("corner_radius", 0.0))
        _add_rect(slide, rect, fill_hex=self.pal["surface"], border_hex=self.pal["border"], border_pt=0.5, corner_radius=cr)
        _add_rect(slide, Rect(rect.x, rect.y, 0.07, rect.h), fill_hex=acc, border_hex=None, border_pt=0)

        tb = slide.shapes.add_textbox(Inches(rect.x + 0.18), Inches(rect.y + 0.04), Inches(rect.w - 0.28), Inches(rect.h - 0.08))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.line_spacing = 1.22

        fs = float(self.sizes.get("body", 10.5)) + 0.5
        if lead_in:
            r1 = p.add_run()
            r1.text = f"{lead_in}  "
            set_run_font(r1, self.font_latin, self.font_cjk, fs, bold=True, color_hex=acc)
        r2 = p.add_run()
        r2.text = text
        set_run_font(r2, self.font_latin, self.font_cjk, fs, bold=False, color_hex=self.pal["text_primary"])
        return tb

    def add_kpi_row(
        self,
        slide: Any,
        rect: Rect,
        kpis: Sequence[Dict[str, Any]],
        gutter: Optional[float] = None,
    ) -> List[Rect]:
        """
        Render a crisp horizontal strip of KPI metric cards.
        Each item: {'label': str, 'value': str, 'delta': str (opt), 'status': 'positive'|'warning'|'negative' (opt)}
        """
        g = gutter if gutter is not None else float(self.layout.get("gutter", 0.22))
        cols = rect.split_cols([1] * len(kpis), gutter=g)
        cr = float(self.comp.get("corner_radius", 0.0))
        sem = self.pal["semantic"]

        for r, item in zip(cols, kpis):
            status = item.get("status")
            acc = sem.get(status, self.pal["primary"]) if status else self.pal["primary"]
            _add_rect(slide, r, fill_hex=self.pal["surface"], border_hex=self.pal["border"], border_pt=0.6, corner_radius=cr)
            _add_rect(slide, Rect(r.x, r.y, r.w, 0.045), fill_hex=acc, border_hex=None, border_pt=0)

            # Label
            self.add_textbox(
                slide,
                Rect(r.x + 0.14, r.y + 0.12, r.w - 0.28, 0.28),
                item.get("label", ""),
                font_size=self.sizes.get("kpi_label", 9.5),
                bold=True,
                color_hex=self.pal["text_muted"],
            )
            # Hero Value
            val_color = acc if status else self.pal["primary"]
            self.add_textbox(
                slide,
                Rect(r.x + 0.14, r.y + 0.38, r.w - 0.28, max(0.45, r.h - 0.72)),
                str(item.get("value", "")),
                font_size=self.sizes.get("kpi_value", 26),
                bold=True,
                color_hex=val_color,
                valign=MSO_ANCHOR.MIDDLE,
            )
            # Delta / Subnote
            if item.get("delta"):
                delta_col = sem.get(status, self.pal["text_muted"]) if status else self.pal["text_muted"]
                self.add_textbox(
                    slide,
                    Rect(r.x + 0.14, r.bottom - 0.32, r.w - 0.28, 0.26),
                    str(item["delta"]),
                    font_size=8.8,
                    bold=bool(status),
                    color_hex=delta_col,
                )
        return cols

    def add_card(
        self,
        slide: Any,
        rect: Rect,
        title: str,
        bullets: Optional[Sequence[Union[str, Tuple[str, str]]]] = None,
        body: Optional[str] = None,
        kpi: Optional[str] = None,
        accent_color: Optional[str] = None,
        style_override: Optional[str] = None,
        numbered: bool = False,
    ) -> None:
        """Render a style-adaptive insight card (flat_hairline | top_bar_card | header_band_card | soft_rounded)."""
        cstyle = style_override or self.comp.get("card_style", "top_bar_card")
        cr = float(self.comp.get("corner_radius", 0.0))
        acc = accent_color or self.pal["primary"]

        if cstyle == "header_band_card":
            _add_rect(slide, rect, fill_hex=self.pal["canvas"], border_hex=self.pal["border"], border_pt=0.75, corner_radius=cr)
            band_h = 0.40
            _add_rect(slide, Rect(rect.x, rect.y, rect.w, band_h), fill_hex=acc, border_hex=None, border_pt=0)
            band_txt_col = "#FFFFFF" if is_dark_color(acc) else self.pal["text_primary"]
            self.add_textbox(
                slide,
                Rect(rect.x + 0.14, rect.y + 0.02, rect.w - 0.28, band_h - 0.04),
                title,
                font_size=self.sizes.get("card_title", 12),
                bold=True,
                color_hex=band_txt_col,
                valign=MSO_ANCHOR.MIDDLE,
            )
            body_top = rect.y + band_h + 0.10
        elif cstyle == "soft_rounded":
            _add_rect(slide, rect, fill_hex=self.pal["surface"], border_hex=self.pal["border"], border_pt=0.5, corner_radius=max(0.06, cr))
            self.add_textbox(
                slide,
                Rect(rect.x + 0.18, rect.y + 0.14, rect.w - 0.36, 0.36),
                title,
                font_size=self.sizes.get("card_title", 13),
                bold=True,
                color_hex=acc if not is_dark_color(self.pal["surface"]) else self.pal["primary"],
            )
            body_top = rect.y + 0.54
        elif cstyle == "flat_hairline":
            _add_rect(slide, rect, fill_hex=self.pal["canvas"], border_hex=self.pal["border"], border_pt=0.75, corner_radius=0.0)
            self.add_textbox(
                slide,
                Rect(rect.x + 0.15, rect.y + 0.10, rect.w - 0.30, 0.34),
                title,
                font_size=self.sizes.get("card_title", 12),
                bold=True,
                color_hex=acc,
            )
            _add_line(slide, rect.x + 0.15, rect.y + 0.46, rect.right - 0.15, rect.y + 0.46, self.pal["border"], 0.6)
            body_top = rect.y + 0.54
        else:  # top_bar_card (default consulting)
            _add_rect(slide, rect, fill_hex=self.pal["surface"], border_hex=self.pal["border"], border_pt=0.5, corner_radius=cr)
            _add_rect(slide, Rect(rect.x, rect.y, rect.w, 0.05), fill_hex=acc, border_hex=None, border_pt=0)
            self.add_textbox(
                slide,
                Rect(rect.x + 0.15, rect.y + 0.12, rect.w - 0.30, 0.34),
                title,
                font_size=self.sizes.get("card_title", 12.5),
                bold=True,
                color_hex=self.pal["primary"],
            )
            body_top = rect.y + 0.50

        if kpi:
            self.add_textbox(
                slide,
                Rect(rect.x + 0.15, body_top, rect.w - 0.30, 0.46),
                kpi,
                font_size=22,
                bold=True,
                color_hex=acc,
            )
            body_top += 0.50

        body_rect = Rect(rect.x + 0.13, body_top, rect.w - 0.26, max(0.25, rect.bottom - body_top - 0.10))
        if bullets:
            self.add_rich_bullets(slide, body_rect, bullets, numbered=numbered, lead_color_hex=acc)
        elif body:
            self.add_textbox(slide, body_rect, body, font_size=self.sizes["body"], line_spacing=1.28)

    def add_exhibit_frame(
        self,
        slide: Any,
        rect: Rect,
        title: str,
        image_path: Optional[Union[str, Path]] = None,
        subtitle: Optional[str] = None,
        border: bool = False,
    ) -> Rect:
        """
        Formal exhibit frame (e.g. '图表1：营收及增速预测（单位：亿元，%）')
        with zero-distortion aspect-ratio-preserving image placement.
        Returns the inner plot Rect.
        """
        if border:
            _add_rect(slide, rect, fill_hex=self.pal["canvas"], border_hex=self.pal["border"], border_pt=0.6)

        pad_x = 0.10 if border else 0.0
        title_h = 0.32
        self.add_textbox(
            slide,
            Rect(rect.x + pad_x, rect.y + 0.02, rect.w - 2 * pad_x, title_h),
            title,
            font_size=self.sizes.get("section_header", 12),
            bold=True,
            color_hex=self.pal["primary"],
        )
        cur_y = rect.y + title_h + 0.02
        if subtitle:
            self.add_textbox(
                slide,
                Rect(rect.x + pad_x, cur_y, rect.w - 2 * pad_x, 0.22),
                subtitle,
                font_size=8.8,
                color_hex=self.pal["text_muted"],
            )
            cur_y += 0.24

        _add_line(slide, rect.x + pad_x, cur_y, rect.right - pad_x, cur_y, self.pal["border"], 0.6)
        plot_rect = Rect(rect.x + pad_x, cur_y + 0.06, rect.w - 2 * pad_x, max(0.3, rect.bottom - cur_y - 0.10))

        if image_path and os.path.exists(image_path):
            self.add_image_fit(slide, plot_rect, image_path)
        return plot_rect

    def add_image_fit(self, slide: Any, rect: Rect, image_path: Union[str, Path]) -> Any:
        """Place an image centered inside rect while strictly preserving aspect ratio."""
        with Image.open(image_path) as img:
            iw, ih = img.size
        img_aspect = iw / max(1, ih)
        box_aspect = rect.w / max(0.01, rect.h)

        if img_aspect >= box_aspect:
            w = rect.w
            h = w / img_aspect
        else:
            h = rect.h
            w = h * img_aspect

        x = rect.x + (rect.w - w) / 2.0
        y = rect.y + (rect.h - h) / 2.0
        return slide.shapes.add_picture(str(image_path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))

    def add_table(
        self,
        slide: Any,
        rect: Rect,
        headers: Sequence[str],
        rows: Sequence[Sequence[Any]],
        col_widths: Optional[Sequence[float]] = None,
        alignments: Optional[Sequence[str]] = None,
        highlight_rows: Optional[Sequence[int]] = None,
        title: Optional[str] = None,
        font_size: Optional[float] = None,
    ) -> Any:
        """Render a publication-grade consulting or financial table with crisp XML borders."""
        table_rect = rect
        if title:
            self.add_textbox(
                slide,
                Rect(rect.x, rect.y, rect.w, 0.30),
                title,
                font_size=self.sizes.get("section_header", 12),
                bold=True,
                color_hex=self.pal["primary"],
            )
            table_rect = Rect(rect.x, rect.y + 0.34, rect.w, max(0.6, rect.h - 0.34))

        n_rows = len(rows) + 1
        n_cols = len(headers)
        t_shape = slide.shapes.add_table(
            n_rows, n_cols, Inches(table_rect.x), Inches(table_rect.y), Inches(table_rect.w), Inches(table_rect.h)
        )
        tbl = t_shape.table
        tbl.first_row = False
        tbl.horz_banding = False

        # Column widths
        if col_widths:
            total_w = float(sum(col_widths))
            for c_idx, cw in enumerate(col_widths):
                tbl.columns[c_idx].width = Inches(table_rect.w * (cw / total_w))
        else:
            for c_idx in range(n_cols):
                tbl.columns[c_idx].width = Inches(table_rect.w / n_cols)

        # Row heights
        hdr_row_h = min(0.42, max(0.30, table_rect.h / max(2.2, n_rows) * 1.1))
        body_row_h = (table_rect.h - hdr_row_h) / max(1, len(rows))
        tbl.rows[0].height = Inches(hdr_row_h)
        for r_idx in range(1, n_rows):
            tbl.rows[r_idx].height = Inches(body_row_h)

        tstyle = self.comp.get("table_style", "institutional_zebra")
        fs = float(font_size if font_size is not None else self.sizes.get("table", 9.5))
        hl_set = set(highlight_rows or [])
        align_map = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}

        def _col_align(c_idx: int, val: str) -> PP_ALIGN:
            if alignments and c_idx < len(alignments):
                return align_map.get(alignments[c_idx].lower()[0], PP_ALIGN.LEFT)
            if c_idx == 0:
                return PP_ALIGN.LEFT
            cleaned = val.strip().replace(",", "").replace("%", "").replace("x", "").replace("X", "").replace("+", "").replace("-", "").replace("$", "").replace("¥", "")
            try:
                float(cleaned)
                return PP_ALIGN.RIGHT
            except ValueError:
                return PP_ALIGN.LEFT

        # Header Row
        for c_idx, h_text in enumerate(headers):
            cell = tbl.cell(0, c_idx)
            set_cell_margins(cell, 0.08, 0.08, 0.04, 0.04)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE

            if tstyle == "horizontal_rules":
                set_shape_fill(cell, self.pal["canvas"])
                set_cell_borders(cell, top=(self.pal["primary"], 1.5), bottom=(self.pal["primary"], 1.0))
                h_col = self.pal["primary"]
            elif tstyle == "minimal_dark":
                set_shape_fill(cell, self.pal["surface_alt"])
                set_cell_borders(cell, bottom=(self.pal["primary"], 1.2))
                h_col = self.pal["primary"]
            else:  # institutional_zebra
                set_shape_fill(cell, self.pal["primary"])
                set_cell_borders(cell, bottom=(self.pal["primary"], 1.0))
                h_col = "#FFFFFF" if is_dark_color(self.pal["primary"]) else self.pal["text_primary"]

            p = cell.text_frame.paragraphs[0]
            p.alignment = align_map.get(alignments[c_idx].lower()[0], PP_ALIGN.CENTER if c_idx > 0 else PP_ALIGN.LEFT) if (alignments and c_idx < len(alignments)) else (PP_ALIGN.LEFT if c_idx == 0 else PP_ALIGN.CENTER)
            run = p.add_run()
            run.text = str(h_text)
            set_run_font(run, self.font_latin, self.font_cjk, fs, bold=True, color_hex=h_col)

        # Data Rows
        for r_idx, row_vals in enumerate(rows):
            is_hl = r_idx in hl_set
            is_last = (r_idx == len(rows) - 1)
            for c_idx, val in enumerate(row_vals):
                cell = tbl.cell(r_idx + 1, c_idx)
                set_cell_margins(cell, 0.08, 0.08, 0.04, 0.04)
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE

                if is_hl:
                    bg = self.pal["highlight_row"]
                elif tstyle == "institutional_zebra" and r_idx % 2 == 1:
                    bg = self.pal["surface"]
                elif tstyle == "minimal_dark":
                    bg = self.pal["surface"] if r_idx % 2 == 0 else self.pal["canvas"]
                else:
                    bg = self.pal["canvas"]
                set_shape_fill(cell, bg)

                bot_border = (self.pal["primary"], 1.2) if is_last else (self.pal["border"], 0.5)
                top_border = (self.pal["primary"], 0.75) if is_hl else None
                set_cell_borders(cell, top=top_border, bottom=bot_border)

                val_str = str(val)
                p = cell.text_frame.paragraphs[0]
                p.alignment = _col_align(c_idx, val_str)
                run = p.add_run()
                run.text = val_str
                set_run_font(
                    run,
                    self.font_latin,
                    self.font_cjk,
                    fs,
                    bold=(is_hl or c_idx == 0),
                    color_hex=self.pal["primary"] if is_hl else self.pal["text_primary"],
                )
        return t_shape

    def add_architecture_stack(
        self,
        slide: Any,
        rect: Rect,
        layers: Sequence[Dict[str, Any]],
        side_pillars: Optional[Sequence[Dict[str, str]]] = None,
    ) -> None:
        """
        Signature Huawei / Enterprise Layered Architecture Stack.
        layers: [{'name': '场景应用层', 'modules': ['智能客服', '供应链预测', ...], 'color': '#...' (opt)}]
        side_pillars: [{'name': '安全合规', 'position': 'left'|'right', 'detail': '...'}]
        """
        left_w = 0.0
        right_w = 0.0
        for sp in (side_pillars or []):
            if sp.get("position", "right") == "left":
                left_w = 1.05
            else:
                right_w = 1.05

        gap = 0.16
        stack_x = rect.x + (left_w + gap if left_w else 0.0)
        stack_w = rect.w - (left_w + gap if left_w else 0.0) - (right_w + gap if right_w else 0.0)
        stack_rect = Rect(stack_x, rect.y, stack_w, rect.h)

        # Render vertical side pillars
        for sp in (side_pillars or []):
            px = rect.x if sp.get("position", "right") == "left" else (rect.right - right_w)
            pw = left_w if sp.get("position", "right") == "left" else right_w
            p_rect = Rect(px, rect.y, pw, rect.h)
            _add_rect(slide, p_rect, fill_hex=self.pal["secondary"], border_hex=None, border_pt=0, corner_radius=0.04)
            txt = sp["name"] + (f"\n\n{sp['detail']}" if sp.get("detail") else "")
            self.add_textbox(
                slide,
                p_rect.inset(0.08, 0.14),
                txt,
                font_size=10.5,
                bold=True,
                color_hex="#FFFFFF" if is_dark_color(self.pal["secondary"]) else self.pal["text_primary"],
                align=PP_ALIGN.CENTER,
                valign=MSO_ANCHOR.MIDDLE,
            )

        # Render horizontal stacked layers
        row_rects = stack_rect.split_rows([1] * len(layers), gutter=0.14)
        palette_cycle = self.pal["chart_series"]
        cr = float(self.comp.get("corner_radius", 0.02))

        for idx, (lr, layer) in enumerate(zip(row_rects, layers)):
            l_color = layer.get("color") or palette_cycle[idx % len(palette_cycle)]
            _add_rect(slide, lr, fill_hex=self.pal["surface"], border_hex=self.pal["border"], border_pt=0.75, corner_radius=cr)

            # Left tier label band
            lbl_w = min(2.1, lr.w * 0.22)
            _add_rect(slide, Rect(lr.x, lr.y, lbl_w, lr.h), fill_hex=l_color, border_hex=None, border_pt=0)
            lbl_fg = "#FFFFFF" if is_dark_color(l_color) else self.pal["text_primary"]
            self.add_textbox(
                slide,
                Rect(lr.x + 0.08, lr.y + 0.04, lbl_w - 0.16, lr.h - 0.08),
                layer["name"],
                font_size=11,
                bold=True,
                color_hex=lbl_fg,
                align=PP_ALIGN.CENTER,
                valign=MSO_ANCHOR.MIDDLE,
            )

            # Sub-module pills inside layer
            mods = layer.get("modules", [])
            if mods:
                mod_area = Rect(lr.x + lbl_w + 0.14, lr.y + 0.12, lr.w - lbl_w - 0.28, lr.h - 0.24)
                mod_rects = mod_area.split_cols([1] * len(mods), gutter=0.12)
                for mr, m_item in zip(mod_rects, mods):
                    _add_rect(slide, mr, fill_hex=self.pal["canvas"], border_hex=self.pal["border"], border_pt=0.65, corner_radius=0.03)
                    _add_rect(slide, Rect(mr.x, mr.y, mr.w, 0.035), fill_hex=l_color, border_hex=None, border_pt=0)
                    self.add_textbox(
                        slide,
                        mr.inset(0.06, 0.06),
                        str(m_item),
                        font_size=9.5,
                        bold=True,
                        color_hex=self.pal["text_primary"],
                        align=PP_ALIGN.CENTER,
                        valign=MSO_ANCHOR.MIDDLE,
                    )

    def add_chevron_flow(
        self,
        slide: Any,
        rect: Rect,
        steps: Sequence[Dict[str, Any]],
    ) -> None:
        """
        Sequential chevron process flow + aligned detail cards underneath.
        steps: [{'title': '01 诊断评估', 'subtitle': 'W1-W2', 'bullets': [...], 'output': '交付物：...'}]
        """
        hdr_h = 0.68
        top_r, bot_r = rect.take_top(hdr_h, gutter=0.18)
        n = len(steps)
        step_cols = top_r.split_cols([1] * n, gutter=0.08)
        card_cols = bot_r.split_cols([1] * n, gutter=0.14)

        series = self.pal["chart_series"]
        for i, (sr, cr_box, step) in enumerate(zip(step_cols, card_cols, steps)):
            fill_c = step.get("color") or (self.pal["primary"] if i == 0 else series[i % min(4, len(series))])
            shp = slide.shapes.add_shape(MSO_SHAPE.CHEVRON, Inches(sr.x), Inches(sr.y), Inches(sr.w), Inches(sr.h))
            set_shape_fill(shp, fill_c)
            set_shape_border(shp, None, 0)
            disable_shadow(shp)

            txt_c = "#FFFFFF" if is_dark_color(fill_c) else self.pal["text_primary"]
            lbl = step["title"] + (f"\n{step['subtitle']}" if step.get("subtitle") else "")
            self.add_textbox(
                slide,
                Rect(sr.x + 0.22, sr.y + 0.04, sr.w - 0.42, sr.h - 0.08),
                lbl,
                font_size=10.5,
                bold=True,
                color_hex=txt_c,
                align=PP_ALIGN.CENTER,
                valign=MSO_ANCHOR.MIDDLE,
            )

            # Detail card below
            _add_rect(slide, cr_box, fill_hex=self.pal["surface"], border_hex=self.pal["border"], border_pt=0.6,
                      corner_radius=float(self.comp.get("corner_radius", 0.0)))
            out_h = 0.42 if step.get("output") else 0.0
            b_rect = Rect(cr_box.x + 0.10, cr_box.y + 0.10, cr_box.w - 0.20, cr_box.h - 0.18 - out_h)
            if step.get("bullets"):
                self.add_rich_bullets(slide, b_rect, step["bullets"], font_size=self.sizes["body"] - 0.5, lead_color_hex=fill_c)
            if step.get("output"):
                out_r = Rect(cr_box.x + 0.08, cr_box.bottom - out_h - 0.04, cr_box.w - 0.16, out_h - 0.02)
                _add_rect(slide, out_r, fill_hex=self.pal["highlight_row"], border_hex=None, border_pt=0)
                self.add_textbox(
                    slide,
                    out_r.inset(0.06, 0.02),
                    step["output"],
                    font_size=8.8,
                    bold=True,
                    color_hex=self.pal["primary"],
                    valign=MSO_ANCHOR.MIDDLE,
                )

    def add_matrix_2x2(
        self,
        slide: Any,
        rect: Rect,
        x_label: str,
        y_label: str,
        quadrants: Sequence[Dict[str, Any]],
    ) -> None:
        """
        2x2 Strategic Matrix.
        quadrants order: [Top-Left, Top-Right, Bottom-Left, Bottom-Right]
        Each: {'title': str, 'tag': str (opt), 'bullets': [...], 'highlight': bool (opt)}
        """
        y_axis_w = 0.46
        x_axis_h = 0.38
        grid_rect = Rect(rect.x + y_axis_w, rect.y, rect.w - y_axis_w, rect.h - x_axis_h)

        # Y Axis Label
        self.add_textbox(
            slide,
            Rect(rect.x, grid_rect.y, y_axis_w - 0.06, grid_rect.h),
            y_label,
            font_size=9.5,
            bold=True,
            color_hex=self.pal["primary"],
            align=PP_ALIGN.CENTER,
            valign=MSO_ANCHOR.MIDDLE,
        )
        # X Axis Label
        self.add_textbox(
            slide,
            Rect(grid_rect.x, grid_rect.bottom + 0.06, grid_rect.w, x_axis_h - 0.06),
            x_label,
            font_size=9.5,
            bold=True,
            color_hex=self.pal["primary"],
            align=PP_ALIGN.CENTER,
            valign=MSO_ANCHOR.MIDDLE,
        )

        rows = grid_rect.split_rows([1, 1], gutter=0.14)
        cells = rows[0].split_cols([1, 1], gutter=0.14) + rows[1].split_cols([1, 1], gutter=0.14)

        for cell_r, q in zip(cells, quadrants[:4]):
            is_hl = bool(q.get("highlight", False))
            bg = self.pal["highlight_row"] if is_hl else self.pal["surface"]
            bd = self.pal["primary"] if is_hl else self.pal["border"]
            _add_rect(slide, cell_r, fill_hex=bg, border_hex=bd, border_pt=1.2 if is_hl else 0.7,
                      corner_radius=float(self.comp.get("corner_radius", 0.0)))
            self.add_textbox(
                slide,
                Rect(cell_r.x + 0.14, cell_r.y + 0.10, cell_r.w - 0.28, 0.34),
                q["title"],
                font_size=12,
                bold=True,
                color_hex=self.pal["primary"] if is_hl else self.pal["text_primary"],
            )
            if q.get("bullets"):
                self.add_rich_bullets(
                    slide,
                    Rect(cell_r.x + 0.14, cell_r.y + 0.46, cell_r.w - 0.28, cell_r.h - 0.56),
                    q["bullets"],
                    font_size=self.sizes["body"] - 0.3,
                )

    def add_roadmap(
        self,
        slide: Any,
        rect: Rect,
        phases: Sequence[Dict[str, Any]],
    ) -> None:
        """
        Horizontal phased timeline / roadmap.
        phases: [{'time': 'Q1 2026', 'title': '基建搭建', 'bullets': [...], 'milestone': 'M1 里程碑'}]
        """
        spine_y = rect.y + 0.48
        _add_line(slide, rect.x + 0.2, spine_y, rect.right - 0.2, spine_y, self.pal["primary"], 2.0)

        cols = rect.split_cols([1] * len(phases), gutter=0.20)
        for idx, (col, ph) in enumerate(zip(cols, phases)):
            acc = self.pal["primary"] if idx == 0 else self.pal["secondary"]
            # Time tag above spine
            self.add_textbox(
                slide,
                Rect(col.x, rect.y, col.w, 0.30),
                ph.get("time", f"Phase {idx + 1}"),
                font_size=10,
                bold=True,
                color_hex=acc,
                align=PP_ALIGN.CENTER,
            )
            # Milestone node dot
            dot_size = 0.22
            cx = col.x + col.w / 2.0 - dot_size / 2.0
            dot = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx), Inches(spine_y - dot_size / 2.0), Inches(dot_size), Inches(dot_size))
            set_shape_fill(dot, acc)
            set_shape_border(dot, self.pal["canvas"], 1.5)
            disable_shadow(dot)

            # Phase card below spine
            card_r = Rect(col.x, spine_y + 0.28, col.w, max(0.8, rect.bottom - spine_y - 0.28))
            self.add_card(slide, card_r, ph["title"], bullets=ph.get("bullets"), accent_color=acc)

    def add_callout(
        self,
        slide: Any,
        rect: Rect,
        title: str,
        text: str,
        accent_color: Optional[str] = None,
    ) -> None:
        """Concise 'So-What' or Investment Implication callout box."""
        acc = accent_color or self.pal["accent"]
        _add_rect(slide, rect, fill_hex=self.pal["highlight_row"], border_hex=self.pal["border"], border_pt=0.6)
        _add_rect(slide, Rect(rect.x, rect.y, 0.06, rect.h), fill_hex=acc, border_hex=None, border_pt=0)
        self.add_textbox(
            slide,
            Rect(rect.x + 0.16, rect.y + 0.08, rect.w - 0.26, 0.28),
            title,
            font_size=10.5,
            bold=True,
            color_hex=self.pal["primary"],
        )
        self.add_textbox(
            slide,
            Rect(rect.x + 0.16, rect.y + 0.36, rect.w - 0.26, max(0.25, rect.h - 0.42)),
            text,
            font_size=self.sizes["body"] - 0.3,
            color_hex=self.pal["text_primary"],
            line_spacing=1.25,
        )

    def add_native_chart(
        self,
        slide: Any,
        rect: Rect,
        chart_type: str,
        categories: Sequence[str],
        series_dict: Dict[str, Sequence[float]],
        title: Optional[str] = None,
        show_legend: bool = True,
        data_labels: bool = True,
        number_format: str = "0.0",
    ) -> Any:
        """Add an editable native PowerPoint chart styled with the active StyleToken."""
        chart_rect = rect
        if title:
            self.add_textbox(
                slide,
                Rect(rect.x, rect.y, rect.w, 0.30),
                title,
                font_size=self.sizes.get("section_header", 12),
                bold=True,
                color_hex=self.pal["primary"],
            )
            chart_rect = Rect(rect.x, rect.y + 0.34, rect.w, max(1.0, rect.h - 0.34))

        type_map = {
            "column": XL_CHART_TYPE.COLUMN_CLUSTERED,
            "stacked_column": XL_CHART_TYPE.COLUMN_STACKED,
            "bar": XL_CHART_TYPE.BAR_CLUSTERED,
            "line": XL_CHART_TYPE.LINE_MARKERS,
        }
        xl_type = type_map.get(chart_type, XL_CHART_TYPE.COLUMN_CLUSTERED)

        data = CategoryChartData()
        data.categories = list(categories)
        for s_name, s_vals in series_dict.items():
            data.add_series(s_name, list(s_vals))

        c_shape = slide.shapes.add_chart(
            xl_type, Inches(chart_rect.x), Inches(chart_rect.y), Inches(chart_rect.w), Inches(chart_rect.h), data
        )
        chart = c_shape.chart
        chart.has_title = False
        chart.has_legend = show_legend and len(series_dict) > 1
        if chart.has_legend:
            chart.legend.position = XL_LEGEND_POSITION.TOP
            chart.legend.include_in_layout = False
            chart.legend.font.size = Pt(9)
            chart.legend.font.color.rgb = hex_to_rgb(self.pal["text_muted"])

        colors = self.pal["chart_series"]
        plot = chart.plots[0]
        if hasattr(plot, "gap_width"):
            plot.gap_width = 75
        plot.has_data_labels = data_labels
        if data_labels:
            dl = plot.data_labels
            dl.font.size = Pt(8.5)
            dl.font.bold = True
            dl.font.color.rgb = hex_to_rgb(self.pal["text_primary"])
            dl.number_format = number_format

        for idx, ser in enumerate(chart.series):
            c_hex = colors[idx % len(colors)]
            if chart_type == "line":
                ser.format.line.color.rgb = hex_to_rgb(c_hex)
                ser.format.line.width = Pt(2.2)
            else:
                ser.format.fill.solid()
                ser.format.fill.fore_color.rgb = hex_to_rgb(c_hex)

        # Clean axes
        for axis in (chart.category_axis, chart.value_axis):
            axis.tick_labels.font.size = Pt(8.5)
            axis.tick_labels.font.color.rgb = hex_to_rgb(self.pal["text_muted"])
            axis.format.line.color.rgb = hex_to_rgb(self.pal["border"])
        chart.value_axis.has_major_gridlines = True
        chart.value_axis.major_gridlines.format.line.color.rgb = hex_to_rgb(self.pal["border"])
        return c_shape

    def save(self, output_path: Union[str, Path]) -> Path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        self.prs.save(str(out))
        return out
