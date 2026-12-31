# Flagship Slide Style Playbooks

Load this guide when creating slides in one of the flagship styles or blending
elements from them. Each flagship style also has a ready-to-load JSON token file
in `references/styles/<name>.json`.

> **Universal Chart Ratio Discipline**: Regardless of style, **30%–80% of content
> slides** in every deck should include substantive data charts or structured
> visual diagrams, and visual elements on chart slides should occupy **30%–80% of
> the safe content area**.

---

## 1. 麦肯锡 / MBB 咨询风格 (`mckinsey`)

**Best for**: Board strategy reviews, C-suite decision memos, market entry,
diagnostic audits, transformation roadmaps, consulting deliverables.

### Visual Identity & Philosophy
- **Core Ethos**: *Answer-First (结论先行)*, *Pyramid Principle (金字塔原理)*,
  *MECE (相互独立、完全穷尽)*, restraint, authority, high signal-to-noise ratio.
- **Color Palette**:
  - Canvas: Crisp Pure White (`#FFFFFF`), optional deep navy (`#051C2C`) for Cover & Section Dividers only.
  - Primary Ink / Brand: Deep McKinsey Navy (`#051C2C`)
  - Secondary / Analytical Accent: Electric Consulting Blue (`#0077C8` / `#2251FF`)
  - Highlight Accent (sparingly, for single key metric or callout): Cyan (`#00A9F4`) or Muted Amber (`#D97706`)
  - Neutrals: Slate (`#4A5568`), Muted Gray (`#718096`), Hairline Divider (`#D0D7DE`), Soft Tint Panel (`#F4F6F9`)
- **Typography**:
  - Latin: `Georgia` (serif optional for cover/titles) or `Arial` / `Calibri` (clean sans-serif for maximum cross-platform reliability).
  - Chinese (CJK): `Noto Sans CJK SC` / `Microsoft YaHei` / `PingFang SC`.
- **Header & Title Anatomy (CRITICAL)**:
  - **Kicker / Eyebrow** (top-left, 9–10pt, muted blue/slate): e.g. `02 | 市场竞争格局` or `MARKET DYNAMICS`.
  - **Action Title (结论式标题)**: 1–2 lines max (18–21pt Bold, Deep Navy). MUST state the **so-what / conclusion**, NOT a topic label!
    - BAD: *"中国新能源汽车市场分析"*
    - GOOD: *"2026年中国新能源渗透率突破52%，竞争焦点从增量扩张转向头部存量整合"*
  - **Hairline Rule**: Crisp `0.75pt–1.0pt` horizontal divider line directly under the title zone. No heavy thick colored header bars!
- **Slide Body & Chart Grammar**:
  - **Exhibit Left (58%–65%) + Synthesis Right (35%–42%)**: Primary data exhibit on left, 2–3 structured takeaways with bold lead-ins + bottom So-What callout on right.
  - **Signature Charts**: Waterfall / Bridge, Horizontal Ranked Bar (gray baseline + navy focal bar), Scatter/Bubble Positioning, 100% Stacked Mix, Multi-series Trend Line with end-labels.
  - **No Heavy Boxes/Shadows**: Prefer flat hairline borders (`0.75pt`), subtle top-accent bars (`2pt`), or pale tint panels (`#F4F6F9`).
- **Footer Anatomy**:
  - Left: `资料来源：...` / `Source: ...` (8–8.5pt muted gray) + footnote explanations.
  - Right: Confidentiality / deck title + crisp page number.

---

## 2. 科技大厂风格 (`enterprise_tech`)

*(设计美学参考华为等头部科技大厂的经营分析胶片与技术架构汇报规范，适用于通用科技企业、云与AI基础设施、ICT及大型数字化转型场景；默认不绑定任何特定公司品牌标识。)*

**Best for**: Executive business reviews (经营分析会), technical/product
architecture proposals, annual strategic planning (SP/BP), project governance,
delivery/program reviews, B2B enterprise solution pitches.

### Visual Identity & Philosophy
- **Core Ethos**: *"一页纸讲清一件事" (One-Page Executive Brief)*, structural
  engineering rigor, layered architecture thinking (底座 → 平台 → 使能 → 场景),
  high data clarity with disciplined visual zoning, action-oriented ownership.
- **Color Palette**:
  - Canvas: Clean White (`#FFFFFF`) or Ultra-Light Cool Gray (`#F7F8FA`)
  - Primary Accent: Disciplined Crimson Red (`#C7000B`) — used strictly for top-edge accent bar, title left vertical pill, key KPI highlights, and red-alert tags (never flood the whole slide in red!). Users may swap this to Tech Blue (`#165DFF`) or Teal (`#00A896`) via verbal style overrides.
  - Structural Anchor: Carbon Dark (`#1D2129`) & Industrial Slate (`#333B48`)
  - Secondary Tech Accent: Steel Blue (`#165DFF`) for platform/technical layers & comparison series.
  - Semantic Status (红黄绿灯): Success Green (`#009A29`), Warning Amber (`#E67700`), Risk Red (`#C7000B`).
  - Panels: Ice Gray (`#F4F6F9`), Border Gray (`#DCE0E6`).
- **Header & Title Anatomy**:
  - **Top Accent Strip**: Crisp thin top edge line (`0.06"` high) + left vertical pill beside the slide title.
  - **Title**: Direct, punchy conclusion (19–21pt Bold, `#1D2129`), paired with a top-right **Section Progress Tracker** (`经营总览 > 目标架构 > 行动计划`).
  - **Executive Takeaway Banner (核心观点横幅)**: Compact light-gray strip with bold left border stating the 1-sentence core takeaway / KPI delta of the page.
- **Slide Body & Chart Grammar**:
  - **Structured Modular Zoning**: Cleanly divide the slide into 2–4 labeled zones with high chart presence (40%–75% visual area).
  - **Signature Visuals**:
    - **一页纸经营看板 (1-Page Business Dashboard)**: Top KPI strip (红黄绿灯) + Bottom split (Achievement horizontal bar / Conversion funnel / Trend line chart + Top Issues & Owner action table).
    - **分层架构图 (Layered Architecture Stack)**: Horizontal stacked tiers (多元算力底座 → 数据与工程中台 → 模型使能层 → 行业场景应用) framed by vertical cross-cutting pillars (安全合规 / 智能运维).
    - **能力对标与趋势双图**: Multi-series operational trend line (SLA / 利用率 / 成本曲线) paired with Radar competitive benchmark or Funnel conversion exhibit.
    - **端到端闭环流程 (Chevron Flow)**: 4–5 numbered stages with clear inputs, actions, and deliverables.
- **Footer Anatomy**:
  - Left: Data source (`数据来源：...`) or project code.
  - Right: Confidentiality label (`内部公开`) + crisp page number.

---

## 3. 券商研报 / 投行分析胶片风格 (`brokerage`)

**Best for**: Equity research roadshows (卖方路演), industry deep-dives (行业深度报告),
company initiation reports, M&A/valuation decks, macro/strategy briefings,
investment committee (IC) memos.

### Visual Identity & Philosophy
- **Core Ethos**: *Data-First Institutional Credibility*, rigorous financial
  evidence, exact sourcing on every exhibit, clear investment thesis + risk
  disclosure, high-density charts & institutional financial tables.
- **Color Palette**:
  - Canvas: Pure White (`#FFFFFF`), Institutional Deep Navy (`#0F2B5B`) for Cover & Dividers.
  - Primary Institutional Navy: `#0F2B5B`
  - Secondary Analytical Blue: `#2B5B9E`
  - Institutional Accent: Champagne Gold (`#B8860B`) OR Research Burgundy (`#8B1E3F`).
  - Neutral / Table Chrome: Header Navy (`#0F2B5B`) with white text, Zebra Alt Row (`#F5F7FA`), Highlight Summary Row (`#EBF1F8`), Hairline Border (`#CBD5E1`), Text Dark (`#1E293B`), Muted Caption (`#64748B`).
- **Header & Title Anatomy**:
  - **Section Breadcrumb + Thesis Title**: Top kicker (`第一章：行业周期与盈利弹性`) + Thesis Title (18–20pt Bold, `#0F2B5B`) + double-tone underline (Navy rule + Gold short accent bar).
  - **Optional Rating / Snapshot Pill** (top-right): e.g., `买入（维持）| 目标价 48.5元`.
- **Slide Body & Chart Grammar**:
  - **High Chart Density (60%–80% of content slides)**: Brokerage roadshows are visually data-driven!
  - **Dual-Exhibit Row (65%–75% slide visual area)**: Two side-by-side numbered exhibits (`图表1：营业收入及增速预测` + `图表2：估值足球场` or `敏感性热力图`), with a crisp analytical takeaway & risk box below.
  - **Signature Charts**: Dual-Axis Revenue+YoY Combo (with lighter/shaded forecast bars for `2026E–2028E`), Valuation Football Field (with current price dashed line), DCF Sensitivity Heatmap (`WACC × 永续增长率`), 100% Stacked Revenue/Segment Mix, Institutional Peer Comps Table.
  - **Mandatory Numbered Exhibits**: Every chart or table carries a formal numbered caption (`图表1：...` / `表1：...`) and explicit units (`亿元`, `%`, `元/股`).
- **Footer Anatomy**:
  - Left: Rigorous sourcing (`资料来源：Wind，公司公告，XXX研究所测算`).
  - Right: Report category + Page number.

---

## 4. 极简发布会 / 暗黑视觉风格 (`keynote_dark`) — Bonus Preset

**Best for**: Product launches, keynote speeches, AI/tech demos, brand vision
presentations, TED-style storytelling.

### Visual Identity & Philosophy
- **Core Ethos**: One big idea per slide, dramatic visual contrast, generous
  negative space (40%–55%), huge hero numbers, luminous charts on dark canvas.
- **Color Palette**: Deep Obsidian Canvas (`#0B0F19`), Elevated Surface (`#151C2C`),
  Crisp White Text (`#F8FAFC`), Muted Silver (`#94A3B8`), Electric Accent (`#38BDF8` / `#818CF8`), Subtle Border (`#26334D`).
- **Body**: Giant hero metrics (`48–64pt`), clean rounded bento cards, crisp glowing data curves/donuts/bars on dark background, minimal footer.
