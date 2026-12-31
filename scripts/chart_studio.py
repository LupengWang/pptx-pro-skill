#!/usr/bin/env python3
"""
PPTX-Pro Chart Studio: Theme-Synchronized 300-DPI Executive Chart Generator.

Generates crisp, transparent-background charts matched to any StyleToken
(McKinsey, Huawei, Brokerage, Keynote Dark, or custom verbally compiled styles)
with automatic CJK font discovery so Chinese labels never render as boxes.

Supported consulting & financial exhibits:
- waterfall        : Bridge / profit / revenue walk
- combo_bar_line   : Dual-axis Revenue/Volume bar + YoY%/Margin line (with optional forecast shading)
- horizontal_bar   : Ranked horizontal bar with focal highlight & benchmark line
- grouped_bar      : Multi-period grouped column chart with optional CAGR callout
- stacked_100      : 100% composition stacked bar with direct segment percentages
- football_field   : Brokerage / IB valuation range chart with current price line
- radar            : Multi-dimensional capability / competitive benchmark spider chart
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

import matplotlib
matplotlib.use("Agg")
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
import numpy as np

from deck_engine import blend_hex, is_dark_color, load_style


def _configure_cjk_font() -> str:
    """Discover the best available CJK sans-serif font on Linux/macOS/Windows."""
    preferred = [
        "Noto Sans CJK SC",
        "Noto Sans CJK JP",
        "Microsoft YaHei",
        "PingFang SC",
        "Hiragino Sans GB",
        "Source Han Sans SC",
        "WenQuanYi Zen Hei",
        "SimHei",
        "DejaVu Sans",
    ]
    installed = {f.name for f in fm.fontManager.ttflist}
    chosen = "DejaVu Sans"
    for name in preferred:
        if name in installed:
            chosen = name
            break
    plt.rcParams["font.sans-serif"] = [chosen, "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    return chosen


class ChartStudio:
    """Theme-synchronized 300-DPI chart factory."""

    def __init__(self, style: Union[str, Path, Dict[str, Any]] = "mckinsey") -> None:
        self.style = load_style(style)
        self.pal = self.style["palette"]
        self.chart_cfg = self.style.get("chart", {})
        self.dpi = int(self.chart_cfg.get("dpi", 300))
        self.dark = is_dark_color(self.pal["canvas"])
        self.font_name = _configure_cjk_font()

        self.ink = self.pal["text_primary"]
        self.muted = self.pal["text_muted"]
        self.border = self.pal["border"]
        self.series = self.pal["chart_series"]

    def _new_fig(self, figsize: Tuple[float, float]) -> Tuple[Any, Any]:
        fig, ax = plt.subplots(figsize=figsize, dpi=self.dpi)
        fig.patch.set_alpha(0.0)
        ax.patch.set_alpha(0.0)
        return fig, ax

    def _clean_axes(self, ax: Any, show_y_grid: bool = False, hide_y_axis: bool = False) -> None:
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["bottom"].set_color(self.border)
        ax.spines["bottom"].set_linewidth(0.9)
        if hide_y_axis:
            ax.spines["left"].set_visible(False)
            ax.yaxis.set_visible(False)
        else:
            ax.spines["left"].set_color(self.border)
            ax.spines["left"].set_linewidth(0.8)
            ax.tick_params(axis="y", colors=self.muted, labelsize=9, length=0)
        ax.tick_params(axis="x", colors=self.ink, labelsize=9.5, length=0, pad=6)
        if show_y_grid:
            ax.yaxis.grid(True, linestyle="--", linewidth=0.6, color=self.border, alpha=0.75)
            ax.set_axisbelow(True)
        else:
            ax.grid(False)

    def _save(self, fig: Any, output_path: Union[str, Path]) -> Path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        fig.tight_layout(pad=0.6)
        fig.savefig(str(out), dpi=self.dpi, transparent=True, bbox_inches="tight", pad_inches=0.08)
        plt.close(fig)
        return out

    # -----------------------------------------------------------------------
    # 1. Waterfall / Bridge Chart (McKinsey / CFO Signature)
    # -----------------------------------------------------------------------

    def waterfall(
        self,
        labels: Sequence[str],
        values: Sequence[float],
        output_path: Union[str, Path],
        total_indices: Optional[Sequence[int]] = None,
        unit: str = "",
        figsize: Tuple[float, float] = (7.2, 4.0),
    ) -> Path:
        fig, ax = self._new_fig(figsize)
        n = len(labels)
        totals = set(total_indices if total_indices is not None else [0, n - 1])
        pos_c = self.pal["semantic"]["positive"]
        neg_c = self.pal["semantic"]["negative"]
        tot_c = self.pal["primary"]

        bottoms: List[float] = []
        heights: List[float] = []
        colors: List[str] = []
        running = 0.0

        for i, v in enumerate(values):
            if i in totals:
                bottoms.append(0.0)
                heights.append(v)
                colors.append(tot_c)
                running = v
            else:
                if v >= 0:
                    bottoms.append(running)
                    heights.append(v)
                    colors.append(pos_c)
                else:
                    bottoms.append(running + v)
                    heights.append(abs(v))
                    colors.append(neg_c)
                running += v

        x = np.arange(n)
        bar_w = 0.54
        ax.bar(x, heights, bottom=bottoms, width=bar_w, color=colors, edgecolor="none", zorder=3)

        # Connector hairlines
        cum = 0.0
        for i, v in enumerate(values):
            cum = v if i in totals else cum + v
            if i < n - 1:
                ax.plot([x[i] + bar_w / 2, x[i + 1] - bar_w / 2], [cum, cum],
                        color=self.border, linestyle="--", linewidth=0.8, zorder=2)

        max_top = max(b + h for b, h in zip(bottoms, heights))
        pad = max(1.0, max_top * 0.03)
        for i, (b, h, v) in enumerate(zip(bottoms, heights, values)):
            lbl = f"{v:,.1f}{unit}" if i in totals else f"{v:+,.1f}{unit}"
            ax.text(x[i], b + h + pad, lbl, ha="center", va="bottom",
                    fontsize=9.5, fontweight="bold", color=colors[i])

        ax.set_xticks(x)
        ax.set_xticklabels(labels, fontsize=9.2, color=self.ink)
        ax.set_ylim(0, max_top * 1.18)
        self._clean_axes(ax, show_y_grid=False, hide_y_axis=True)
        return self._save(fig, output_path)

    # -----------------------------------------------------------------------
    # 2. Dual-Axis Combo Bar + Line Chart (Brokerage / Research Signature)
    # -----------------------------------------------------------------------

    def combo_bar_line(
        self,
        categories: Sequence[str],
        bar_values: Sequence[float],
        line_values: Sequence[float],
        bar_label: str,
        line_label: str,
        output_path: Union[str, Path],
        bar_unit: str = "",
        line_unit: str = "%",
        forecast_start_idx: Optional[int] = None,
        figsize: Tuple[float, float] = (6.6, 3.9),
    ) -> Path:
        fig, ax1 = self._new_fig(figsize)
        x = np.arange(len(categories))
        bar_w = 0.52

        bar_primary = self.series[0]
        bar_forecast = blend_hex(bar_primary, "#FFFFFF" if not self.dark else "#000000", 0.42)
        line_color = self.pal["accent"] if self.pal["accent"] != bar_primary else self.series[1]

        bar_colors = [
            bar_forecast if (forecast_start_idx is not None and i >= forecast_start_idx) else bar_primary
            for i in range(len(categories))
        ]
        bars = ax1.bar(x, bar_values, width=bar_w, color=bar_colors, label=bar_label, zorder=3)

        if forecast_start_idx is not None and 0 < forecast_start_idx < len(categories):
            ax1.axvline(forecast_start_idx - 0.5, color=self.muted, linestyle=":", linewidth=1.0, zorder=2)

        bar_max = max(bar_values) if bar_values else 1
        ax1.set_ylim(0, bar_max * 1.28)
        self._clean_axes(ax1, show_y_grid=True, hide_y_axis=False)
        ax1.set_xticks(x)
        ax1.set_xticklabels(categories, fontsize=9, color=self.ink)

        for xi, bv in zip(x, bar_values):
            ax1.text(xi, bv + bar_max * 0.025, f"{bv:,.1f}", ha="center", va="bottom",
                     fontsize=8.5, fontweight="bold", color=self.ink)

        ax2 = ax1.twinx()
        ax2.spines["top"].set_visible(False)
        ax2.spines["left"].set_visible(False)
        ax2.spines["bottom"].set_visible(False)
        ax2.spines["right"].set_color(self.border)
        ax2.tick_params(axis="y", colors=self.muted, labelsize=8.5, length=0)

        ax2.plot(x, line_values, color=line_color, marker="o", markersize=5.5,
                 linewidth=2.3, label=line_label, zorder=5)
        lmin, lmax = min(line_values), max(line_values)
        span = max(5.0, lmax - lmin)
        ax2.set_ylim(min(0, lmin - span * 0.25), lmax + span * 0.40)

        halo = dict(boxstyle="round,pad=0.14", facecolor=self.pal["canvas"], edgecolor="none", alpha=0.88)
        for xi, lv in zip(x, line_values):
            ax2.text(xi, lv + span * 0.085, f"{lv:.1f}{line_unit}", ha="center", va="bottom",
                     fontsize=8.5, fontweight="bold", color=line_color, bbox=halo, zorder=6)

        # Unified top legend
        h1, l1 = ax1.get_legend_handles_labels()
        h2, l2 = ax2.get_legend_handles_labels()
        ax1.legend(
            h1 + h2,
            [f"{bar_label} ({bar_unit})" if bar_unit else bar_label, f"{line_label} ({line_unit})" if line_unit else line_label],
            loc="upper left",
            bbox_to_anchor=(0.0, 1.13),
            ncol=2,
            frameon=False,
            fontsize=8.8,
            labelcolor=self.ink,
        )
        return self._save(fig, output_path)

    # -----------------------------------------------------------------------
    # 3. Horizontal Ranked Bar (McKinsey Focal Emphasis)
    # -----------------------------------------------------------------------

    def horizontal_bar(
        self,
        labels: Sequence[str],
        values: Sequence[float],
        output_path: Union[str, Path],
        highlight_indices: Optional[Sequence[int]] = None,
        benchmark: Optional[float] = None,
        benchmark_label: Optional[str] = None,
        unit: str = "",
        figsize: Tuple[float, float] = (6.8, 4.0),
    ) -> Path:
        fig, ax = self._new_fig(figsize)
        y = np.arange(len(labels))
        hl = set(highlight_indices if highlight_indices is not None else [0])
        muted_bar = "#CBD5E1" if not self.dark else "#334155"
        colors = [self.pal["primary"] if i in hl else muted_bar for i in range(len(labels))]

        ax.barh(y, values, height=0.58, color=colors, edgecolor="none", zorder=3)
        ax.invert_yaxis()
        vmax = max(values) if values else 1.0
        halo = dict(boxstyle="round,pad=0.10", facecolor=self.pal["canvas"], edgecolor="none", alpha=0.90)

        for i, v in enumerate(values):
            ax.text(v + vmax * 0.02, i, f"{v:,.1f}{unit}", va="center", ha="left",
                    fontsize=9.5, fontweight="bold" if i in hl else "normal",
                    color=self.pal["primary"] if i in hl else self.ink, bbox=halo, zorder=5)

        if benchmark is not None:
            ax.axvline(benchmark, color=self.pal["accent"], linestyle="--", linewidth=1.3, zorder=4)
            ax.text(benchmark, -0.58, benchmark_label or f"基准 {benchmark}{unit}",
                    ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=self.pal["accent"])

        ax.set_yticks(y)
        ax.set_yticklabels(labels, fontsize=9.5, color=self.ink)
        ax.set_xlim(0, vmax * 1.24)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["bottom"].set_visible(False)
        ax.spines["left"].set_color(self.border)
        ax.xaxis.set_visible(False)
        ax.tick_params(axis="y", length=0, pad=6)
        return self._save(fig, output_path)

    # -----------------------------------------------------------------------
    # 4. Grouped Column Chart with Optional CAGR Callout
    # -----------------------------------------------------------------------

    def grouped_bar(
        self,
        categories: Sequence[str],
        series_dict: Dict[str, Sequence[float]],
        output_path: Union[str, Path],
        unit: str = "",
        cagr_label: Optional[str] = None,
        figsize: Tuple[float, float] = (6.8, 4.0),
    ) -> Path:
        fig, ax = self._new_fig(figsize)
        x = np.arange(len(categories))
        n_ser = len(series_dict)
        total_w = 0.72
        bw = total_w / max(1, n_ser)
        all_vals: List[float] = []

        for idx, (s_name, s_vals) in enumerate(series_dict.items()):
            all_vals.extend(s_vals)
            offset = (idx - (n_ser - 1) / 2.0) * bw
            col = self.series[idx % len(self.series)]
            ax.bar(x + offset, s_vals, width=bw * 0.90, color=col, label=s_name, zorder=3)
            for xi, v in zip(x + offset, s_vals):
                ax.text(xi, v + max(s_vals) * 0.02, f"{v:,.1f}", ha="center", va="bottom",
                        fontsize=8.2, fontweight="bold", color=self.ink)

        vmax = max(all_vals) if all_vals else 1.0
        ax.set_ylim(0, vmax * 1.25)
        ax.set_xticks(x)
        ax.set_xticklabels(categories, fontsize=9.2, color=self.ink)
        self._clean_axes(ax, show_y_grid=(self.chart_cfg.get("grid_axis", "y") != "none"),
                         hide_y_axis=(self.chart_cfg.get("grid_axis", "y") == "none"))

        ax.legend(loc="upper left", bbox_to_anchor=(0.0, 1.12), ncol=min(4, n_ser),
                  frameon=False, fontsize=8.8, labelcolor=self.ink)

        if cagr_label:
            ax.text(0.99, 0.96, cagr_label, transform=ax.transAxes, ha="right", va="top",
                    fontsize=9.5, fontweight="bold", color=self.pal["primary"],
                    bbox=dict(boxstyle="round,pad=0.32", facecolor=self.pal["highlight_row"],
                              edgecolor=self.pal["primary"], linewidth=0.8))
        return self._save(fig, output_path)

    # -----------------------------------------------------------------------
    # 5. 100% Stacked Composition Bar
    # -----------------------------------------------------------------------

    def stacked_100(
        self,
        categories: Sequence[str],
        series_dict: Dict[str, Sequence[float]],
        output_path: Union[str, Path],
        figsize: Tuple[float, float] = (6.8, 3.9),
    ) -> Path:
        fig, ax = self._new_fig(figsize)
        x = np.arange(len(categories))
        names = list(series_dict.keys())
        mat = np.array([series_dict[k] for k in names], dtype=float)
        col_sums = np.maximum(mat.sum(axis=0), 1e-9)
        pct = mat / col_sums * 100.0

        bottom = np.zeros(len(categories))
        for idx, name in enumerate(names):
            col = self.series[idx % len(self.series)]
            vals = pct[idx]
            ax.bar(x, vals, bottom=bottom, width=0.52, color=col, label=name, zorder=3)
            txt_c = "#FFFFFF" if is_dark_color(col) else self.ink
            for xi, v, b in zip(x, vals, bottom):
                if v >= 9.0:
                    ax.text(xi, b + v / 2.0, f"{v:.0f}%", ha="center", va="center",
                            fontsize=8.8, fontweight="bold", color=txt_c)
            bottom += vals

        ax.set_xticks(x)
        ax.set_xticklabels(categories, fontsize=9.2, color=self.ink)
        ax.set_ylim(0, 108)
        self._clean_axes(ax, show_y_grid=False, hide_y_axis=True)
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.13), ncol=min(4, len(names)),
                  frameon=False, fontsize=8.8, labelcolor=self.ink)
        return self._save(fig, output_path)

    # -----------------------------------------------------------------------
    # 6. Valuation Football Field (Brokerage / IB Signature)
    # -----------------------------------------------------------------------

    def football_field(
        self,
        methods: Sequence[str],
        lows: Sequence[float],
        highs: Sequence[float],
        output_path: Union[str, Path],
        current_price: Optional[float] = None,
        current_label: str = "当前股价",
        unit: str = "元",
        figsize: Tuple[float, float] = (6.8, 3.8),
    ) -> Path:
        fig, ax = self._new_fig(figsize)
        y = np.arange(len(methods))
        widths = [h - l for l, h in zip(lows, highs)]
        colors = [self.series[i % min(3, len(self.series))] for i in range(len(methods))]

        ax.barh(y, widths, left=lows, height=0.46, color=colors, alpha=0.90, zorder=3)
        ax.invert_yaxis()

        xmin = min(lows + ([current_price] if current_price is not None else []))
        xmax = max(highs + ([current_price] if current_price is not None else []))
        pad = max(1.0, (xmax - xmin) * 0.16)
        halo = dict(boxstyle="round,pad=0.10", facecolor=self.pal["canvas"], edgecolor="none", alpha=0.90)

        for i, (lo, hi) in enumerate(zip(lows, highs)):
            ax.text(lo - pad * 0.15, i, f"{lo:.1f}", ha="right", va="center", fontsize=8.8, fontweight="bold", color=self.ink, bbox=halo, zorder=6)
            ax.text(hi + pad * 0.15, i, f"{hi:.1f}", ha="left", va="center", fontsize=8.8, fontweight="bold", color=self.ink, bbox=halo, zorder=6)

        if current_price is not None:
            ax.axvline(current_price, color=self.pal["accent"], linestyle="--", linewidth=1.6, zorder=4)
            ax.text(current_price, -0.52, f"{current_label}: {current_price:.1f}{unit}",
                    ha="center", va="bottom", fontsize=9, fontweight="bold", color=self.pal["accent"])

        ax.set_yticks(y)
        ax.set_yticklabels(methods, fontsize=9.2, color=self.ink)
        ax.set_xlim(xmin - pad, xmax + pad)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color(self.border)
        ax.spines["bottom"].set_color(self.border)
        ax.xaxis.grid(True, linestyle=":", color=self.border, alpha=0.7)
        ax.tick_params(axis="x", colors=self.muted, labelsize=8.5)
        ax.tick_params(axis="y", length=0, pad=6)
        return self._save(fig, output_path)

    # -----------------------------------------------------------------------
    # 7. Radar / Competitive Benchmark Chart
    # -----------------------------------------------------------------------

    def radar(
        self,
        dimensions: Sequence[str],
        series_dict: Dict[str, Sequence[float]],
        output_path: Union[str, Path],
        max_val: float = 100.0,
        figsize: Tuple[float, float] = (5.0, 4.2),
    ) -> Path:
        n = len(dimensions)
        angles = np.linspace(0, 2 * np.pi, n, endpoint=False).tolist()
        angles += angles[:1]

        fig, ax = plt.subplots(figsize=figsize, dpi=self.dpi, subplot_kw=dict(polar=True))
        fig.patch.set_alpha(0.0)
        ax.patch.set_alpha(0.0)
        ax.set_theta_offset(np.pi / 2)
        ax.set_theta_direction(-1)

        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(dimensions, fontsize=9.5, color=self.ink, fontweight="bold")
        ax.set_ylim(0, max_val)
        ax.set_yticks([max_val * 0.25, max_val * 0.5, max_val * 0.75, max_val])
        ax.set_yticklabels(["", f"{int(max_val*0.5)}", "", f"{int(max_val)}"], fontsize=7.5, color=self.muted)
        ax.yaxis.grid(True, color=self.border, linestyle="--", linewidth=0.7)
        ax.xaxis.grid(True, color=self.border, linewidth=0.7)
        ax.spines["polar"].set_color(self.border)

        for idx, (name, vals) in enumerate(series_dict.items()):
            col = self.series[idx % len(self.series)]
            v_closed = list(vals) + [vals[0]]
            ax.plot(angles, v_closed, linewidth=2.1, color=col, label=name)
            ax.fill(angles, v_closed, color=col, alpha=0.16)

        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.06), ncol=min(3, len(series_dict)),
                  frameon=False, fontsize=8.8, labelcolor=self.ink)
        return self._save(fig, output_path)

    # -----------------------------------------------------------------------
    # 8. Multi-Series Line Trend with Direct End Labels & Forecast Shading
    # -----------------------------------------------------------------------

    def line_trend(
        self,
        categories: Sequence[str],
        series_dict: Dict[str, Sequence[float]],
        output_path: Union[str, Path],
        unit: str = "",
        forecast_start_idx: Optional[int] = None,
        target_line: Optional[float] = None,
        target_label: Optional[str] = None,
        figsize: Tuple[float, float] = (6.8, 3.9),
    ) -> Path:
        fig, ax = self._new_fig(figsize)
        x = np.arange(len(categories))
        all_vals: List[float] = []
        halo = dict(boxstyle="round,pad=0.12", facecolor=self.pal["canvas"], edgecolor="none", alpha=0.88)

        for idx, (name, vals) in enumerate(series_dict.items()):
            all_vals.extend(vals)
            col = self.series[idx % len(self.series)]
            lw = 2.5 if idx == 0 else 1.9
            ax.plot(x, vals, color=col, marker="o", markersize=5.2, linewidth=lw, label=name, zorder=4)
            # Annotate start, peak/end values cleanly
            for xi in (0, len(vals) - 1):
                ax.text(xi, vals[xi], f" {vals[xi]:.1f}{unit}", ha="left" if xi == len(vals) - 1 else "right",
                        va="center", fontsize=8.5, fontweight="bold" if idx == 0 else "normal",
                        color=col, bbox=halo, zorder=5)

        if forecast_start_idx is not None and 0 < forecast_start_idx < len(categories):
            ax.axvspan(forecast_start_idx - 0.5, len(categories) - 0.5,
                       color=self.pal["highlight_row"], alpha=0.45, zorder=1)
            ax.axvline(forecast_start_idx - 0.5, color=self.muted, linestyle=":", linewidth=1.0, zorder=2)

        if target_line is not None:
            ax.axhline(target_line, color=self.pal["accent"], linestyle="--", linewidth=1.2, zorder=3)
            ax.text(0.02, target_line, target_label or f"目标 {target_line}{unit}",
                    va="bottom", ha="left", fontsize=8.4, fontweight="bold", color=self.pal["accent"], bbox=halo)

        vmin, vmax = (min(all_vals), max(all_vals)) if all_vals else (0.0, 1.0)
        span = max(1.0, vmax - vmin)
        ax.set_ylim(max(0.0, vmin - span * 0.22) if vmin >= 0 else vmin - span * 0.2, vmax + span * 0.24)
        ax.set_xlim(-0.55, len(categories) - 0.15)
        ax.set_xticks(x)
        ax.set_xticklabels(categories, fontsize=9.0, color=self.ink)
        self._clean_axes(ax, show_y_grid=True, hide_y_axis=False)
        ax.legend(loc="upper left", bbox_to_anchor=(0.0, 1.13), ncol=min(4, len(series_dict)),
                  frameon=False, fontsize=8.8, labelcolor=self.ink)
        return self._save(fig, output_path)

    # -----------------------------------------------------------------------
    # 9. Executive Donut Breakdown with Center Hero Metric
    # -----------------------------------------------------------------------

    def donut_breakdown(
        self,
        labels: Sequence[str],
        values: Sequence[float],
        output_path: Union[str, Path],
        center_value: str = "",
        center_label: str = "",
        unit: str = "",
        figsize: Tuple[float, float] = (5.8, 3.9),
    ) -> Path:
        fig, ax = self._new_fig(figsize)
        total = max(sum(values), 1e-9)
        colors = [self.series[i % len(self.series)] for i in range(len(labels))]

        wedges, _ = ax.pie(
            values,
            colors=colors,
            startangle=90,
            counterclock=False,
            wedgeprops=dict(width=0.38, edgecolor=self.pal["canvas"], linewidth=2.0),
        )
        ax.set(aspect="equal")

        if center_value:
            ax.text(0, 0.08 if center_label else 0.0, center_value, ha="center", va="center",
                    fontsize=18, fontweight="bold", color=self.pal["primary"])
        if center_label:
            ax.text(0, -0.18, center_label, ha="center", va="center",
                    fontsize=8.8, color=self.muted)

        if unit == "%" and abs(total - 100.0) < 1.0:
            legend_labels = [f"{lbl}  {v/total*100:.1f}%" for lbl, v in zip(labels, values)]
        elif unit:
            legend_labels = [f"{lbl}  {v/total*100:.1f}% ({v:,.1f}{unit})" for lbl, v in zip(labels, values)]
        else:
            legend_labels = [f"{lbl}  {v/total*100:.1f}%" for lbl, v in zip(labels, values)]
        ax.legend(wedges, legend_labels, loc="center left", bbox_to_anchor=(0.98, 0.5),
                  frameon=False, fontsize=9.0, labelcolor=self.ink)
        return self._save(fig, output_path)

    # -----------------------------------------------------------------------
    # 10. 2D Scatter / Bubble Quadrant Positioning Chart
    # -----------------------------------------------------------------------

    def scatter_quadrant(
        self,
        points: Sequence[Dict[str, Any]],
        output_path: Union[str, Path],
        x_label: str = "",
        y_label: str = "",
        x_mid: Optional[float] = None,
        y_mid: Optional[float] = None,
        quad_labels: Optional[Sequence[str]] = None,
        figsize: Tuple[float, float] = (7.0, 4.1),
    ) -> Path:
        """
        points: [{'label': str, 'x': float, 'y': float, 'size': float (opt), 'highlight': bool (opt)}]
        quad_labels: [Top-Right, Top-Left, Bottom-Left, Bottom-Right] (optional)
        """
        fig, ax = self._new_fig(figsize)
        xs = [float(p["x"]) for p in points]
        ys = [float(p["y"]) for p in points]
        sizes = [float(p.get("size", 20)) for p in points]
        s_max = max(sizes) if sizes else 1.0
        scaled_s = [140 + 520 * (s / max(1e-6, s_max)) for s in sizes]

        xm = x_mid if x_mid is not None else float(np.mean(xs))
        ym = y_mid if y_mid is not None else float(np.mean(ys))

        x_pad = max(1.0, (max(xs) - min(xs)) * 0.20)
        y_span = max(1.0, max(ys) - min(ys))
        ax.set_xlim(min(xs) - x_pad, max(xs) + x_pad)
        ax.set_ylim(min(ys) - y_span * 0.24, max(ys) + y_span * 0.34)

        ax.axvline(xm, color=self.border, linestyle="--", linewidth=1.1, zorder=1)
        ax.axhline(ym, color=self.border, linestyle="--", linewidth=1.1, zorder=1)

        halo = dict(boxstyle="round,pad=0.14", facecolor=self.pal["canvas"], edgecolor="none", alpha=0.82)
        for p, sc in zip(points, scaled_s):
            hl = bool(p.get("highlight", False))
            col = self.pal["primary"] if hl else self.series[1]
            ax.scatter(p["x"], p["y"], s=sc, color=col, alpha=0.85 if hl else 0.62,
                       edgecolors=self.pal["canvas"], linewidth=1.4, zorder=4 if hl else 3)
            ax.text(p["x"], p["y"] + y_span * 0.06, p["label"],
                    ha="center", va="bottom", fontsize=8.8, fontweight="bold" if hl else "normal",
                    color=self.pal["primary"] if hl else self.ink, bbox=halo, zorder=5)

        if quad_labels and len(quad_labels) == 4:
            x0, x1 = ax.get_xlim()
            y0, y1 = ax.get_ylim()
            coords = [(x1 - (x1 - x0) * 0.03, y1 - (y1 - y0) * 0.03, "right", "top"),
                      (x0 + (x1 - x0) * 0.03, y1 - (y1 - y0) * 0.03, "left", "top"),
                      (x0 + (x1 - x0) * 0.03, y0 + (y1 - y0) * 0.03, "left", "bottom"),
                      (x1 - (x1 - x0) * 0.03, y0 + (y1 - y0) * 0.03, "right", "bottom")]
            for lbl, (qx, qy, ha, va) in zip(quad_labels, coords):
                ax.text(qx, qy, lbl, ha=ha, va=va, fontsize=8.5, fontweight="bold",
                        color=self.muted, alpha=0.85)

        ax.set_xlabel(x_label, fontsize=9.2, fontweight="bold", color=self.ink, labelpad=6)
        ax.set_ylabel(y_label, fontsize=9.2, fontweight="bold", color=self.ink, labelpad=6)
        self._clean_axes(ax, show_y_grid=False, hide_y_axis=False)
        return self._save(fig, output_path)

    # -----------------------------------------------------------------------
    # 11. Conversion / Pipeline Funnel Chart
    # -----------------------------------------------------------------------

    def funnel(
        self,
        stages: Sequence[str],
        values: Sequence[float],
        output_path: Union[str, Path],
        unit: str = "",
        figsize: Tuple[float, float] = (6.6, 3.8),
    ) -> Path:
        fig, ax = self._new_fig(figsize)
        n = len(stages)
        vmax = max(values) if values else 1.0
        y = np.arange(n)
        all_int = all(float(v).is_integer() for v in values)

        for i, (st, val) in enumerate(zip(stages, values)):
            ratio = val / max(1e-9, vmax)
            bar_ratio = max(0.18, ratio)
            left = (1.0 - bar_ratio) / 2.0
            col = self.series[min(i, len(self.series) - 1)]
            ax.barh(i, bar_ratio, left=left, height=0.62, color=col, alpha=0.92, edgecolor="none", zorder=3)

            txt_c = "#FFFFFF" if is_dark_color(col) else self.ink
            val_str = f"{int(val):,}{unit}" if all_int else f"{val:,.1f}{unit}"
            ax.text(0.5, i, val_str, ha="center", va="center",
                    fontsize=9.5, fontweight="bold", color=txt_c, zorder=4)

            if i > 0 and values[i - 1] > 0:
                conv = val / values[i - 1] * 100.0
                ax.text(1.03, i, f"转化 {conv:.1f}%", ha="left", va="center",
                        fontsize=8.6, fontweight="bold", color=self.pal["primary"])
            else:
                ax.text(1.03, i, "基线 100%", ha="left", va="center",
                        fontsize=8.4, color=self.muted)

        ax.invert_yaxis()
        ax.set_yticks(y)
        ax.set_yticklabels(stages, fontsize=9.4, fontweight="bold", color=self.ink)
        ax.set_xlim(0.0, 1.32)
        for sp in ("top", "right", "bottom", "left"):
            ax.spines[sp].set_visible(False)
        ax.xaxis.set_visible(False)
        ax.tick_params(axis="y", length=0, pad=6)
        return self._save(fig, output_path)

    # -----------------------------------------------------------------------
    # 12. Annotated Sensitivity / Multi-Dimensional Heatmap Matrix
    # -----------------------------------------------------------------------

    def heatmap_matrix(
        self,
        row_labels: Sequence[str],
        col_labels: Sequence[str],
        matrix: Sequence[Sequence[float]],
        output_path: Union[str, Path],
        row_title: str = "",
        col_title: str = "",
        fmt: str = "{:.1f}",
        highlight_cell: Optional[Tuple[int, int]] = None,
        figsize: Tuple[float, float] = (6.6, 3.8),
    ) -> Path:
        from matplotlib.colors import LinearSegmentedColormap
        import matplotlib.patches as patches

        fig, ax = self._new_fig(figsize)
        arr = np.array(matrix, dtype=float)
        cmap = LinearSegmentedColormap.from_list(
            "style_heat",
            [self.pal["surface"], blend_hex(self.pal["primary"], "#FFFFFF", 0.45), self.pal["primary"]],
        )
        im = ax.imshow(arr, cmap=cmap, aspect="auto")

        vmin, vmax = float(arr.min()), float(arr.max())
        mid = (vmin + vmax) / 2.0
        for r in range(arr.shape[0]):
            for c in range(arr.shape[1]):
                v = arr[r, c]
                txt_c = "#FFFFFF" if v >= mid else self.ink
                is_hl = (highlight_cell is not None and highlight_cell == (r, c))
                ax.text(c, r, fmt.format(v), ha="center", va="center",
                        fontsize=9.5, fontweight="bold" if is_hl else "normal", color=txt_c)
                if is_hl:
                    rect = patches.Rectangle((c - 0.48, r - 0.48), 0.96, 0.96,
                                             fill=False, edgecolor=self.pal["accent"], linewidth=2.4, zorder=5)
                    ax.add_patch(rect)

        ax.set_xticks(np.arange(len(col_labels)))
        ax.set_yticks(np.arange(len(row_labels)))
        ax.set_xticklabels(col_labels, fontsize=9.0, color=self.ink)
        ax.set_yticklabels(row_labels, fontsize=9.0, color=self.ink)
        ax.xaxis.tick_top()
        if col_title:
            ax.set_xlabel(col_title, fontsize=9.0, fontweight="bold", color=self.pal["primary"], labelpad=6)
            ax.xaxis.set_label_position("top")
        if row_title:
            ax.set_ylabel(row_title, fontsize=9.0, fontweight="bold", color=self.pal["primary"], labelpad=6)

        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.set_xticks(np.arange(len(col_labels) + 1) - 0.5, minor=True)
        ax.set_yticks(np.arange(len(row_labels) + 1) - 0.5, minor=True)
        ax.grid(which="minor", color=self.pal["canvas"], linestyle="-", linewidth=2.0)
        ax.tick_params(which="minor", bottom=False, left=False, top=False)
        ax.tick_params(which="major", length=0, pad=5)
        return self._save(fig, output_path)
