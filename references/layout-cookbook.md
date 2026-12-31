# Executive Layout Cookbook & Visual-Ratio Budgets

Never build a deck of text-heavy "Title + 5 Bullets" slides. Select the layout
that matches the **logical relationship** of the content, keep **30%–80% of
content slides backed by data charts or visual exhibits**, and size charts to
occupy **30%–80% of the safe content area** on visual slides.

All coordinates assume a 16:9 canvas (`13.333" × 7.5"`) with standard safe
content zone (`deck.content_rect()`):
- `left = 0.55"–0.62"`, `width = 12.1"–12.2"`
- `top = 1.26"–1.38"`, `height = 5.60"–5.75"`

---

## The 30%–80% Chart & Visual Allocation Rule

| Metric | Target Range | Why It Matters |
| :--- | :--- | :--- |
| **Deck-Level Chart Slide Ratio** (`chart_slides / content_slides`) | **30% – 80%** | Below 30% feels like a Word doc pasted into slides; above 80% on long decks can lack strategic framing/roadmaps. Aim for **50%–75%** on analytical/executive decks. |
| **Slide-Level Visual Area Ratio** (`visual_area / content_area`) | **30% – 80%** | Below 30% makes charts tiny and unreadable from across a boardroom; above 80% squeezes out synthesis takeaways and breathing room. |
| **Chart Type Variety** | **≥ 3 distinct chart types per 5+ slide deck** | Never use only vertical bar charts. Match chart form to data logic: composition → `donut_breakdown` / `stacked_100`; bridge → `waterfall`; trend → `line_trend` / `combo_bar_line`; ranking → `horizontal_bar`; 2D positioning → `scatter_quadrant`; conversion → `funnel`; sensitivity → `heatmap_matrix`; valuation → `football_field`; capability → `radar`. |

---

## The 14 Signature Layout Archetypes

| # | Layout Archetype | Visual Area Target | Logical Relationship | Best Styles | Visual Anatomy |
| :--- | :--- | :---: | :--- | :--- | :--- |
| 1 | **Executive Cover** | — | Opening framing | All | Full-bleed dark/brand canvas or clean editorial split, geometric accent, large title (32–40pt), subtitle, metadata. |
| 2 | **Section Divider** | — | Chapter transition | All | High-contrast chapter number (`01`), bold section title, optional right agenda tracker. |
| 3 | **Exhibit Left + Synthesis Right (62/38)** | **55%–68%** | Data proves thesis | McKinsey, Brokerage, Tech | Left `7.4"`: crisp data chart (`waterfall`, `scatter_quadrant`, `line_trend`, `grouped_bar`) with exhibit header. Right `4.4"`: numbered takeaways + So-What callout. |
| 4 | **Dual Exhibit + Bottom Takeaway** | **65%–78%** | Compare two metrics/views | Brokerage, McKinsey, Tech | Top `4.1"`: Two side-by-side charts (`combo_bar_line` + `football_field`, `donut_breakdown` + `line_trend`, `funnel` + `radar`). Bottom `1.2"`: Synthesized key takeaways strip. |
| 5 | **KPI Dashboard + Chart & Action Table** | **40%–55%** | Performance tracking & governance | Enterprise Tech | Top: Takeaway Banner + 4 RAG KPI cards. Bottom: Left chart (`horizontal_bar` / `funnel` / `line_trend`, `48%–54%` width) + Right governance action table. |
| 6 | **Full-Width Chart + Top/Bottom Strip** | **60%–75%** | Complex trend / sensitivity | Brokerage, McKinsey | Full-width hero exhibit (`heatmap_matrix`, multi-series `line_trend`, `stacked_100`) paired with a compact executive callout strip or 3 micro-insights below. |
| 7 | **Chart + Structured Table Hybrid** | **45%–60%** | Visual overview + exact figures | Brokerage, Enterprise Tech | Left `52%`: chart (`stacked_100` / `heatmap_matrix` / `donut_breakdown`). Right `48%`: clean institutional data table with highlighted summary row. |
| 8 | **Layered Architecture Stack** | **70%–80%** | Platform / system blueprint | Enterprise Tech | 3–5 horizontal stacked tiers (Base → Platform → Enablement → Application) with sub-module pills + vertical side pillars (Security / Governance). |
| 9 | **2×2 Strategic Matrix** | **70%–80%** | Trade-off / positioning | McKinsey, Strategy | Clean axis labels + 4 structured quadrant panels (or use `scatter_quadrant` when quantitative X/Y coordinates exist!). |
| 10 | **Process / Chevron Value Chain** | **65%–75%** | Sequential workflow (3–5 steps) | Enterprise Tech, McKinsey | Top connected chevron arrows (`01 → 02 → 03 → 04`) + aligned detail cards & deliverables underneath. |
| 11 | **Timeline / Phased Roadmap** | **60%–75%** | Execution over time | All | Horizontal milestone spine with time nodes + structured phase cards below. |
| 12 | **Financial / Peer Comparison Table** | **55%–70%** | Multi-entity numerical comparison | Brokerage, McKinsey | Full-width institutional table (5–8 cols, 5–8 rows), right-aligned numbers, highlighted target/average rows + 3 takeaway cards below. |
| 13 | **Executive Summary / One-Pager** | **35%–50%** | Top-down synthesis | All | Top Takeaway Banner + 3–4 KPI metric cards + 3 MECE pillar cards (or mini trend chart + 2 synthesis columns). |
| 14 | **Hero Metric / Bento Showcase** | **45%–65%** | High-impact narrative | Keynote Dark | Giant hero number (`56–72pt`) + luminous chart or 2–3 rounded bento cards, generous negative space. |

---

## Strict Text Capacity Budgets (Anti-Overflow Rules)

Exceeding these limits crowds out charts and causes text-box overflow. **Edit prose ruthlessly** to fit!

| Slide Element | Chinese (CJK) Limit | English Limit | Font Size Range |
| :--- | :--- | :--- | :--- |
| **Action Title** | 20–36 字 (≤ 2 lines) | 12–22 words (≤ 2 lines) | `18–21pt` Bold |
| **Kicker / Eyebrow** | 4–14 字 (1 line) | 2–6 words (1 line) | `9–10pt` Bold |
| **Executive Takeaway Banner** | 35–65 字 (≤ 2 lines) | 18–32 words (≤ 2 lines) | `11–12pt` |
| **Card Title** | 6–14 字 (1 line) | 3–6 words (1 line) | `12–13.5pt` Bold |
| **Card Body Bullet** | 12–24 字/条 (≤ 3–4 bullets) | 8–16 words/bullet (≤ 3–4 bullets) | `10–11pt` |
| **Table Cell** | 4–16 字 (1–2 lines max) | 2–8 words (1–2 lines max) | `9–10.5pt` |
| **Footnote / Source** | 15–55 字 (1 line) | 8–28 words (1 line) | `8–8.5pt` |
