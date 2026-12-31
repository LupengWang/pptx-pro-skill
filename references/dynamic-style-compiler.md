# Dynamic Style Compiler (Verbal / Reference → StyleToken)

Users do NOT have to pick from pre-built presets. Whenever a user describes a
style verbally (e.g., *"像苹果发布会那样极简高级"*, *"BCG那种清爽的咨询绿"*,
*"政府/国企稳重红金汇报风"*, *"互联网大厂产品评审活泼一点"*, *"类似高盛投行偏极简冷色调"*,
*"参考我发你的这张截图风格"*), compile their intent into a concrete `StyleToken`
JSON object following `references/styles/schema.json` BEFORE generating slides.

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
- `text_primary`: Body text (`#1E293B` on light; `#F1F5F9` on dark — never harsh `#000000` on pure white unless requested).
- `text_muted`: Captions, kickers, sources, axis labels (`#64748B` on light; `#94A3B8` on dark).
- `semantic`: `positive` (green/teal), `warning` (amber), `negative` (red/crimson).
- `chart_series`: Ordered list of 5–6 harmonious hex colors starting with `primary`, `secondary`, `accent`, then graded neutrals.

### Dimension 2: Typography (`typography`)
- Pick a clean **Latin + East Asian (CJK) font pair**:
  - *Modern Consulting / Corporate / Tech*: Latin `Arial` or `Calibri` + CJK `Noto Sans CJK SC` (Windows/Mac PowerPoint fallback: `Microsoft YaHei` / `PingFang SC` — note that LibreOffice on Linux renders `Noto Sans CJK SC` cleanly!).
  - *Editorial / Luxury / Classic IB*: Latin `Georgia` (titles) + `Arial` (body) + CJK `Noto Serif CJK SC` (titles) + `Noto Sans CJK SC` (body).
  - *Important Cross-Platform Rule*: Set `font_cjk` to `Noto Sans CJK SC` when verifying in Linux/LibreOffice environments, OR `Microsoft YaHei` / `PingFang SC` if the user explicitly mandates Windows/macOS corporate fonts (Linux LibreOffice falls back to Noto Sans CJK cleanly when `fontconfig` is configured, while PowerPoint on Windows/Mac picks the named font).
- Scale sizes coherently:
  - Consulting / Brokerage (information-rich): Title `19–20pt`, Section Header `13–14pt`, Body `10.5–11.5pt`, Table `9.5–10.5pt`, Footnote `8–8.5pt`.
  - Huawei / Tech Brief (structured high-density): Title `19–21pt`, Banner `11.5pt`, Card Title `12–13pt`, Body `10–11pt`, Table `9.5pt`, Footnote `8pt`.
  - Keynote / Pitch (low-density high-impact): Title `26–32pt`, Card Title `14–16pt`, Body `13–14pt`, Hero KPI `48–64pt`, Footnote `9pt`.

### Dimension 3: Header & Chrome Grammar (`chrome`)
Controls the structural "signature" of the slide:
- `top_accent_bar`: `false` (McKinsey clean), `true` with `0.06"` height (Huawei/Corporate), or `true` with `0.10"` (Government/Formal).
- `header_style`:
  - `"clean_rule"` — Kicker + Action Title + crisp thin bottom divider line (McKinsey / Bain / BCG).
  - `"accent_pill"` — Vertical colored pill on left of title + right section tracker + hairline divider (Huawei / Enterprise Tech).
  - `"double_tone_rule"` — Kicker + Thesis Title + full-width light rule with bold accent segment underneath (Brokerage / IB).
  - `"minimal_none"` — No divider line, pure typographic hierarchy (Keynote / Apple / Pitch).
- `title_mode`: `"action_title"` (full-sentence conclusion) vs `"headline"` (short punchy 3–8 word phrase).
- `show_kicker`: `true` / `false`
- `show_tracker`: `true` / `false` (top-right section breadcrumb)
- `show_footer_rule`: `true` / `false`
- `brand_label`: Text in bottom-right before page number (e.g. `"CONFIDENTIAL"`, `"内部公开"`, `"XX证券研究所"`, or `""`).
- `source_prefix`: `"资料来源："` (zh) or `"Source: "` (en).

### Dimension 4: Card & Component Styling (`components`)
- `card_style`:
  - `"flat_hairline"` — White/surface card with `0.75pt` border, sharp `0"` corner radius (McKinsey, Brokerage).
  - `"top_bar_card"` — Clean card with `2.5pt` colored top accent bar (McKinsey, Huawei).
  - `"header_band_card"` — Card with solid tinted/dark header bar + crisp body box (Huawei, Enterprise Architecture).
  - `"soft_rounded"` — Subtle `0.08"` rounded corners, filled surface, minimal/no border (Modern Tech, Internet Product, Keynote).
- `corner_radius`: `0.0` (sharp executive) to `0.10` (modern friendly). Never exceed `0.15` on large boxes.
- `table_style`:
  - `"horizontal_rules"` — Only horizontal hairlines, no vertical gridlines (McKinsey / Editorial).
  - `"institutional_zebra"` — Solid primary header + subtle alternating row shading + highlighted total row (Brokerage / Huawei).
  - `"minimal_dark"` — Dark surface rows with subtle bottom hairlines (Keynote Dark).

### Dimension 5: Density & Whitespace Budget (`layout`)
- `margin_x`: `0.55"` (high-density Huawei/Brokerage) to `0.80"` (airy Keynote).
- `header_height`: `1.15"`–`1.25"` (standard 2-line action title + kicker + rule) or `0.95"` (compact headline).
- `footer_height`: `0.45"`–`0.50"`.
- `gutter`: `0.22"` (dense) to `0.35"` (airy).
- `density`: `"high"` (Huawei/Brokerage), `"medium"` (McKinsey), `"low"` (Keynote/Pitch).

### Dimension 6: Data-Viz Style (`chart`)
- `grid_axis`: `"y"` (horizontal faint dashed/solid gridlines) or `"none"` (when direct labels replace gridlines).
- `highlight_mode`: `"focal_emphasis"` (gray out baseline, highlight 1–2 focal series — McKinsey) vs `"multi_series_institutional"` (Navy + Gold + Steel Blue — Brokerage) vs `"vibrant_dark"` (bright cyan/indigo on dark canvas — Keynote).
- `direct_labels`: `true` (strongly preferred for executive readability).
- `font_scale`: `1.0` (default) or `1.15` (keynote).

---

## Verbal Cue → Instant Compilation Cheat Sheet

Use this lookup table to rapidly compile common natural-language requests:

| User Verbal Description | Key Compiled Decisions |
| :--- | :--- |
| **"BCG / 贝恩风格"** | Base on `mckinsey`, swap `primary` to BCG Deep Forest Green (`#006B3F`) + `secondary` (`#17A34A`) or Bain Crimson (`#CC0000`) + Warm Charcoal (`#222222`), keep `"clean_rule"` & Action Titles. |
| **"政府/国企/党政汇报稳重风"** | Light canvas (`#FFFFFF`), Primary Deep Crimson (`#B81D24`), Secondary Imperial Gold (`#C49A3D`), `top_accent_bar: true` (`0.10"`), `"header_band_card"`, formal serif/sans mix (`Noto Serif CJK SC` titles + `Noto Sans CJK SC` body), structured 3-column / milestone layouts. |
| **"苹果发布会 / 极简高级风"** | Base on `keynote_dark` (or light variant: `#FBFBFD` canvas, `#1D1D1F` text, `#0071E3` accent), `"minimal_none"` header, `"soft_rounded"` bento cards, huge hero metrics (`56–72pt`), ultra-sparse copy (≤ 25 words/slide). |
| **"互联网大厂产品复盘 / 字节阿里腾讯风"** | Clean white/cool gray canvas (`#F7F8FA`), Primary Tech Blue (`#1664FF`) or Teal (`#00B2A9`), `"accent_pill"` header, `"soft_rounded"` cards (`corner_radius: 0.06`), high-clarity funnel/metric cards, crisp status tags. |
| **"高端奢侈品 / 杂志社论风 (Editorial)"** | Warm ivory canvas (`#FAF8F5`), Deep Espresso/Charcoal (`#1C1917`), Muted Terracotta or Champagne Gold (`#9A6B42`), Serif titles (`Georgia` / `Noto Serif CJK SC`), generous margins (`0.85"`), thin editorial rules, asymmetrical split layouts. |
| **"医疗健康 / 生命科学专业风"** | Pure white canvas, Clinical Teal (`#0E7490`) + Deep Navy (`#0F172A`) + Soft Mint surface (`#F0FDFA`), `"clean_rule"` header, crisp evidence tables & clinical timeline diagrams. |
| **"高盛 / 摩根士丹利投行风 (IB)"** | Base on `brokerage`, cool crisp palette: Ice Blue (`#7399C6`) + Deep IB Navy (`#00205B`) + Neutral Slate (`#4B5563`), `"double_tone_rule"`, `"institutional_zebra"` tables, Football Field & Comps exhibits. |
| **"复刻某张参考图 / 客户母版"** | If `.pptx`: run `python3 scripts/extract_style.py ref.pptx -o custom.json` and refine. If screenshot/PNG: visually extract exact hex colors, header bar style, card chrome, and font hierarchy into a `StyleToken` dict. |

---

## Validation Rule Before Writing Slides

Whenever you compile a custom verbal `StyleToken` (either as a Python `dict` or
saved `.json`), verify these 4 invariants:
1. Contrast between `text_primary` and `canvas` is unmistakably legible (dark ink on light canvas, or crisp near-white ink on dark canvas).
2. `cover_text` contrasts clearly with `cover_bg`.
3. `chart_series` has at least 4 distinct, colorblind-friendly colors that match the slide canvas (no dark-navy bars on a dark-obsidian slide!).
4. Both `font_latin` and `font_cjk` are explicitly populated.
