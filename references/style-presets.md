# Flagship Slide Style Playbooks

Load this guide when creating slides in one of the flagship styles or blending
elements from them. Each flagship style also has a ready-to-load JSON token file
in `references/styles/<name>.json`.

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
  - Chinese (CJK): `Noto Sans CJK SC` / `Microsoft YaHei` / `PingFang SC` (Medium/Bold for Action Titles, Regular for body).
- **Header & Title Anatomy (CRITICAL)**:
  - **Kicker / Eyebrow** (top-left, 9–10pt uppercase/tracked or Chinese section tag, muted blue/slate): e.g. `02 | 市场竞争格局` or `MARKET DYNAMICS`.
  - **Action Title (结论式标题)**: 1–2 lines max (18–21pt Bold, Deep Navy). MUST state the **so-what / conclusion**, NOT a topic label!
    - BAD: *"中国新能源汽车市场分析"*
    - GOOD: *"2026年中国新能源渗透率突破52%，竞争焦点从增量扩张转向头部存量整合"*
  - **Hairline Rule**: Crisp `0.75pt–1.0pt` horizontal divider line directly under the title zone. No heavy thick colored header bars!
- **Slide Body Grammar**:
  - **Whitespace**: 25%–35% open breathing room.
  - **No Heavy Boxes/Shadows**: Avoid rounded colorful boxes with drop shadows. Prefer flat hairline borders (`0.75pt`), subtle top-accent bars (`2pt`), or pale tint panels (`#F4F6F9`).
  - **Left Exhibit, Right Synthesis** (classic 62% / 38% split): Chart/table on left, 2–3 structured takeaways with bold lead-in phrases on right.
  - **Bottom "So-What" Callout Strip** (optional): Thin left-accent bar (`3pt` Navy/Blue) on pale gray tint summarizing the single executive implication.
- **Footer Anatomy**:
  - Left: `资料来源：...` / `Source: ...` (8–8.5pt muted gray) + footnote explanations.
  - Right: Confidentiality / deck title + crisp page number.
- **Data-Viz Rules**:
  - Gray-out baseline series (`#CBD5E1` / `#94A3B8`), highlight ONLY the focal series in Deep Navy (`#051C2C`) or Consulting Blue (`#0077C8`).
  - Direct data labels on bars/points; hide redundant Y-axis & gridlines whenever direct labels make values explicit.
  - Include CAGR / Delta callout annotations (`+18.4% CAGR`, `+4.2pp`) where trend matters.

---

## 2. 华为 / 科技大厂胶片风格 (`huawei`)

**Best for**: Executive business reviews (经营分析会), technical/product
architecture proposals, 5-year strategic planning (SP/BP), project governance,
delivery/program reviews, B2B solution pitches.

### Visual Identity & Philosophy
- **Core Ethos**: *"一页纸讲清一件事" (One-Page Executive Brief)*, structural
  engineering rigor, layered architecture thinking (底座 → 平台 → 使能 → 场景),
  high information density with crystal-clear visual zoning, action-oriented ownership.
- **Color Palette**:
  - Canvas: Clean White (`#FFFFFF`) or Ultra-Light Cool Gray (`#F7F8FA`)
  - Primary Brand: Huawei Signature Red (`#C7000B`) — used with discipline for top-bar accent, section badges, key KPI highlights, and critical alert tags (never flood the whole slide in red!).
  - Structural Anchor: Carbon Dark (`#1D2129`) & Industrial Slate (`#333B48`)
  - Secondary Tech Accent: Steel Blue (`#165DFF` / `#2B5AED`) for technical layers / neutral positive indicators.
  - Semantic Status (红黄绿灯): Success Green (`#00B42A`), Warning Amber (`#FF7D00`), Risk Red (`#C7000B`).
  - Panels: Ice Gray (`#F2F3F5`), Border Gray (`#DCE0E6`).
- **Header & Title Anatomy**:
  - **Top Red Accent Strip**: Crisp thin top edge line (`0.06"` high, `#C7000B`) or left red vertical pill beside the slide title.
  - **Title**: Direct, punchy, structured conclusion or thesis (19–22pt Bold, `#1D2129`), paired with an optional right-aligned **Section Progress Pill / Tracker** (`现状洞察 > 架构方案 > 实施路径`).
  - **Executive Takeaway Banner (核心观点横幅)**: Often placed right below the header — a compact light-gray or soft-red-tinted strip with a bold `#C7000B` left border stating the 1-sentence core takeaway / core KPI delta of the page.
- **Slide Body Grammar**:
  - **Structured Zoning**: Divide the slide cleanly into 2–4 well-labeled modular zones with crisp dark or light-tinted header bars (`#1D2129` or `#E8ECF2` headers).
  - **Signature Layouts**:
    - **分层架构图 (Layered Architecture Stack)**: Horizontal stacked tiers (e.g., 基础设施底座 → 数据与AI中台 → 业务使能层 → 行业场景应用) with vertical cross-cutting pillars on the left/right (e.g., 安全合规 / 运维治理).
    - **一页纸经营看板 (1-Page Business Dashboard)**: Top KPI strip (目标 vs 实际 vs 达成率 + 红黄绿灯) + Bottom split (Trend chart left + Top 3 Issues & Actions table right with Owner/Deadline).
    - **端到端流程/闭环 (End-to-End Chevron Flow)**: 4–5 numbered stages with clear inputs, key actions, and deliverables under each chevron.
  - **Information Density**: Higher than McKinsey (15%–25% whitespace), but NEVER messy — rely on strict grid alignment, bold keyword headers (`【核心突破】`, `【关键卡点】`), and scannable 1-line bullets.
- **Footer Anatomy**:
  - Left: Confidentiality level (`内部公开` / `机密`) or project code + source.
  - Right: Slide number in clean bold tabular numeral.

---

## 3. 券商研报 / 投行分析胶片风格 (`brokerage`)

**Best for**: Equity research roadshows (卖方路演), industry deep-dives (行业深度报告),
company initiation reports, M&A/valuation decks, macro/strategy briefings,
investment committee (IC) memos.

### Visual Identity & Philosophy
- **Core Ethos**: *Data-First Institutional Credibility*, rigorous financial
  evidence, exact sourcing on every exhibit, clear investment thesis + risk
  disclosure, clean high-density financial tables & multi-series charts.
- **Color Palette**:
  - Canvas: Pure White (`#FFFFFF`), Institutional Deep Navy (`#0F2B5B`) for Cover & Dividers.
  - Primary Institutional Navy: `#0F2B5B`
  - Secondary Analytical Blue: `#2B5B9E`
  - Institutional Accent: Champagne Gold / Ochre (`#B8860B` / `#C59B27`) OR Research Burgundy (`#8B1E3F`) — classic brokerage contrast pair with deep navy!
  - Neutral / Table Chrome: Header Navy (`#0F2B5B`) with white text, Zebra Alt Row (`#F5F7FA`), Highlight Summary Row (`#EBF1F8`), Hairline Border (`#CBD5E1`), Text Dark (`#1E293B`), Muted Caption (`#64748B`).
- **Header & Title Anatomy**:
  - **Section Breadcrumb + Thesis Title**: Top kicker (`第一章：行业周期与盈利弹性` / `EQUITY RESEARCH`) + Action/Thesis Title (18–20pt Bold, `#0F2B5B`) + thin double-tone underline (Navy primary + Gold short accent segment).
  - **Optional Rating / Snapshot Pill** (top-right on company slides): e.g., `买入（维持） | 目标价 48.5元`.
- **Slide Body Grammar**:
  - **Exhibit-Centric Pairings**:
    - *Dual-Exhibit Row*: Two side-by-side charts (e.g., `图表1：营业收入及增速` + `图表2：毛利率与净利率趋势`), each with its own formal exhibit title bar (`图表X：...（单位：亿元，%）`) and bottom source line, plus a concise 2–3 bullet analytical takeaway strip underneath or beside.
    - *Financial Forecast / Peer Comps Table*: Clean institutional table with Navy header, right-aligned numerals (`12.4%`, `1,284.5`, `18.2x`), bold highlighted subject company or CAGR/Avg row, muted footnotes below.
    - *Valuation Football Field / Sensitivity Matrix*: Horizontal range bars comparing DCF, P/E, EV/EBITDA, and 52-week trading range with a vertical dashed "Current Price" line.
  - **Mandatory Numbered Exhibits**: Every chart or table carries a numbered caption (`图表1：...` / `表1：...` or `Exhibit 1: ...`) and explicit unit (`单位：亿元、%`).
- **Footer Anatomy**:
  - Left: Mandatory rigorous sourcing (`资料来源：Wind，公司公告，XXX证券研究所测算`) + subtle compliance note (`详见末页免责声明` on cover/summary).
  - Right: Firm/Report short title + Page number.
- **Data-Viz Rules**:
  - Dual-axis combo charts (bars for revenue/volume in Navy `#0F2B5B`, line for YoY% or margin in Gold `#C59B27` or Burgundy `#8B1E3F`) are the signature visual!
  - Always show explicit units on axes or exhibit title; mark forecast years (`2026E`, `2027E`, `2028E`) with lighter shade or hatched/translucent bars and a subtle vertical separator line between actuals and estimates.

---

## 4. 极简发布会 / 暗黑视觉风格 (`keynote_dark`) — Bonus Preset

**Best for**: Product launches, keynote speeches, AI/tech demos, brand vision
presentations, TED-style storytelling.

### Visual Identity & Philosophy
- **Core Ethos**: One big idea per slide, dramatic visual contrast, generous
  negative space (45%–60%), huge hero numbers, zero clutter.
- **Color Palette**: Deep Obsidian Canvas (`#0B0F19`), Elevated Surface (`#151C2C`),
  Crisp White Text (`#F8FAFC`), Muted Silver (`#94A3B8`), Electric Accent (`#38BDF8` or `#818CF8`), Subtle Border (`#243047`).
- **Title Style**: Short, evocative headline (26–36pt Bold) rather than dense consulting paragraphs.
- **Body**: Giant hero metrics (`56–72pt`), clean bento cards (max 3–4 per slide), crisp glowing/bright data lines on dark charts, minimal footer.
