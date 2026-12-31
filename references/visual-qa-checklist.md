# Visual & Structural QA Checklist

Run this rubric after **every** deck generation (`qa_inspector.py` + `render_slides.py`).
Inspect `contact_sheet.png` first, then open individual `slide-XX.png` renders.

## 1. Hard Fail Checks (Must Be Zero Defects)
- [ ] **No Text Overlap**: No text overlaps another text box, chart label, axis title, border, or divider line.
- [ ] **No Clipping / Overflow**: No words cut off at the bottom/right edge of cards, tables, banners, or slide boundaries.
- [ ] **Clean CJK Rendering**: All Chinese text renders in crisp sans-serif/serif (e.g. Noto Sans CJK / YaHei / PingFang) — NEVER unintended default SimSun (宋体) or tofu boxes `□□`.
- [ ] **Legible Contrast**: Every label, badge, table header, chart annotation, and footnote has crisp visual contrast against its exact background.
- [ ] **Zero Placeholders Left Behind**: No `TODO`, `Lorem ipsum`, `XX%`, or broken `{{var}}` tokens.

## 2. Chart Density & Visual Area Ratio Checks (30%–80% Rule)
- [ ] **Deck-Level Chart Ratio (30%–80%)**: At least **30%** (and ideally **50%–75%**, capped around **80%**) of content slides contain substantive data charts or quantitative exhibits.
- [ ] **Slide-Level Visual Area (30%–80%)**: On chart slides, the chart/visual exhibit occupies **30%–80%** of the safe content area — prominent, scannable, and balanced against synthesis takeaways.
- [ ] **Chart Type Variety**: Charts match data semantics (waterfall, combo, line trend, donut, scatter/bubble, funnel, heatmap, football field, radar, horizontal bar) rather than repeating basic bars on every slide.

## 3. Layout & Alignment Checks
- [ ] **Grid Precision**: Left/right edges of columns, cards, headers, and footers align cleanly along shared vertical axes.
- [ ] **Visual Rhythm**: No 3+ consecutive slides share the identical layout pattern.
- [ ] **Balanced Whitespace**: Neither overcrowded nor awkwardly lopsided.
- [ ] **Consistent Chrome**: Header height, title Y-position, divider line, source line, and slide number sit in the exact same coordinates across all content slides.

## 4. Data Visualization & Table Checks
- [ ] **Chart Labels Readable**: No colliding X-axis tick labels, no overlapping bar/line data labels, no legend obscuring data bars/lines, clean halos when labels cross bars or dashed benchmark lines.
- [ ] **Units & Sources Present**: Every numerical chart/table states units (`亿元`, `%`, `$M`, `x`) and cites its source (`资料来源：...` / `Source: ...`).
- [ ] **Table Formatting**: Numbers are right-aligned, text is left-aligned, total/summary rows are clearly distinguished.

## 5. Style Fidelity Checks
- [ ] **McKinsey (`mckinsey`)**: Action titles tell the complete story; restrained Navy + Blue + Gray palette; crisp hairlines instead of heavy boxes; clear "so-what" synthesis.
- [ ] **Enterprise Tech (`enterprise_tech`)**: Disciplined top/left accent without overusing red; structured high-clarity zoning; takeaway banner, RAG KPI strip, operational charts, and layered architecture stack look crisp and authoritative.
- [ ] **Brokerage (`brokerage`)**: Institutional Navy + Gold/Burgundy harmony; numbered exhibits (`图表1`, `表1`); dual-axis, football field, sensitivity heatmap, and comps exhibits look roadshow-ready; rigorous bottom sourcing.
- [ ] **Custom / Verbal Style**: Faithfully reflects the user's stated mood, palette, density, and visual cues without sacrificing executive legibility.
