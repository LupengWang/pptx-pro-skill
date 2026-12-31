#!/usr/bin/env python3
"""
PPTX-Pro Multi-Style Reference Implementation & End-to-End Verification Demo.

Generates 4 sample decks proving:
1. McKinsey / MBB Consulting Style (mckinsey)
2. Huawei / Enterprise Tech Style (huawei)
3. Brokerage / Equity Research Style (brokerage)
4. Dynamic Verbal Style compiled on the fly ("BCG 清新森林绿咨询风格")
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

from chart_studio import ChartStudio
from deck_engine import DeckBuilder, Rect


def build_mckinsey_demo(out_path: Path, tmp: Path) -> None:
    deck = DeckBuilder("mckinsey")
    charts = ChartStudio("mckinsey")

    # Slide 1: Cover
    deck.add_cover(
        title="2026中国新能源汽车\n盈利模式重构与出海战略",
        subtitle="基于头部车企全价值链成本拆解与海外区域市场评估",
        meta_lines=["战略咨询项目组", "董事局汇报材料", "2026年12月"],
        tag="STRATEGIC TRANSFORMATION BRIEFING",
    )

    # Slide 2: Exhibit Left + Synthesis Right (Waterfall Profit Bridge)
    s2 = deck.add_slide(
        title="通过平台化降本与软件订阅变现，单车毛利预计在24个月内提升1.6万元至3.8万元",
        kicker="01 | 盈利能力拆解",
        source="项目组测算，头部车企财报及供应链访谈（2026年Q3）",
    )
    body = deck.content_rect()
    left_r, right_r = body.split_cols([62, 38], gutter=0.30)

    wf_img = charts.waterfall(
        labels=["2025单车\n毛利", "电池Pack\n降本", "一体化压铸\n减重", "智驾订阅\n增收", "价格竞争\n折让", "2027E\n目标毛利"],
        values=[2.2, 0.9, 0.5, 0.8, -0.6, 3.8],
        total_indices=[0, 5],
        unit="万",
        output_path=tmp / "mck_waterfall.png",
        figsize=(7.2, 4.1),
    )
    deck.add_exhibit_frame(
        s2, left_r,
        title="单车毛利演进桥梁分析（2025A–2027E，万元/台）",
        subtitle="硬件平台化贡献主要成本下探，高阶智驾订阅成为新增利润核心引擎",
        image_path=wf_img,
    )

    syn_top, syn_bot = right_r.take_bottom(1.32, gutter=0.18)
    deck.add_card(
        s2, syn_top,
        title="核心洞察与执行抓手",
        bullets=[
            ("三电架构标准化", "800V碳化硅平台与电芯直采预计释放单车0.9万元成本空间"),
            ("制造工艺跃迁", "前后一体压铸减少72个冲压件，单车制造费用下降18%"),
            ("软件毛利对冲", "城区NOA选装率由14%升至38%，有效对冲终端价格战压力"),
        ],
        numbered=True,
    )
    deck.add_callout(
        s2, syn_bot,
        title="管理层决策启示 (So-What)",
        text="单纯依赖硬件规模降本已触及边际瓶颈，须在2026H2前锁定智驾软件订阅商业化闭环。",
    )

    # Slide 3: 2x2 Strategic Matrix
    s3 = deck.add_slide(
        title="海外扩张应优先锁定东南亚与中东高增长市场，欧洲采取KD合资模式规避关税壁垒",
        kicker="02 | 全球化市场优先级矩阵",
        source="IEA Global EV Outlook 2026，各国关税及补贴政策汇编",
    )
    deck.add_matrix_2x2(
        s3, deck.content_rect(),
        x_label="市场进入壁垒与合规复杂度（低 → 高）",
        y_label="新能源渗透增速与利润池吸引力",
        quadrants=[
            {
                "title": "第一梯队：快速放量区（优先重仓）",
                "highlight": True,
                "bullets": [
                    ("东南亚核心国", "泰国/印尼本地建厂享免税红利，日系替代窗口期明确"),
                    ("中东海湾市场", "阿联酋/沙特高端车型溢价高，充电基建加速落地"),
                ],
            },
            {
                "title": "第二梯队：战略卡位区（合资破局）",
                "highlight": False,
                "bullets": [
                    ("西欧核心市场", "反补贴关税抬升直出成本，需推进匈牙利/西班牙KD组装"),
                    ("品牌高端化", "通过本土经销商网络与五星安全认证建立长期心智"),
                ],
            },
            {
                "title": "机会型市场：轻资产代理",
                "highlight": False,
                "bullets": [
                    ("拉美与澳新", "以总代模式快速铺货，严格控制库存与汇率敞口"),
                    ("精准车型导入", "优先投放高性价比混动及紧凑型纯电SUV"),
                ],
            },
            {
                "title": "暂缓观察区：保持技术跟踪",
                "highlight": False,
                "bullets": [
                    ("北美市场", "地缘政策与供应链溯源限制高，短期不投入重资产"),
                    ("持续合规储备", "保留专利与软件生态兼容性评估，等待政策拐点"),
                ],
            },
        ],
    )
    deck.save(out_path)


def build_huawei_demo(out_path: Path, tmp: Path) -> None:
    deck = DeckBuilder("huawei")
    charts = ChartStudio("huawei")

    # Slide 1: Cover
    deck.add_cover(
        title="企业级AI算力与数据底座\n2026年度经营分析与架构演进",
        subtitle="一页纸经营看板 · 分层目标架构 · 端到端交付治理",
        meta_lines=["数字化转型推进办公室", "内部公开", "2026年12月"],
        tag="2026 ANNUAL BUSINESS & ARCHITECTURE REVIEW",
    )

    # Slide 2: One-Page Executive Dashboard (Banner + KPI Row + Chart/Action Split)
    s2 = deck.add_slide(
        title="Q4营收达成108%超额收官，需重点攻关华东大区交付周期与算力集群利用率",
        tracker="经营总览  >  目标架构  >  行动计划",
        source="集团财经BI系统，各区域代表处Q4经营快报",
    )
    body = deck.content_rect()
    ban_r, rem1 = body.take_top(0.68, gutter=0.16)
    kpi_r, bot_r = rem1.take_top(1.22, gutter=0.18)
    left_r, right_r = bot_r.split_cols([46, 54], gutter=0.22)

    deck.add_banner(
        s2, ban_r,
        lead_in="【核心结论】",
        text="全年订货额突破42.6亿元（YoY +34%），标杆大客户复购率达91%；当前最大卡点在异构集群调度与华东交付人天超支。",
    )
    deck.add_kpi_row(s2, kpi_r, [
        {"label": "全年累计营收", "value": "38.4亿", "delta": "达成率 108% | YoY +31%", "status": "positive"},
        {"label": "经营性现金流", "value": "6.2亿", "delta": "回款率 94.5% | 达标", "status": "positive"},
        {"label": "集群平均利用率", "value": "63.8%", "delta": "低于目标 75% (-11.2pp)", "status": "warning"},
        {"label": "华东交付超期率", "value": "14.2%", "delta": "红线预警 (>10% 红灯)", "status": "negative"},
    ])

    hb_img = charts.horizontal_bar(
        labels=["华南代表处", "华北代表处", "西南代表处", "海外中东区", "华东代表处"],
        values=[118.4, 112.0, 105.6, 101.2, 89.5],
        highlight_indices=[0, 4],
        benchmark=100.0,
        benchmark_label="年度目标 100%",
        unit="%",
        output_path=tmp / "hw_region_bar.png",
        figsize=(5.6, 3.2),
    )
    deck.add_exhibit_frame(s2, left_r, title="各区域代表处年度目标达成率（%）", image_path=hb_img, border=True)

    deck.add_table(
        s2, right_r,
        title="TOP 4 经营卡点与闭环改进责任表",
        headers=["关键问题", "当前状态", "核心举措", "责任人/节点"],
        rows=[
            ["异构算力调度碎片化", "黄灯", "上线统一算力池化引擎v3.2", "平台部 / 1月30日"],
            ["华东交付人天超支", "红灯", "固化行业交付基线与工具自动化", "华东办 / 2月15日"],
            ["海外合规认证周期长", "黄灯", "前置本地生态伙伴联合认证", "合规部 / 3月10日"],
            ["大模型推理成本偏高", "绿灯", "推广INT4量化与MoE路由优化", "AI研发 / 已闭环"],
        ],
        col_widths=[2.2, 0.9, 2.7, 1.5],
        alignments=["l", "c", "l", "c"],
        highlight_rows=[1],
        font_size=9.0,
    )

    # Slide 3: Signature Huawei Layered Architecture Stack
    s3 = deck.add_slide(
        title="构建“1底座+2中台+N场景”分层解耦架构，支撑千卡集群99.95%高可用与敏捷复制",
        tracker="经营总览  >  [目标架构]  >  行动计划",
        source="企业架构委员会（EAC）2026技术蓝图V2.4",
    )
    arch_top, arch_body = deck.content_rect().take_top(0.64, gutter=0.18)
    deck.add_banner(
        s3, arch_top,
        lead_in="【架构原则】",
        text="底座国产化多元算力兼容、平台能力原子化沉淀、上层业务低代码编排，全链路内置零信任安全与自动化运维。",
    )
    deck.add_architecture_stack(
        s3, arch_body,
        layers=[
            {"name": "行业场景应用层", "modules": ["智能研发助手", "供应链需求预测", "精准营销引擎", "智能运维AIOps", "数字员工门户"], "color": "#C7000B"},
            {"name": "模型与智能体使能层", "modules": ["多模态模型路由", "RAG企业知识库", "Agent工作流编排", "评测与护栏中心"], "color": "#1D2129"},
            {"name": "统一数据与工程中台", "modules": ["湖仓一体引擎", "实时特征平台", "数据血缘治理", "MLOps流水线"], "color": "#165DFF"},
            {"name": "多元异构算力底座", "modules": ["国产NPU算力池", "GPU高速互联", "全闪分布式存储", "RoCE无损网络"], "color": "#4B5563"},
        ],
        side_pillars=[
            {"name": "全栈\n安全合规", "position": "left", "detail": "数据分级\n隐私计算\n等保三级"},
            {"name": "智能\n运维治理", "position": "right", "detail": "统一监控\n故障自愈\nFinOps"},
        ],
    )
    deck.save(out_path)


def build_brokerage_demo(out_path: Path, tmp: Path) -> None:
    deck = DeckBuilder("brokerage")
    charts = ChartStudio("brokerage")

    # Slide 1: Cover
    deck.add_cover(
        title="AI算力光模块行业深度报告\n需求周期跃迁与龙头盈利弹性测算",
        subtitle="证券研究报告 · 通信与电子行业专题路演",
        meta_lines=["华研证券研究所", "通信行业首席分析师团队", "2026年12月"],
        tag="EQUITY RESEARCH · SECTOR DEEP DIVE",
    )

    # Slide 2: Dual Exhibit + Bottom Analytical Takeaway
    s2 = deck.add_slide(
        title="1.6T光模块放量驱动行业步入新一轮高景气，预计2026–2028E龙头营收CAGR达32%",
        kicker="第一章：业绩增速与估值区间",
        badge="买入（维持）| 目标价 48.5元",
        source="Wind，公司公告，华研证券研究所测算（注：2026E–2028E为预测值）",
    )
    body = deck.content_rect()
    top_charts, bot_takeaway = body.take_bottom(1.18, gutter=0.18)
    c_left, c_right = top_charts.split_cols([52, 48], gutter=0.26)

    combo_img = charts.combo_bar_line(
        categories=["2023A", "2024A", "2025A", "2026E", "2027E", "2028E"],
        bar_values=[107.2, 186.5, 268.0, 365.4, 482.0, 615.8],
        line_values=[18.2, 74.0, 43.7, 36.3, 31.9, 27.8],
        bar_label="营业收入",
        line_label="YoY增速",
        bar_unit="亿元",
        line_unit="%",
        forecast_start_idx=3,
        output_path=tmp / "brk_combo.png",
        figsize=(6.4, 3.7),
    )
    deck.add_exhibit_frame(s2, c_left, title="图表1：核心龙头营业收入及同比增速预测（亿元，%）", image_path=combo_img, border=True)

    ff_img = charts.football_field(
        methods=["DCF绝对估值", "2027E P/E (18x–24x)", "EV/EBITDA (14x–19x)", "52周历史交易区间"],
        lows=[42.5, 41.0, 39.2, 29.8],
        highs=[54.8, 53.6, 50.4, 45.2],
        current_price=38.6,
        current_label="现价",
        unit="元",
        output_path=tmp / "brk_football.png",
        figsize=(6.0, 3.7),
    )
    deck.add_exhibit_frame(s2, c_right, title="图表2：多方法估值足球场分析（元/股）", image_path=ff_img, border=True)

    deck.add_callout(
        s2, bot_takeaway,
        title="核心投资逻辑与风险提示",
        text="北美四大云厂商2027年资本开支指引上修，硅光方案渗透率提升带动毛利率维持34%+；当前股价对应2027E P/E仅16.5x，具备显著估值修复空间。风险提示：海外算力资本开支不及预期、汇率波动风险。",
    )

    # Slide 3: Institutional Peer Comps Table + Synthesis
    s3 = deck.add_slide(
        title="可比公司估值对比：标的盈利增速领跑同业且估值折价，具备“业绩+估值”双击潜力",
        kicker="第二章：可比公司估值矩阵",
        badge="重点推荐标的",
        source="Wind一致预期，Bloomberg，华研证券研究所（股价截至2026年12月28日）",
    )
    t_top, t_bot = deck.content_rect().take_bottom(1.45, gutter=0.22)
    deck.add_table(
        s3, t_top,
        title="表1：全球光通信核心可比公司财务与估值对比",
        headers=["公司简称", "总市值(亿元)", "2026E营收(亿)", "2026E归母净利", "25–27E净利CAGR", "2026E P/E", "2027E P/E", "2026E ROE"],
        rows=[
            ["中际旭创（标的）", "1,685", "365.4", "86.2", "36.8%", "19.5x", "14.8x", "31.4%"],
            ["新易盛", "942", "148.6", "41.5", "34.2%", "22.7x", "17.1x", "29.8%"],
            ["天孚通信", "684", "58.2", "22.4", "29.5%", "30.5x", "23.6x", "33.1%"],
            ["Coherent (US)", "1,120", "412.0", "38.6", "24.1%", "29.0x", "22.4x", "12.6%"],
            ["Lumentum (US)", "538", "134.5", "16.8", "26.4%", "32.0x", "24.1x", "14.2%"],
            ["行业平均（剔除标的）", "821", "188.3", "29.8", "28.6%", "28.6x", "21.8x", "22.4%"],
        ],
        col_widths=[1.9, 1.15, 1.25, 1.25, 1.35, 1.0, 1.0, 1.0],
        alignments=["l", "r", "r", "r", "r", "r", "r", "r"],
        highlight_rows=[0, 5],
        font_size=9.2,
    )
    cols = t_bot.split_cols([1, 1, 1], gutter=0.22)
    deck.add_card(s3, cols[0], "盈利质量领先", body="2026E ROE达31.4%，显著高于海外可比均值（13.4%），规模效应与良率优势构筑深厚护城河。")
    deck.add_card(s3, cols[1], "估值安全边际足", body="2027E动态P/E仅14.8x，较行业均值折价32%，若修复至20x对应股价弹性超35%。")
    deck.add_card(s3, cols[2], "催化节点密集", body="2027Q1北美大客户1.6T批量交付验证及硅光芯片自研比例提升构成核心股价催化。")
    deck.save(out_path)


def build_dynamic_verbal_demo(out_path: Path, tmp: Path) -> None:
    """
    Demonstrate compiling a user's VERBAL style description on the fly:
    User said: "我要一种像BCG咨询那种清新森林绿风格，页面干练有高级感，带一个季度落地路线图"
    """
    bcg_verbal_style = {
        "name": "bcg_fresh_green_custom",
        "display_name": "BCG Fresh Forest Green (Compiled from Verbal Prompt)",
        "palette": {
            "canvas": "#FFFFFF",
            "cover_bg": "#004D36",
            "cover_text": "#FFFFFF",
            "cover_subtext": "#B7E4D3",
            "primary": "#006B47",
            "secondary": "#16A34A",
            "accent": "#10B981",
            "surface": "#F2F8F5",
            "surface_alt": "#F9FCFA",
            "border": "#CBE2D7",
            "text_primary": "#162A22",
            "text_muted": "#527065",
            "highlight_row": "#E1F4EB",
            "semantic": {"positive": "#059669", "warning": "#D97706", "negative": "#DC2626"},
            "chart_series": ["#006B47", "#10B981", "#6EE7B7", "#64748B", "#CBD5E1"],
        },
        "chrome": {
            "header_style": "clean_rule",
            "top_accent_bar": False,
            "show_kicker": True,
            "brand_label": "GREEN TRANSFORMATION",
            "source_prefix": "资料来源：",
        },
        "components": {
            "card_style": "top_bar_card",
            "corner_radius": 0.03,
            "table_style": "horizontal_rules",
        },
    }

    deck = DeckBuilder(bcg_verbal_style)
    deck.add_cover(
        title="消费品供应链绿色低碳转型\n2026–2027 实施路线图",
        subtitle="由用户口头风格描述实时编译生成（清新森林绿咨询风）",
        meta_lines=["可持续发展战略组", "动态编译风格示例", "2026年12月"],
        tag="DYNAMIC VERBAL STYLE · FOREST GREEN CONSULTING",
    )

    s2 = deck.add_slide(
        title="分四阶段推进零碳供应链落地，18个月内实现范围三碳排放强度下降26%且总成本持平",
        kicker="01 | 季度实施路线图",
        source="内部碳盘查基线及供应商联合测算",
    )
    deck.add_roadmap(
        s2, deck.content_rect(),
        phases=[
            {
                "time": "2026 Q1–Q2",
                "title": "基线盘查与试点",
                "bullets": [
                    ("碳足迹核查", "完成TOP 30核心SKU全生命周期排放建账"),
                    ("绿电签约", "首批3座自有工厂接入分布式光伏与绿证"),
                ],
            },
            {
                "time": "2026 Q3–Q4",
                "title": "包材与物流减碳",
                "bullets": [
                    ("轻量化包材", "再生PET占比提至40%，单吨包材成本降3%"),
                    ("新能源干线", "华东/华南仓配电动重卡替换率达50%"),
                ],
            },
            {
                "time": "2027 Q1–Q2",
                "title": "上游供应商协同",
                "bullets": [
                    ("分级激励机制", "将减碳指标纳入核心供应商年度招标权重"),
                    ("联合技术降本", "共享热能回收工艺，赋能中小伙伴达标"),
                ],
            },
            {
                "time": "2027 Q3–Q4",
                "title": "认证与品牌溢价",
                "bullets": [
                    ("零碳产品认证", "主力产品线获国际碳中和标签与ESG评级跃升"),
                    ("绿色金融反哺", "落地可持续发展挂钩贷款，融资成本降35bps"),
                ],
            },
        ],
    )
    deck.save(out_path)


def main() -> None:
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("./demo_outputs")
    out_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        build_mckinsey_demo(out_dir / "demo_mckinsey.pptx", tmp)
        build_huawei_demo(out_dir / "demo_huawei.pptx", tmp)
        build_brokerage_demo(out_dir / "demo_brokerage.pptx", tmp)
        build_dynamic_verbal_demo(out_dir / "demo_verbal_bcg_green.pptx", tmp)
    print(f"Generated 4 multi-style demo decks in {out_dir.resolve()}")


if __name__ == "__main__":
    main()
