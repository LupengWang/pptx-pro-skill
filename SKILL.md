---
name: pptx-pro
description: >-
  End-to-end executive PPTX presentation creation, styling, data visualization,
  and visual QA engine. Use whenever the user asks to create, redesign, polish,
  or convert content into PowerPoint (.pptx) slides or decks — including
  McKinsey/MBB consulting decks, Huawei/enterprise tech briefs, brokerage/equity
  research analysis slides, or any custom style described verbally or via
  reference images/templates.
---

# PPTX-Pro: Executive Slide Generation & Style System

Generate boardroom-ready `.pptx` presentations with consulting-grade storytelling,
exact visual hierarchy, publication-quality charts, proper CJK + Latin typography,
and closed-loop visual self-verification.

## Core Design Philosophy

1. **Content & Structure First, Code Second**: Never jump straight into writing
   slide code. Always design the storyline (SCQA / Pyramid Principle), slide
   blueprint, and visual rhythm before generating a single shape.
2. **Design-Token Driven Styling (Preset + Dynamic)**: Every deck is compiled
   against an explicit `StyleToken` JSON — either a flagship preset
   (`mckinsey`, `huawei`, `brokerage`, `keynote_dark`), an extracted corporate
   template (`extract_style.py`), or a **dynamically compiled custom token**
   synthesized from the user's verbal style description.
3. **Zero "Wall of Text"**: Every slide must have a clear visual anchor (chart,
   structured table, matrix, architecture stack, timeline, or KPI cards) and
   follow strict text capacity budgets. Never repeat the same layout 3+ slides
   in a row.
4. **Dual-Script Typography Discipline**: Always write both `<a:latin>` and
   `<a:ea>` (East Asian) font tags in OOXML so Chinese/Japanese/Korean text
   never falls back to default serif fonts (SimSun/宋体).
5. **Closed-Loop Render → Lint → Visual QA**: Never deliver a `.pptx` blindly.
   Always run automated structural linting (`qa_inspector.py`), render slides
   to PNGs (`render_slides.py`), inspect the rendered images visually, and fix
   every overlap, clipping, contrast, or spacing flaw before delivery.

---

## 6-Phase Execution Workflow

Follow these phases in order for every presentation task:

### Phase 1: Brief & Style Resolution

Determine 4 essentials (infer sensibly if obvious; ask briefly only if critically ambiguous):
- **Audience & Objective**: Executive decision? Technical review? Investor pitch? Industry research?
- **Slide Count & Language**: Target length and language (`zh`, `en`, or bilingual).
- **Style Source** — choose one of three paths:
  1. **Flagship Preset**: Load from `references/styles/`:
     - `mckinsey.json` — 麦肯锡 / MBB 咨询风格 (Read [style-presets.md](./references/style-presets.md))
     - `huawei.json` — 华为 / 科技大厂胶片风格 (Read [style-presets.md](./references/style-presets.md))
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

### Phase 2: Storyline & Slide Blueprint

Draft a slide-by-slide plan (in your scratchpad or briefly confirmed with the user for large decks):
- **Horizontal Flow Test**: Read ONLY the slide titles from Slide 2 to the final
  slide. Together they should tell the complete executive story (especially for
  McKinsey, Huawei, and Brokerage styles where **Action Titles / 结论先行** are mandatory).
- **Layout Diversity Map**: Assign a distinct layout archetype to each slide from
  [layout-cookbook.md](./references/layout-cookbook.md) (Cover, Executive Summary,
  KPI Dashboard, Chart + Takeaway, Comparison Table, 2×2 Matrix, Layered
  Architecture, Process/Chevron Flow, Roadmap/Timeline, Valuation/Financial Exhibit,
  Two-Column Synthesis, etc.).
- **Data & Source Inventory**: Identify every chart type (native editable chart vs.
  300-DPI Matplotlib exhibit) and footnote/source attribution.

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

1. **Generate High-DPI Exhibits (when advanced charts are needed)**:
   Use `scripts/chart_studio.py` (`ChartStudio(style)`) for consulting/financial charts
   that native PowerPoint handles poorly or inconsistently:
   - Waterfall / Bridge (`waterfall`)
   - Dual-Axis Revenue + Margin Combo (`combo_bar_line`)
   - Horizontal Ranked Bar with Direct Labels & Benchmark (`horizontal_bar`)
   - 100% Stacked Composition Bar (`stacked_100`)
   - Grouped Column with Growth/Delta Callouts (`grouped_bar`)
   - Valuation Football Field (`football_field`)
   - Radar / Multi-Dimensional Comparison (`radar`)
   - All charts automatically inherit the active `StyleToken` colors, use 300 DPI
     transparent backgrounds, and auto-detect installed CJK fonts.

2. **Build the `.pptx` with `scripts/deck_engine.py` (`DeckBuilder`)**:
   - Initialize: `deck = DeckBuilder(style="mckinsey")` (or pass a path to a
     custom `.json` file or a Python `dict` compiled in Phase 1).
   - Every slide uses the 16:9 precision grid (`13.333" × 7.5"`), safe content
     zone (`deck.content_rect()`), and automatic chrome (kicker, action title,
     subtitle/tracker, divider, source footnote, brand/confidentiality label, slide #).
   - Use native editable charts (`deck.add_native_chart(...)`) when the user
     explicitly wants editable Excel-backed charts for simple bar/line/pie data;
     use `ChartStudio` PNGs when precision financial/consulting visual polish
     (waterfall, football field, dual-axis, tight CJK annotations) matters most.

### Phase 5: Automated QA & Visual Inspection Loop (Mandatory)

Never skip this phase! Run both programmatic QA and visual inspection:

1. **Run Structural & Overflow QA**:
   ```bash
   python3 scripts/qa_inspector.py output.pptx
   ```
   Inspect all `FAIL` and `WARN` diagnostics:
   - Bounding-box overlaps between sibling content elements
   - Shapes extending outside slide bounds or colliding with header/footer zones
   - CJK-aware text overflow estimates (text taller than its box)
   - Missing `<a:ea>` East Asian font tags on CJK text
   - Font sizes below readability floors (`< 9pt` body, `< 7.5pt` footnotes)

2. **Render Slides to PNG + Contact Sheet**:
   ```bash
   python3 scripts/render_slides.py output.pptx --out-dir ./qa_renders --contact-sheet
   ```
   This produces `slide-01.png`, `slide-02.png`, ... and `contact_sheet.png`.

3. **Visually Inspect Rendered Images**:
   - Open `contact_sheet.png` first to evaluate overall rhythm, color consistency,
     whitespace balance, and style fidelity across the entire deck.
   - Open individual `slide-XX.png` files (especially dense charts, tables,
     matrices, and architecture diagrams) using your image-viewing capability and
     check against [visual-qa-checklist.md](./references/visual-qa-checklist.md).

4. **Fix & Re-Verify**:
   - Fix any visual defect (tighten copy, widen column, adjust font size, refine
     chart margins, rebalance whitespace) directly in the generator script,
     re-run generation + `qa_inspector.py` + `render_slides.py`, and re-inspect
     until every slide passes cleanly.

### Phase 6: Clean Delivery

- Deliver the final `.pptx` file at the requested path.
- Remove temporary render folders/scratch PNGs unless the user asked to keep them.
- Briefly summarize the deck structure, chosen/compiled style tokens, and any
  assumptions made (e.g., illustrative placeholder figures clearly marked).

---

## Reference Map (Load On Demand)

- **Flagship Style Playbooks** (McKinsey, Huawei, Brokerage, Keynote):
  [references/style-presets.md](./references/style-presets.md)
- **Verbal / Custom Style Compiler** (Translate any oral description or image into a `StyleToken`):
  [references/dynamic-style-compiler.md](./references/dynamic-style-compiler.md)
- **Layout Cookbook & Capacity Budgets** (14 non-bullet layouts + CJK/Latin density limits):
  [references/layout-cookbook.md](./references/layout-cookbook.md)
- **Visual QA Checklist**:
  [references/visual-qa-checklist.md](./references/visual-qa-checklist.md)
- **Style Token Schema & Presets**:
  `references/styles/schema.json`, `mckinsey.json`, `huawei.json`, `brokerage.json`, `keynote_dark.json`
- **Executable Scripts**:
  - `scripts/deck_engine.py` — Design-token PPTX engine (`DeckBuilder`)
  - `scripts/chart_studio.py` — 300-DPI theme-matched chart generator (`ChartStudio`)
  - `scripts/qa_inspector.py` — Automated OOXML layout & typography linter
  - `scripts/render_slides.py` — LibreOffice + Poppler slide PNG & contact sheet renderer
  - `scripts/extract_style.py` — Extract `StyleToken` JSON from an existing `.pptx`
- **Reference Example**:
  - `examples/demo_multi_style.py` — Working multi-style deck builder script
