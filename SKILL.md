---
name: pptx-pro
description: >-
  End-to-end executive PPTX presentation creation, styling, data visualization,
  and visual QA engine. Use whenever the user asks to create, redesign, polish,
  or convert content into PowerPoint (.pptx) slides or decks — including
  McKinsey/MBB consulting decks, enterprise big-tech briefs (科技大厂风格),
  brokerage/equity research analysis slides, or any custom style described
  verbally or via reference images/templates.
---

# PPTX-Pro: Executive Slide Generation & Style System

Generate boardroom-ready `.pptx` presentations with consulting-grade storytelling,
high data-visualization density, exact visual hierarchy, proper CJK + Latin
typography, and closed-loop visual self-verification.

## Core Design Philosophy

1. **Content & Structure First, Code Second**: Never jump straight into writing
   slide code. Always design the storyline (SCQA / Pyramid Principle), slide
   blueprint, and visual rhythm before generating a single shape.
2. **Chart & Visual Ratio Discipline (30%–80% Rule)**:
   - **Deck-Level Chart Coverage**: Across all content slides (excluding Cover
     and Section Dividers), **30% to 80% of slides MUST feature substantive data
     charts or visual exhibits** (waterfall, combo bar+line, multi-series line
     trend, horizontal bar, grouped/stacked bar, scatter/bubble, donut
     breakdown, funnel, heatmap, valuation football field, radar, or layered
     architecture/matrix diagrams). Pure text/bullet slides must stay rare.
   - **Slide-Level Visual Area Ratio**: On every visual/chart slide, the chart
     or diagram itself should occupy **30% to 80% of the slide's safe content
     area** — never shrink charts into tiny postage stamps surrounded by walls
     of prose, and never crowd out titles/takeaways.
3. **Design-Token Driven Styling (Preset + Dynamic)**: Every deck is compiled
   against an explicit `StyleToken` JSON — either a flagship preset
   (`mckinsey`, `enterprise_tech`, `brokerage`, `keynote_dark`), an extracted
   corporate template (`extract_style.py`), or a **dynamically compiled custom
   token** synthesized from the user's verbal style description.
4. **Dual-Script Typography Discipline**: Always write both `<a:latin>` and
   `<a:ea>` (East Asian) font tags in OOXML so Chinese/Japanese/Korean text
   never falls back to default serif fonts (SimSun/宋体).
5. **Closed-Loop Render → Lint → Visual QA**: Never deliver a `.pptx` blindly.
   Always run automated structural & chart-ratio linting (`qa_inspector.py`),
   render slides to PNGs (`render_slides.py`), inspect the rendered images
   visually, and fix every defect before delivery.

---

## 6-Phase Execution Workflow

Follow these phases in order for every presentation task:

### Phase 1: Brief & Style Resolution

Determine 4 essentials (infer sensibly if obvious; ask briefly only if critically ambiguous):
- **Audience & Objective**: Executive decision? Business review? Technical architecture? Investor pitch? Industry research?
- **Slide Count & Language**: Target length and language (`zh`, `en`, or bilingual).
- **Style Source** — choose one of three paths:
  1. **Flagship Preset**: Load from `references/styles/`:
     - `mckinsey.json` — 麦肯锡 / MBB 咨询风格 (Read [style-presets.md](./references/style-presets.md))
     - `enterprise_tech.json` — 科技大厂风格，参考华为等头部科技大厂经营汇报与架构胶片规范 (Read [style-presets.md](./references/style-presets.md))
     - `brokerage.json` — 券商研报 / 投行分析风格 (Read [style-presets.md](./references/style-presets.md))
     - `keynote_dark.json` — 极简发布会 / 暗黑视觉风格
  2. **Verbal / Custom Style Description**: If the user describes a style verbally
     (e.g., *"像苹果发布会那样极简留白"*, *"BCG清新绿咨询风"*, *"政务汇报红金稳重风"*,
     *"互联网产品复盘轻松风"*), read [dynamic-style-compiler.md](./references/dynamic-style-compiler.md)
     and compile a complete `StyleToken` JSON before coding.
  3. **Reference `.pptx` or Reference Image**:
     - For an existing `.pptx` template/sample: run
       `python3 scripts/extract_style.py <input.pptx> -o custom_style.json`
       to extract colors, fonts, dimensions, and chrome geometry.
     - For a reference screenshot/image: visually inspect the image and compile
       its palette, typography, chrome, and card grammar into a `StyleToken` JSON
       using [dynamic-style-compiler.md](./references/dynamic-style-compiler.md).

### Phase 2: Storyline, Chart Allocation & Slide Blueprint

Draft a slide-by-slide blueprint before coding:
- **Horizontal Flow Test**: Read ONLY the slide titles from Slide 2 to the final
  slide. Together they should tell the complete executive story (**Action Titles /
  结论先行**).
- **Chart Ratio Check (30%–80%)**: Verify that **30%–80%** of planned content
  slides have a dedicated data chart or quantitative exhibit, and that each
  visual slide allocates **30%–80%** of its content area to visuals (see
  [layout-cookbook.md](./references/layout-cookbook.md)).
- **Layout Diversity Map**: Assign varied layout archetypes so no 3 consecutive
  slides share the exact same layout.
- **Data & Source Inventory**: Choose the right chart type for each analytical
  claim (avoid defaulting everything to plain bar charts!) and prepare explicit
  source citations.

### Phase 3: Environment Check

Ensure Python dependencies are available before generating:
```bash
python3 -c "import pptx, matplotlib, numpy, PIL" 2>/dev/null || pip install python-pptx matplotlib numpy pillow
```
For visual verification (Phase 5), check for LibreOffice (`soffice`) and Poppler (`pdftoppm`):
```bash
which soffice libreoffice pdftoppm
```
If LibreOffice is missing in a sandbox where installation is allowed, install
`libreoffice-impress` and `poppler-utils`. If rendering tools cannot be installed,
still run `scripts/qa_inspector.py` (pure Python, zero external binary dependencies).

### Phase 4: Build Charts & Assemble Deck

Use the bundled toolkit in `scripts/` (paths relative to this skill directory):

1. **Generate High-DPI Data Charts (`scripts/chart_studio.py` — 12 Chart Types)**:
   Use `ChartStudio(style)` for crisp 300-DPI transparent charts matched to the
   active `StyleToken` with automatic CJK font discovery:
   - `waterfall` — Profit / revenue / cost bridge
   - `combo_bar_line` — Dual-axis Revenue/Volume bar + YoY%/Margin line (with optional forecast shading)
   - `line_trend` — Multi-series trend curve with direct end labels & target/forecast band
   - `horizontal_bar` — Ranked horizontal bar with focal highlight & benchmark line
   - `grouped_bar` — Multi-period grouped column chart with optional CAGR callout
   - `stacked_100` — 100% composition stacked bar with direct segment percentages
   - `donut_breakdown` — Executive ring/donut mix chart with center hero metric
   - `scatter_quadrant` — 2D bubble/scatter positioning chart with quadrant crosshairs & direct labels
   - `funnel` — Conversion / pipeline funnel with stage-to-stage conversion rates
   - `heatmap_matrix` — Annotated sensitivity or multi-dimensional matrix heatmap (e.g., DCF WACC vs g)
   - `football_field` — Multi-method valuation range chart with current price line
   - `radar` — Multi-dimensional capability / competitive benchmark spider chart

2. **Build the `.pptx` with `scripts/deck_engine.py` (`DeckBuilder`)**:
   - Initialize: `deck = DeckBuilder(style="mckinsey")` (or `"enterprise_tech"`,
     `"brokerage"`, `"keynote_dark"`, a custom `.json` path, or a compiled Python `dict`).
   - Every slide uses the 16:9 precision grid (`13.333" × 7.5"`), safe content
     zone (`deck.content_rect()`), and automatic chrome (kicker, action title,
     subtitle/tracker, divider, source footnote, brand/confidentiality label, slide #).
   - Use native editable charts (`deck.add_native_chart(...)`) when the user
     explicitly requests editable Excel-backed PowerPoint charts; use `ChartStudio`
     for executive visual precision and advanced chart types.

### Phase 5: Automated QA & Visual Inspection Loop (Mandatory)

Never skip this phase! Run both programmatic QA and visual inspection:

1. **Run Structural, Overflow & Chart-Ratio QA**:
   ```bash
   python3 scripts/qa_inspector.py output.pptx
   ```
   Verify all metrics & diagnostics:
   - **Chart/Visual Slide Ratio** is within **30%–80%** (and per-slide visual area on visual slides is within **30%–80%**)
   - Zero bounding-box overlaps between sibling content elements
   - Zero canvas boundary clipping
   - Zero CJK text overflow warnings and zero missing `<a:ea>` font tags
   - Readable font sizes and clear contrast

2. **Render Slides to PNG + Contact Sheet**:
   ```bash
   python3 scripts/render_slides.py output.pptx --out-dir ./qa_renders --contact-sheet
   ```
   This produces `slide-01.png`, `slide-02.png`, ... and `contact_sheet.png`.

3. **Visually Inspect Rendered Images**:
   - Open `contact_sheet.png` first to evaluate visual/chart ratio, rhythm,
     color consistency, whitespace balance, and style fidelity across the deck.
   - Open individual `slide-XX.png` files using your image-viewing capability and
     check against [visual-qa-checklist.md](./references/visual-qa-checklist.md).

4. **Fix & Re-Verify**:
   - Fix any defect (add charts if visual ratio < 30%, enlarge undersized charts,
     tighten copy, adjust spacing) in the generator script, re-run generation +
     `qa_inspector.py` + `render_slides.py`, and re-inspect until clean.

### Phase 6: Clean Delivery

- Deliver the final `.pptx` file at the requested path.
- Remove temporary render folders/scratch PNGs unless the user asked to keep them.
- Briefly summarize the deck structure, chart coverage ratio, chosen/compiled
  style tokens, and any illustrative data assumptions.

---

## Reference Map (Load On Demand)

- **Flagship Style Playbooks** (McKinsey, Enterprise Tech, Brokerage, Keynote):
  [references/style-presets.md](./references/style-presets.md)
- **Verbal / Custom Style Compiler** (Translate any oral description or image into a `StyleToken`):
  [references/dynamic-style-compiler.md](./references/dynamic-style-compiler.md)
- **Layout Cookbook & Visual-Area Budgets** (14 non-bullet layouts + 30%–80% visual ratio targets):
  [references/layout-cookbook.md](./references/layout-cookbook.md)
- **Visual QA Checklist**:
  [references/visual-qa-checklist.md](./references/visual-qa-checklist.md)
- **Style Token Schema & Presets**:
  `references/styles/schema.json`, `mckinsey.json`, `enterprise_tech.json`, `brokerage.json`, `keynote_dark.json`
- **Executable Scripts**:
  - `scripts/deck_engine.py` — Design-token PPTX engine (`DeckBuilder`)
  - `scripts/chart_studio.py` — 300-DPI 12-type theme-matched chart generator (`ChartStudio`)
  - `scripts/qa_inspector.py` — Automated OOXML layout, typography & chart-ratio linter
  - `scripts/render_slides.py` — LibreOffice + Poppler slide PNG & contact sheet renderer
  - `scripts/extract_style.py` — Extract `StyleToken` JSON from an existing `.pptx`
- **Reference Example**:
  - `examples/demo_multi_style.py` — Working multi-style deck builder script
