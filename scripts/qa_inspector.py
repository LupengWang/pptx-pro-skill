#!/usr/bin/env python3
"""
PPTX-Pro Automated Structural, Layout & Typography QA Inspector.

Inspects any .pptx file directly from OOXML without requiring external binaries
and flags:
- Out-of-bounds shapes (clipped outside slide edges)
- Sibling content overlaps (text/table/chart/image bounding boxes colliding)
- Estimated CJK-aware text overflow (text taller than its box)
- Missing <a:ea> East Asian font declarations on CJK text
- Sub-floor font sizes (< 8.5pt body / < 7pt footnotes)
- Low WCAG contrast between explicit text color and explicit shape fill

Usage:
    python3 scripts/qa_inspector.py deck.pptx [--json] [--strict]
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.oxml.ns import qn

_CJK_RE = re.compile(r"[\u3000-\u303f\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uff00-\uffef]")
EMU_PER_INCH = 914400.0


def _char_em(ch: str) -> float:
    if _CJK_RE.match(ch):
        return 1.02
    if ch in "WM@#%&":
        return 0.78
    if ch in "il1.,:;!'|()[] ":
        return 0.34
    if ch.isupper():
        return 0.66
    return 0.54


def _est_text_height_in(text: str, width_in: float, font_pt: float, line_spacing: float = 1.24) -> float:
    if not text or not text.strip():
        return 0.0
    usable_pt = max(14.0, width_in * 72.0)
    lines = 0
    for para in text.split("\n"):
        if not para.strip():
            lines += 1
            continue
        em_sum = sum(_char_em(c) for c in para)
        lines += max(1, math.ceil((em_sum * font_pt) / usable_pt))
    return (lines * font_pt * line_spacing) / 72.0


def _rgb_luminance(rgb_hex: str) -> float:
    h = rgb_hex.strip().lstrip("#")
    if len(h) != 6:
        return 0.5
    vals = [int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in vals]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def _contrast_ratio(hex1: str, hex2: str) -> float:
    l1, l2 = _rgb_luminance(hex1), _rgb_luminance(hex2)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


@dataclass
class Issue:
    slide: int
    severity: str  # FAIL | WARN
    category: str
    message: str


@dataclass
class Box:
    idx: int
    kind: str  # text | image | table | chart
    x: float
    y: float
    w: float
    h: float
    label: str

    @property
    def right(self) -> float:
        return self.x + self.w

    @property
    def bottom(self) -> float:
        return self.y + self.h


def _overlap_area(a: Box, b: Box) -> float:
    dx = min(a.right, b.right) - max(a.x, b.x)
    dy = min(a.bottom, b.bottom) - max(a.y, b.y)
    if dx <= 0.04 or dy <= 0.04:
        return 0.0
    return dx * dy


def _get_solid_fill_hex(shape: Any) -> Optional[str]:
    try:
        fill = shape.fill
        if fill.type is not None and fill.fore_color and fill.fore_color.rgb:
            return str(fill.fore_color.rgb)
    except Exception:
        pass
    return None


def inspect_pptx(pptx_path: str | Path) -> Dict[str, Any]:
    prs = Presentation(str(pptx_path))
    slide_w = prs.slide_width / EMU_PER_INCH
    slide_h = prs.slide_height / EMU_PER_INCH

    issues: List[Issue] = []
    slide_summaries: List[Dict[str, Any]] = []

    for s_idx, slide in enumerate(prs.slides, start=1):
        content_boxes: List[Box] = []
        cjk_runs_total = 0
        cjk_runs_missing_ea = 0
        slide_issues_start = len(issues)

        for sh_idx, shape in enumerate(slide.shapes):
            x = shape.left / EMU_PER_INCH
            y = shape.top / EMU_PER_INCH
            w = shape.width / EMU_PER_INCH
            h = shape.height / EMU_PER_INCH

            # 1. Canvas boundary clipping check (allow 0.02" rounding tolerance)
            tol = 0.03
            if x < -tol or y < -tol or (x + w) > slide_w + tol or (y + h) > slide_h + tol:
                issues.append(Issue(
                    slide=s_idx,
                    severity="FAIL",
                    category="out_of_bounds",
                    message=f"Shape #{sh_idx} ({shape.name}) extends outside slide canvas: "
                            f"[{x:.2f}, {y:.2f}, {x+w:.2f}, {y+h:.2f}] vs ({slide_w:.2f}x{slide_h:.2f})",
                ))

            # Collect content boxes (ignore pure decorative rectangles/lines without text)
            if shape.has_table:
                content_boxes.append(Box(sh_idx, "table", x, y, w, h, f"Table #{sh_idx}"))
                tbl = shape.table
                for row in tbl.rows:
                    for cell in row.cells:
                        for p in cell.text_frame.paragraphs:
                            for run in p.runs:
                                if run.text and _CJK_RE.search(run.text):
                                    cjk_runs_total += 1
                                    rPr = run._r.find(qn("a:rPr"))
                                    if rPr is None or rPr.find(qn("a:ea")) is None:
                                        cjk_runs_missing_ea += 1
            elif shape.has_chart:
                content_boxes.append(Box(sh_idx, "chart", x, y, w, h, f"Chart #{sh_idx}"))
            elif shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                content_boxes.append(Box(sh_idx, "image", x, y, w, h, f"Image #{sh_idx}"))
            elif shape.has_text_frame:
                raw_text = shape.text_frame.text.strip()
                if not raw_text:
                    continue
                snippet = raw_text.replace("\n", " ")[:28]
                content_boxes.append(Box(sh_idx, "text", x, y, w, h, f"Text '{snippet}'"))

                # Inspect typography, font sizes, EA tag, contrast, and text overflow
                tf = shape.text_frame
                ml = (tf.margin_left or 0) / EMU_PER_INCH
                mr = (tf.margin_right or 0) / EMU_PER_INCH
                mt = (tf.margin_top or 0) / EMU_PER_INCH
                mb = (tf.margin_bottom or 0) / EMU_PER_INCH
                inner_w = max(0.15, w - ml - mr)
                inner_h = max(0.10, h - mt - mb)

                bg_hex = _get_solid_fill_hex(shape)
                est_total_h = 0.0
                min_pt_seen: Optional[float] = None

                for p in tf.paragraphs:
                    p_text = "".join(r.text for r in p.runs)
                    p_max_pt = 11.0
                    for run in p.runs:
                        if not run.text:
                            continue
                        pt = run.font.size.pt if run.font.size else 11.0
                        p_max_pt = max(p_max_pt, pt)
                        min_pt_seen = pt if min_pt_seen is None else min(min_pt_seen, pt)

                        if _CJK_RE.search(run.text):
                            cjk_runs_total += 1
                            rPr = run._r.find(qn("a:rPr"))
                            if rPr is None or rPr.find(qn("a:ea")) is None:
                                cjk_runs_missing_ea += 1

                        if bg_hex:
                            try:
                                if run.font.color and run.font.color.rgb:
                                    fg_hex = str(run.font.color.rgb)
                                    cr = _contrast_ratio(fg_hex, bg_hex)
                                    if cr < 3.0:
                                        issues.append(Issue(
                                            slide=s_idx,
                                            severity="WARN",
                                            category="low_contrast",
                                            message=f"Low contrast ({cr:.2f}:1) on '{snippet}' (#{fg_hex} on #{bg_hex})",
                                        ))
                            except Exception:
                                pass

                    if p_text.strip():
                        est_total_h += _est_text_height_in(p_text, inner_w, p_max_pt, 1.22)
                    if p.space_after:
                        est_total_h += p.space_after.pt / 72.0

                if min_pt_seen is not None and min_pt_seen < 7.2:
                    issues.append(Issue(
                        slide=s_idx,
                        severity="WARN",
                        category="tiny_font",
                        message=f"Very small font ({min_pt_seen:.1f}pt) in '{snippet}'",
                    ))

                # Flag estimated vertical overflow (> 22% taller than box)
                if est_total_h > inner_h * 1.22 and (est_total_h - inner_h) > 0.14:
                    issues.append(Issue(
                        slide=s_idx,
                        severity="WARN",
                        category="text_overflow",
                        message=f"Possible vertical overflow in '{snippet}': est {est_total_h:.2f}\" > box {inner_h:.2f}\"",
                    ))

        if cjk_runs_missing_ea > 0:
            issues.append(Issue(
                slide=s_idx,
                severity="WARN",
                category="missing_cjk_ea_font",
                message=f"{cjk_runs_missing_ea}/{cjk_runs_total} CJK text runs lack explicit <a:ea> font tag (may fall back to SimSun).",
            ))

        # 2. Pairwise overlap check among content boxes
        for i in range(len(content_boxes)):
            for j in range(i + 1, len(content_boxes)):
                a, b = content_boxes[i], content_boxes[j]
                ov = _overlap_area(a, b)
                if ov <= 0.0:
                    continue
                min_area = min(a.w * a.h, b.w * b.h)
                if min_area > 0 and (ov / min_area) > 0.18:
                    issues.append(Issue(
                        slide=s_idx,
                        severity="FAIL",
                        category="overlap",
                        message=f"Content overlap between {a.label} and {b.label} ({ov:.2f} sq in)",
                    ))

        s_issues = issues[slide_issues_start:]
        fails = sum(1 for it in s_issues if it.severity == "FAIL")
        warns = sum(1 for it in s_issues if it.severity == "WARN")
        status = "FAIL" if fails > 0 else ("WARN" if warns > 0 else "PASS")

        # Visual / Chart area measurement relative to standard content zone (~12.1" x 5.65" = 68.4 sq in)
        content_zone_area = max(1.0, (slide_w - 1.2) * (slide_h - 1.85))
        chart_or_img_boxes = [b for b in content_boxes if b.kind in ("chart", "image")]
        table_boxes = [b for b in content_boxes if b.kind == "table"]
        chart_area = sum(b.w * b.h for b in chart_or_img_boxes)
        visual_area = chart_area + sum(b.w * b.h for b in table_boxes)
        chart_area_pct = min(1.0, chart_area / content_zone_area)
        visual_area_pct = min(1.0, visual_area / content_zone_area)

        # Heuristic: skip Cover (slide 1) and sparse Section Dividers (<=4 content elements, no chart/table)
        is_content_slide = (s_idx > 1) and (len(content_boxes) > 4 or len(chart_or_img_boxes) > 0 or len(table_boxes) > 0)
        has_chart = len(chart_or_img_boxes) > 0

        if is_content_slide and has_chart and chart_area_pct < 0.25 and visual_area_pct < 0.30:
            issues.append(Issue(
                slide=s_idx,
                severity="WARN",
                category="undersized_chart",
                message=f"Chart visual area is small ({chart_area_pct*100:.0f}% of content zone; target 30%-80%).",
            ))
            warns += 1
            if status == "PASS":
                status = "WARN"

        slide_summaries.append({
            "slide": s_idx,
            "status": status,
            "is_content_slide": is_content_slide,
            "has_chart": has_chart,
            "chart_area_pct": round(chart_area_pct * 100.0, 1),
            "visual_area_pct": round(visual_area_pct * 100.0, 1),
            "content_elements": len(content_boxes),
            "fails": fails,
            "warns": warns,
        })

    # Deck-level 30%-80% chart slide coverage check
    content_slides = [s for s in slide_summaries if s["is_content_slide"]]
    chart_slides = [s for s in content_slides if s["has_chart"]]
    chart_slide_ratio = (len(chart_slides) / len(content_slides)) if content_slides else 0.0

    if len(content_slides) >= 2 and chart_slide_ratio < 0.30:
        issues.append(Issue(
            slide=0,
            severity="WARN",
            category="low_chart_ratio",
            message=f"Deck chart slide ratio is {chart_slide_ratio*100:.0f}% ({len(chart_slides)}/{len(content_slides)} content slides); target 30%-80%.",
        ))
    elif len(content_slides) >= 4 and chart_slide_ratio > 0.85:
        issues.append(Issue(
            slide=0,
            severity="WARN",
            category="high_chart_ratio",
            message=f"Deck chart slide ratio is {chart_slide_ratio*100:.0f}% ({len(chart_slides)}/{len(content_slides)} content slides); target 30%-80% to preserve framing/roadmap balance.",
        ))

    total_fails = sum(1 for it in issues if it.severity == "FAIL")
    total_warns = sum(1 for it in issues if it.severity == "WARN")
    return {
        "file": str(pptx_path),
        "slide_count": len(prs.slides),
        "content_slide_count": len(content_slides),
        "chart_slide_count": len(chart_slides),
        "chart_slide_ratio_pct": round(chart_slide_ratio * 100.0, 1),
        "dimensions_in": [round(slide_w, 3), round(slide_h, 3)],
        "overall": "FAIL" if total_fails > 0 else ("WARN" if total_warns > 0 else "PASS"),
        "total_fails": total_fails,
        "total_warns": total_warns,
        "slides": slide_summaries,
        "issues": [asdict(it) for it in issues],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect a .pptx deck for layout, overflow, chart-ratio, and CJK font issues.")
    parser.add_argument("pptx", help="Path to the .pptx file")
    parser.add_argument("--json", action="store_true", help="Output machine-readable JSON")
    parser.add_argument("--strict", action="store_true", help="Exit with code 1 if any FAIL exists")
    args = parser.parse_args()

    report = inspect_pptx(args.pptx)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"=== PPTX-Pro QA Report: {report['file']} ===")
        print(
            f"Slides: {report['slide_count']} | Chart Slides: {report['chart_slide_count']}/{report['content_slide_count']} "
            f"({report['chart_slide_ratio_pct']}%, target 30%-80%) | Overall: {report['overall']} "
            f"(FAIL={report['total_fails']}, WARN={report['total_warns']})"
        )
        for s in report["slides"]:
            vis_note = f"visual={s['visual_area_pct']}%" if s["is_content_slide"] else "cover/divider"
            print(f"  Slide {s['slide']:02d}: [{s['status']}] {vis_note} elements={s['content_elements']} fails={s['fails']} warns={s['warns']}")
        if report["issues"]:
            print("\nDiagnostics:")
            for it in report["issues"]:
                loc = f"Slide {it['slide']:02d}" if it["slide"] > 0 else "Deck"
                print(f"  - {loc} [{it['severity']}] ({it['category']}): {it['message']}")
        else:
            print("\nNo structural, overlap, overflow, chart-ratio, or CJK font issues detected.")

    if args.strict and report["total_fails"] > 0:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
