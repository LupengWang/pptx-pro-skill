# Visual & Structural QA Checklist

Run this rubric after **every** deck generation (`qa_inspector.py` + `render_slides.py`).
Inspect `contact_sheet.png` first, then open individual `slide-XX.png` renders.

## 1. Hard Fail Checks (Must Be Zero Defects)
- [ ] **No Text Overlap**: No text overlaps another text box, chart label, axis title, border, or divider line.
- [ ] **No Clipping / Overflow**: No words cut off at the bottom/right edge of cards, tables, banners, or slide boundaries.
- [ ] **Clean CJK Rendering**: All Chinese text renders in crisp sans-serif/serif (e.g. Noto Sans CJK / YaHei / PingFang) — NEVER jagged bitmap fallback or default SimSun (宋体) unintentionally.
- [ ] **Legible Contrast**: Every label, badge, table header, chart annotation, and footnote has crisp visual contrast against its exact background.
- [ ] **Zero Placeholders Left Behind**: No `TODO`, `Lorem ipsum`, `XX%`, or broken `{{var}}` tokens (unless intentionally labeled as illustrative template data).

## 2. Layout & Alignment Checks
- [ ] **Grid Precision**: Left/right edges of columns, cards, headers, and footers align cleanly along shared vertical axes.
- [ ] **Visual Rhythm**: No 3+ consecutive slides share the identical layout pattern.
- [ ] **Balanced Whitespace**: Neither overcrowded ("wall of text") nor awkwardly lopsided (huge empty void in one corner while another corner is cramped).
- [ ] **Consistent Chrome**: Header height, title Y-position, divider line, source line, and slide number sit in the exact same coordinates across all content slides.

## 3. Data Visualization & Table Checks
- [ ] **Chart Labels Readable**: No colliding X-axis tick labels, no overlapping bar data labels, no legend obscuring data bars/lines.
- [ ] **Units & Sources Present**: Every numerical chart/table states units (`亿元`, `%`, `$M`, `x`) and cites its source (`资料来源：...` / `Source: ...`).
- [ ] **Table Formatting**: Numbers are right-aligned (or centered for short codes), text is left-aligned, total/summary rows are clearly distinguished, no awkward single-character wraps in narrow columns.

## 4. Style Fidelity Checks
- [ ] **McKinsey**: Action titles tell the complete story; restrained Navy + Blue + Gray palette; crisp hairlines instead of heavy boxes; clear "so-what" synthesis.
- [ ] **Huawei**: Crisp top red/brand accent without overusing red; structured high-clarity zoning; executive takeaway banner / architecture stack / KPI status tags look crisp and authoritative.
- [ ] **Brokerage**: Institutional Navy + Gold/Burgundy harmony; numbered exhibits (`图表1`, `表1`); dual-axis or comps exhibits look roadshow-ready; rigorous bottom sourcing.
- [ ] **Custom / Verbal Style**: Faithfully reflects the user's stated mood, palette, density, and visual cues without sacrificing executive legibility.
