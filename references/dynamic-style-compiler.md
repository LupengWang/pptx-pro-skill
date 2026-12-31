# Dynamic Style Compiler (Verbal / Reference → StyleToken)

Users do NOT have to pick from pre-built presets. Whenever a user describes a
style verbally (e.g., *"像苹果发布会那样极简高级"*, *"BCG那种清爽的咨询绿"*,
*"科技大厂偏向冷静深蓝风"*, *"政府/国企稳重红金汇报风"*, *"互联网大厂产品评审活泼一点"*,
*"高盛投行偏极简冷色调"*, *"参考我发你的这张截图风格"*), compile their intent
into a concrete `StyleToken` JSON object following `references/styles/schema.json`
BEFORE generating slides.

---

## How the 6-Dimension Style Compiler Works

Translate any verbal prompt (or reference image) across these **6 orthogonal dimensions**:

### Dimension 1: Color System (`palette`)
Always enforce **60-30-10 discipline** and WCAG AA text contrast (≥ 4.5:1 for body text):
- `canvas`: Slide background (`#FFFFFF` light, `#F8F9FA` warm/cool paper, `#0B0F19` dark mode).
- `cover_bg`: Cover & section divider background (dark primary brand color for authority, or light canvas for ultra-minimalist editorial styles).
- `primary`: Main brand/structural ink (titles, table headers, primary chart series).
- `secondary`: Supporting brand color (subheaders, secondary chart series, accent tags).
- `accent`: High-attention highlight (used on ≤ 10% of slide area: KPI numbers, callout strips, critical trend line).
- `surface`: Card/panel subtle fill (`#F4F6F9` on light canvas; `#161E2E` on dark canvas).
- `surface_alt`: Zebra table row / secondary panel tint.
- `border`: Crisp hairline divider (`#D8DEE6` on light; `#28354D` on dark).
- `text_primary`: Body text (`#1E293B` on light; `#F1F5F9` on dark).
- `text_muted`: Captions, kickers, sources, axis labels (`#64748B` on light; `#94A3B8` on dark).
- `semantic`: `positive` (green/teal), `warning` (amber), `negative` (red/crimson).
- `chart_series`: Ordered list of 5–6 harmonious hex colors starting with `primary`, `secondary`, `accent`, then graded neutrals.

### Dimension 2: Typography (`typography`)
- Pick a clean **Latin + East Asian (CJK) font pair**:
  - *Modern Consulting / Enterprise Tech / Brokerage*: Latin `Arial` or `Calibri` + CJK `Noto Sans CJK SC` (or `Microsoft YaHei` / `PingFang SC` if mandated).
  - *Editorial / Luxury / Formal*: Latin `Georgia` (titles) + `Arial` (body) + CJK `Noto Serif CJK SC` (titles) + `Noto Sans CJK SC` (body).
- Scale sizes coherently:
  - Consulting / Brokerage (information-rich): Title `19–20pt`, Section Header `12.5–13pt`, Body `10–11pt`, Table `9.2–10pt`, Footnote `8–8.5pt`.
  - Enterprise Tech (structured high-density): Title `19–21pt`, Banner `11pt`, Card Title `12–13pt`, Body `10–11pt`, Table `9.5pt`, Footnote `8pt`.
  - Keynote / Pitch (low-density high-impact): Title `26–32pt`, Card Title `14–16pt`, Body `12–14pt`, Hero KPI `48–64pt`, Footnote `9pt`.

### Dimension 3: Header & Chrome Grammar (`chrome`)
Controls the structural "signature" of the slide:
- `top_accent_bar`: `false` (McKinsey clean), `true` with `0.06"` height (Enterprise Tech), or `true` with `0.10"` (Government/Formal).
- `header_style`:
  - `"clean_rule"` — Kicker + Action Title + crisp thin bottom divider line (McKinsey / Bain / BCG).
  - `"accent_pill"` — Vertical colored pill on left of title + right section tracker + hairline divider (Enterprise Tech / Big Tech).
  - `"double_tone_rule"` — Kicker + Thesis Title + full-width light rule with bold accent segment underneath (Brokerage / IB).
  - `"minimal_none"` — No divider line, pure typographic hierarchy (Keynote / Apple / Pitch).
- `title_mode`: `"action_title"` (full-sentence conclusion) vs `"headline"` (short punchy 3–8 word phrase).
- `show_kicker` / `show_tracker` / `show_footer_rule` / `brand_label` / `source_prefix`.

### Dimension 4: Card & Component Styling (`components`)
- `card_style`:
  - `"flat_hairline"` — White/surface card with `0.75pt` border, sharp `0"` corner radius (McKinsey, Brokerage).
  - `"top_bar_card"` — Clean card with `2.5pt` colored top accent bar (McKinsey, Enterprise Tech).
  - `"header_band_card"` — Card with solid tinted/dark header bar + crisp body box (Enterprise Tech Architecture).
  - `"soft_rounded"` — Subtle `0.06"–0.08"` rounded corners, filled surface, minimal border (Modern Internet / Keynote).
- `table_style`: `"horizontal_rules"` | `"institutional_zebra"` | `"minimal_dark"`.

### Dimension 5: Density & Visual Ratio Budget (`layout`)
- `margin_x`: `0.55"` (high-density Enterprise Tech / Brokerage) to `0.80"` (airy Keynote).
- `header_height`: `1.12"`–`1.24"`.
- `footer_height`: `0.44"`–`0.50"`.
- `gutter`: `0.22"` (dense) to `0.34"` (airy).
- **Universal Visual Ratio Target**: Keep **30%–80%** of content slides backed by data charts/visual diagrams, and size charts to fill **30%–80%** of each visual slide's content area.

### Dimension 6: Data-Viz Style (`chart`)
- `grid_axis`: `"y"` (horizontal faint dashed/solid gridlines) or `"none"` (when direct labels replace gridlines).
- `highlight_mode`: `"focal_emphasis"` (gray out baseline, highlight 1–2 focal series — Consulting) vs `"multi_series_institutional"` (Navy + Gold + Steel Blue — Brokerage/Enterprise) vs `"vibrant_dark"` (luminous accents on dark canvas — Keynote).
- `direct_labels`: `true` (strongly preferred for executive readability).

---

## Verbal Cue → Instant Compilation Cheat Sheet

| User Verbal Description | Key Compiled Decisions |
| :--- | :--- |
| **"BCG / 贝恩风格"** | Base on `mckinsey`, swap `primary` to BCG Deep Forest Green (`#006B3F`) + `secondary` (`#17A34A`) or Bain Crimson (`#CC0000`) + Warm Charcoal (`#222222`), keep `"clean_rule"` & Action Titles. |
| **"科技大厂（参考华为风格）"** | Use `enterprise_tech` preset directly (`#C7000B` disciplined accent + `#1D2129` carbon dark + `#165DFF` steel blue, `"accent_pill"`, `"header_band_card"`, layered architecture + RAG KPI dashboard). |
| **"科技大厂（偏冷静科技蓝/云厂商风）"** | Base on `enterprise_tech`, swap `primary` from crimson to Deep Tech Blue (`#165DFF`) + `accent` Cyan (`#0EA5E9`), keep `"accent_pill"`, top bar, KPI strip, and layered architecture stack. |
| **"政府/国企/党政汇报稳重风"** | Light canvas (`#FFFFFF`), Primary Deep Crimson (`#B81D24`), Secondary Imperial Gold (`#C49A3D`), `top_accent_bar: true` (`0.10"`), `"header_band_card"`, serif titles + sans body. |
| **"苹果发布会 / 极简高级风"** | Base on `keynote_dark` (or light variant: `#FBFBFD` canvas, `#1D1D1F` text, `#0071E3` accent), `"minimal_none"` header, `"soft_rounded"` bento cards, huge hero metrics (`56–72pt`). |
| **"互联网大厂产品复盘风"** | Cool light gray canvas (`#F7F8FA`), Primary Tech Blue (`#1664FF`) or Teal (`#00B2A9`), `"accent_pill"` header, `"soft_rounded"` cards, funnel/retention/trend charts. |
| **"高端奢侈品 / 杂志社论风"** | Warm ivory canvas (`#FAF8F5`), Deep Espresso (`#1C1917`), Champagne Gold (`#9A6B42`), Serif titles (`Georgia` / `Noto Serif CJK SC`), generous margins (`0.85"`), thin rules. |
| **"高盛 / 摩根士丹利投行风 (IB)"** | Base on `brokerage`, cool crisp palette: Ice Blue (`#7399C6`) + Deep IB Navy (`#00205B`) + Neutral Slate (`#4B5563`), `"double_tone_rule"`, Football Field & Sensitivity Heatmap exhibits. |
| **"复刻某张参考图 / 客户母版"** | If `.pptx`: run `python3 scripts/extract_style.py ref.pptx -o custom.json`. If screenshot/PNG: visually extract hex colors, chrome, card style, and font hierarchy into a `StyleToken` dict. |

---

## Validation Rule Before Writing Slides

Whenever you compile a custom verbal `StyleToken` (Python `dict` or `.json`), verify:
1. Contrast between `text_primary` and `canvas` is unmistakably legible (≥ 4.5:1).
2. `cover_text` contrasts clearly with `cover_bg`.
3. `chart_series` has at least 4 distinct colors suited to the slide canvas (no dark bars on dark canvas!).
4. Both `font_latin` and `font_cjk` are explicitly populated.
