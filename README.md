# PPTX-Pro — Cross-Agent Executive PPTX Skill

A portable, self-contained **Agent Skill** (`SKILL.md` + style playbooks + dynamic verbal style compiler + Python PPTX/Chart/QA/Render toolkit) that equips any AI coding agent (Antigravity, Claude Code, OpenAI Codex, Cursor, Windsurf, Gemini CLI, etc.) with boardroom-grade `.pptx` presentation generation capabilities.

> 一套跨 Agent 可移植的专业级 PPTX 生成 Skill：**预制旗舰风格（麦肯锡 / 华为 / 券商研报 / 极简暗黑）+ 口头自然语言实时编译任意风格 + 已有母版提取 + 300-DPI 主题同步图表 + CJK 零乱码引擎 + 自动化 QA 与视觉渲染闭环**。

---

## Visual Showcase（实测样例截图）

All slides below were generated directly by `examples/demo_multi_style.py`, passed `scripts/qa_inspector.py --strict` (`FAIL=0, WARN=0`), and rendered via `scripts/render_slides.py`.

### 1. 麦肯锡 / MBB 咨询风格 (`mckinsey`)
Answer-first action titles, deep navy & consulting blue focal emphasis, hairline cards, waterfall profit bridge, and 2×2 strategic matrix.

![McKinsey Style Overview](examples/screenshots/mckinsey_overview.png)

| Waterfall Profit Bridge + Synthesis | 2×2 Strategic Priority Matrix |
| :---: | :---: |
| ![McKinsey Waterfall](examples/screenshots/mckinsey_slide02_waterfall.png) | ![McKinsey 2x2 Matrix](examples/screenshots/mckinsey_slide03_matrix.png) |

---

### 2. 华为 / 科技大厂胶片风格 (`huawei`)
Structured high-clarity zoning, disciplined red top bar & title accent pill, executive takeaway banner, RAG KPI dashboard, governance table, and layered architecture stack.

![Huawei Style Overview](examples/screenshots/huawei_overview.png)

| One-Page Executive Dashboard (KPI + Governance) | Layered Architecture Stack (底座-中台-使能-场景) |
| :---: | :---: |
| ![Huawei Dashboard](examples/screenshots/huawei_slide02_dashboard.png) | ![Huawei Architecture](examples/screenshots/huawei_slide03_architecture.png) |

---

### 3. 券商研报 / 投行分析风格 (`brokerage`)
Institutional navy & champagne gold double-tone headers, rating/target-price badge, numbered dual-axis combo chart with forecast shading, valuation football field, and peer comps table.

![Brokerage Style Overview](examples/screenshots/brokerage_overview.png)

| Dual Exhibits (Revenue+YoY Combo & Valuation Football Field) | Institutional Peer Comps & Valuation Matrix |
| :---: | :---: |
| ![Brokerage Dual Exhibits](examples/screenshots/brokerage_slide02_exhibits.png) | ![Brokerage Comps Table](examples/screenshots/brokerage_slide03_comps.png) |

---

### 4. 口头描述动态编译风格 (`dynamic verbal style` — 无需预制)
Compiled on the fly from a natural-language prompt (*"像 BCG 咨询那种清新森林绿风格，页面干练有高级感，带一个季度落地路线图"*) via `references/dynamic-style-compiler.md` with zero pre-built JSON required.

![Dynamic Verbal Style Overview](examples/screenshots/verbal_bcg_green_overview.png)

---

## Key Capabilities

1. **Flagship Style Presets** (`references/styles/`):
   - `mckinsey.json` — 麦肯锡 / MBB 咨询风格
   - `huawei.json` — 华为 / 科技大厂胶片风格
   - `brokerage.json` — 券商研报 / 投行分析风格
   - `keynote_dark.json` — 极简发布会暗黑风格
2. **Dynamic Verbal Style Compiler** (`references/dynamic-style-compiler.md`):
   - Users do **not** need to pick a preset. Any verbal description (*"BCG清新森林绿"*, *"政务汇报稳重红金"*, *"苹果发布会极简风"*, *"互联网大厂产品复盘"*) or reference screenshot is compiled on the fly across 6 dimensions (Palette, Typography, Header/Footer Chrome, Components, Density, Data-Viz) into a valid `StyleToken` JSON.
3. **Existing Corporate Template Extraction** (`scripts/extract_style.py`):
   - Reverse-engineer any existing `.pptx` deck/template into a reusable `StyleToken` JSON.
4. **Zero-Defect CJK + Closed-Loop Visual QA**:
   - Explicitly writes `<a:latin>`, `<a:ea>`, and `<a:cs>` OOXML font tags so Chinese/CJK never falls back to SimSun (宋体).
   - Strips default OOXML AutoShape drop shadows for razor-sharp rendering in both PowerPoint and LibreOffice.
   - Automated structural & overflow linter (`scripts/qa_inspector.py`) + LibreOffice/Poppler PNG & contact-sheet renderer (`scripts/render_slides.py`).

---

## Directory Structure

```text
pptx-pro/
├── SKILL.md                             # Main skill entrypoint (Agent Skills standard)
├── README.md                            # Showcase & cross-agent installation guide
├── references/
│   ├── style-presets.md                 # Playbooks for McKinsey, Huawei, Brokerage, Keynote
│   ├── dynamic-style-compiler.md        # Verbal / image -> StyleToken 6-dimension compiler
│   ├── layout-cookbook.md               # 14 non-bullet layout archetypes & CJK/EN budgets
│   ├── visual-qa-checklist.md           # Visual inspection rubric
│   └── styles/
│       ├── schema.json                  # StyleToken JSON Schema
│       ├── mckinsey.json
│       ├── huawei.json
│       ├── brokerage.json
│       └── keynote_dark.json
├── scripts/
│   ├── deck_engine.py                   # Design-token PPTX engine (DeckBuilder + Rect grid)
│   ├── chart_studio.py                  # 300-DPI theme-matched Matplotlib chart generator
│   ├── qa_inspector.py                  # Automated OOXML overlap/overflow/CJK QA linter
│   ├── render_slides.py                 # LibreOffice -> PDF -> PNG + contact sheet renderer
│   └── extract_style.py                 # Reverse-engineer existing .pptx -> StyleToken JSON
└── examples/
    ├── demo_multi_style.py              # End-to-end 4-style reference generator
    └── screenshots/                     # Rendered visual QA screenshots for all 4 styles
```

---

## Installing on Other Agents

Because `pptx-pro` follows the open **Agent Skills (`SKILL.md`)** convention with zero proprietary tool lock-in, clone or copy this folder into your Agent's skills directory:

| Agent / Platform | Target Directory |
| :--- | :--- |
| **Antigravity** | `.agents/skills/pptx-pro/` (workspace) or `~/.gemini/config/skills/pptx-pro/` (global) |
| **Claude Code** | `.claude/skills/pptx-pro/` (project) or `~/.claude/skills/pptx-pro/` (user) |
| **OpenAI Codex CLI** | `.agents/skills/pptx-pro/` or `~/.codex/skills/pptx-pro/` |
| **Cursor / Windsurf** | `.agents/skills/pptx-pro/` or `.cursor/skills/pptx-pro/` |
| **Gemini CLI / OpenClaw** | `~/.gemini/skills/pptx-pro/` or configured skills path |

### Runtime Prerequisites

```bash
pip install python-pptx matplotlib numpy pillow

# Optional (recommended for Phase 5 visual self-inspection):
# Linux:  sudo apt-get install libreoffice-impress poppler-utils fonts-noto-cjk
# macOS:  brew install --cask libreoffice && brew install poppler
```

### Quick Test

```bash
python3 examples/demo_multi_style.py ./demo_outputs
python3 scripts/qa_inspector.py --strict ./demo_outputs/demo_mckinsey.pptx
python3 scripts/render_slides.py ./demo_outputs/demo_mckinsey.pptx --out-dir ./qa_renders --contact-sheet
```
