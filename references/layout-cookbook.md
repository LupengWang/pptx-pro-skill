# Executive Layout Cookbook & Capacity Budgets

Never build a deck of identical "Title + 5 Bullets" slides. Select the layout
that matches the **logical relationship** of the content, and vary layouts across
consecutive slides (never repeat the same layout more than 2 times in a row).

All coordinates below assume a standard 16:9 canvas (`13.333" × 7.5"`) with
standard safe content zone:
- `left = 0.60"`, `right = 12.73"` (`width = 12.13"`)
- `top = 1.35"`, `bottom = 6.95"` (`height = 5.60"`)
*(Adjust slightly per active `StyleToken` margins via `deck.content_rect()`.)*

---

## The 14 Signature Layout Archetypes

| # | Layout Archetype | Logical Relationship | Best Styles | Visual Anatomy |
| :--- | :--- | :--- | :--- | :--- |
| 1 | **Executive Cover** | Opening framing | All | Full-bleed dark/brand canvas or clean editorial split, strong geometric accent, large title (32–40pt), subtitle, presenter/date metadata. |
| 2 | **Section Divider** | Chapter transition | All | High-contrast chapter number (`01`), bold section title, 1-line agenda preview or active chapter highlight. |
| 3 | **Executive Summary / One-Pager** | Top-down synthesis | McKinsey, Huawei, Brokerage | Top Takeaway Banner (`0.85"` high) + 3–4 KPI cards (`1.35"` high) + 3 structured pillar columns below (`3.0"` high). |
| 4 | **Exhibit Left + Synthesis Right (62/38)** | Data proves thesis | McKinsey, Brokerage | Left `7.4"`: chart or financial table with exhibit caption. Right `4.4"`: 3 numbered takeaways with bold lead-ins + bottom callout. |
| 5 | **Dual Exhibit + Bottom Takeaway** | Compare two metrics/trends | Brokerage, McKinsey | Top `4.1"`: Two side-by-side charts (`5.9"` each) with formal numbered titles (`图表1`, `图表2`). Bottom `1.2"`: Synthesized key takeaways bar. |
| 6 | **KPI Dashboard + Action Table** | Performance tracking & governance | Huawei, Corporate | Top row: 4 KPI metric cards (value + delta + 红黄绿灯 status badge). Bottom: Left trend chart (`5.2"`) + Right structured issue/action table (`6.6"`). |
| 7 | **3-Column / 4-Column Insight Cards** | MECE pillars / drivers | All | Equal-width columns with bold header bands or top accent bars, concise focal metric or keyword per column, max 3 short bullets per card. |
| 8 | **Layered Architecture Stack** | Platform / system blueprint | Huawei, Tech | 3–5 horizontal stacked layers (Base → Platform → Enablement → Application) with crisp pill sub-modules + optional vertical side pillars (Security / Governance). |
| 9 | **2×2 Strategic Matrix** | Trade-off / positioning | McKinsey, Strategy | Clean axes with directional arrows + 4 quadrant panels with bold quadrant archetypes and concise items/bubbles. |
| 10 | **Process / Chevron Value Chain** | Sequential workflow (3–5 steps) | Huawei, McKinsey | Top row of connected chevron arrows (`01 → 02 → 03 → 04`) + aligned detail cards underneath (Owner, Key Actions, Output). |
| 11 | **Timeline / Phased Roadmap** | Execution over time | Huawei, McKinsey | Horizontal milestone spine (Q1–Q4 or Phase 1–3) with milestone nodes, swimlanes or workstream bars, and deliverable badges. |
| 12 | **Financial / Peer Comparison Table** | Multi-entity numerical comparison | Brokerage, McKinsey | Crisp full-width institutional table (5–8 cols, 5–9 rows), right-aligned numbers, zebra striping, highlighted subject/average row, concise takeaway callout below. |
| 13 | **Before/After or Two-Column Contrast** | Problem vs Solution / Old vs New | All | Balanced 2-column split (`5.9"` each) with distinct semantic header accents (Muted Slate "现状痛点" vs Brand Primary "目标方案") and bridging arrow. |
| 14 | **Hero Metric / Bento Showcase** | High-impact narrative / keynote | Keynote, Pitch | Giant hero number (`56–72pt`) + 2–3 spacious rounded bento cards, 45%+ whitespace, ultra-crisp visual focus. |

---

## Strict Text Capacity Budgets (Anti-Overflow Rules)

Exceeding these limits causes visual clutter or text-box overflow. **Edit prose ruthlessly** to fit!

| Slide Element | Chinese (CJK) Limit | English Limit | Font Size Range |
| :--- | :--- | :--- | :--- |
| **Action Title** | 20–36 字 (≤ 2 lines) | 12–22 words (≤ 2 lines) | `18–21pt` Bold |
| **Kicker / Eyebrow** | 4–14 字 (1 line) | 2–6 words (1 line) | `9–10pt` Bold |
| **Executive Takeaway Banner** | 35–65 字 (≤ 2 lines) | 18–32 words (≤ 2 lines) | `11–12pt` |
| **Card Title** | 6–14 字 (1 line) | 3–6 words (1 line) | `12–13.5pt` Bold |
| **Card Body Bullet** | 12–24 字/条 (≤ 3–4 bullets) | 8–16 words/bullet (≤ 3–4 bullets) | `10–11pt` |
| **Table Cell** | 4–16 字 (1–2 lines max) | 2–8 words (1–2 lines max) | `9–10.5pt` |
| **Footnote / Source** | 15–55 字 (1 line) | 8–28 words (1 line) | `8–8.5pt` |

### Golden Spacing & Alignment Rules
1. **Minimum Margins**: Never place text closer than `0.50"` to left/right edges or inside the header/footer chrome zones.
2. **Consistent Gutters**: Maintain `0.20"–0.30"` gaps between adjacent cards, charts, and columns.
3. **Internal Padding**: Every bordered or tinted box must have at least `0.10"–0.15"` internal margin (`margin_left/right/top/bottom`) so text never kisses a border.
4. **Bold Lead-Ins**: In consulting and enterprise cards, format bullets as **`粗体核心词`：精炼阐释** (or **`Bold Lead-in`: concise proof**) so executives can scan the slide in 5 seconds.
5. **No Orphan Lines or Tiny Text**: Never shrink body text below `9pt` just to cram extra sentences in — instead, tighten the prose or split into two slides!
