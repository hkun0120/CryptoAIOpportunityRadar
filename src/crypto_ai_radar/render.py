from __future__ import annotations

from pathlib import Path

from crypto_ai_radar.models import RadarReport
from crypto_ai_radar.utils import ensure_dir, pct, pct_points, usd, write_json


RISK_FILTER_QUESTIONS = [
    "流动性够不够？",
    "TVL 是真增长还是短期激励？",
    "收益来自真实收入还是发币补贴？",
    "合约有没有审计？",
    "大户持仓是否集中？",
    "是否有解锁/增发？",
    "是否被 CEX 大量充值？",
    "funding 是否只是短时异常？",
    "这个项目是否只是 AI 概念包装？",
    "如果亏，最大亏损路径是什么？",
]


def render_markdown(report: RadarReport) -> str:
    market = report.market
    lines: list[str] = []
    lines.append(f"# Crypto AI Opportunity Radar - {report.generated_at}")
    lines.append("")
    lines.append("> 自动研究信号，不是投资建议。系统只输出观察 / 小仓试错 / 放弃，所有机会必须人工复核。")
    lines.append("")
    lines.append("## 当前市场状态")
    lines.append("")
    lines.append(f"- 状态：{market.get('regime', '未知')}")
    for reason in market.get("reasons", [])[:5]:
        lines.append(f"- 依据：{reason}")
    stable = market.get("stablecoins", {})
    lines.append(f"- 稳定币总供应：{usd(stable.get('total_usd'))}，7日变化：{pct_points(stable.get('change_7d_pct'))}")
    lines.append(f"- 主要链平均 TVL 7日变化：{pct_points(market.get('avg_chain_tvl_change_7d_pct'))}")
    lines.append(f"- 正 funding 平均年化：{pct(market.get('avg_positive_funding_annualized'))}")
    lines.append("")
    lines.append("## AI/规则总结")
    lines.append("")
    lines.append(report.summary)
    lines.append("")
    lines.append("## 今天最危险的 3 个陷阱")
    lines.append("")
    for item in report.traps[:3]:
        lines.append(f"- {item}")
    lines.append("")
    lines.append("## 怎么读")
    lines.append("")
    lines.append("- 保守收益池榜：偏稳定币、偏大 TVL、偏白名单协议，5% 左右很正常，目标是低回撤和建立系统能力。")
    lines.append("- 高收益观察榜：8%+ APY 的线索池，收益更高但通常伴随补贴、低流动性、复杂凭证、非稳定币敞口或合约风险。默认只观察。")
    lines.append("- Funding 榜：看资金费率异常，不等于无风险套利；必须人工确认现货对冲、滑点、保证金和极端行情风险。")
    lines.append("- 建议含义：观察=加入跟踪；小仓试错=人工复核后才允许极小仓；放弃=当前风险/流动性不达标。")
    lines.append("")
    lines.append("## Funding 榜")
    lines.append("")
    lines.append("| Symbol | Funding/小时 | 年化 | OI | 24h成交额 | 风险分 | 建议 | 对冲方向 |")
    lines.append("|---|---:|---:|---:|---:|---:|---|---|")
    for item in report.funding:
        lines.append(
            f"| {item.symbol} | {pct(item.funding_rate_hourly, 4)} | {pct(item.annualized_funding)} | "
            f"{usd(item.open_interest_usd)} | {usd(item.day_volume_usd)} | {item.risk_score:.1f} | "
            f"{item.final_decision} | {item.hedge_direction} |"
        )
    if not report.funding:
        lines.append("| n/a | n/a | n/a | n/a | n/a | n/a | 暂无达到阈值的机会 | n/a |")
    lines.append("")
    lines.append("## 收益池榜")
    lines.append("")
    lines.append("| Project | Chain | Symbol | APY | TVL | 风险分 | 建议 | 主要风险 |")
    lines.append("|---|---|---|---:|---:|---:|---|---|")
    for item in report.yields:
        risks = "; ".join(item.main_risks[:2])
        lines.append(
            f"| {item.project} | {item.chain} | {item.symbol} | {item.apy_pct:.2f}% | {usd(item.tvl_usd)} | "
            f"{item.risk_score:.1f} | {item.final_decision} | {risks} |"
        )
    if not report.yields:
        lines.append("| n/a | n/a | n/a | n/a | n/a | n/a | 暂无达到阈值的收益池 | n/a |")
    lines.append("")
    lines.append("## 高收益观察榜")
    lines.append("")
    lines.append("| Project | Chain | Symbol | APY | TVL | Stable | 风险分 | 建议 | 主要风险 |")
    lines.append("|---|---|---|---:|---:|---|---:|---|---|")
    for item in report.high_yields:
        risks = "; ".join(item.main_risks[:3])
        stable_text = "是" if item.stablecoin else "否"
        lines.append(
            f"| {item.project} | {item.chain} | {item.symbol} | {item.apy_pct:.2f}% | {usd(item.tvl_usd)} | "
            f"{stable_text} | {item.risk_score:.1f} | {item.final_decision} | {risks} |"
        )
    if not report.high_yields:
        lines.append("| n/a | n/a | n/a | n/a | n/a | n/a | n/a | 暂无达到阈值的高收益池 | n/a |")
    lines.append("")
    lines.append("## 稳定币与链 TVL")
    lines.append("")
    lines.append("| Chain | Stablecoin Supply | 7日变化 | TVL | TVL 7日变化 |")
    lines.append("|---|---:|---:|---:|---:|")
    stable_by_chain = {row["chain"]: row for row in stable.get("chains", [])}
    for row in market.get("chain_tvl", []):
        stable_row = stable_by_chain.get(row.get("chain"), {})
        lines.append(
            f"| {row.get('chain')} | {usd(stable_row.get('current_usd'))} | {pct_points(stable_row.get('change_7d_pct'))} | "
            f"{usd(row.get('tvl_usd'))} | {pct_points(row.get('change_7d_pct'))} |"
        )
    lines.append("")
    lines.append("## 协议收入 Top")
    lines.append("")
    lines.append("| Protocol | Category | 24h Revenue | 7d Revenue | 7d/7d变化 |")
    lines.append("|---|---|---:|---:|---:|")
    for row in (market.get("protocol_revenue", {}) or {}).get("top_protocols", [])[:10]:
        lines.append(
            f"| {row.get('name')} | {row.get('category')} | {usd(row.get('total_24h_usd'))} | "
            f"{usd(row.get('total_7d_usd'))} | {pct_points(row.get('change_7d_over_7d_pct'))} |"
        )
    lines.append("")
    lines.append("## Smart Money Watchlist")
    lines.append("")
    if report.wallets:
        for wallet in report.wallets[:10]:
            label = wallet.get("label") or wallet.get("address")
            chain = wallet.get("chain", "unknown")
            tags = ", ".join(wallet.get("tags", [])[:4]) if isinstance(wallet.get("tags"), list) else ""
            note = ""
            notes = wallet.get("behavior_notes") or []
            if notes:
                note = f" 备注：{notes[0]}"
            source = wallet.get("source_name")
            source_url = wallet.get("source_url")
            source_text = f" 来源：[{source}]({source_url})。" if source and source_url else ""
            lines.append(
                f"- {label}：{chain}，类型 {wallet.get('type', 'unknown')}，手动分 {wallet.get('manual_score')}，"
                f"标签 {tags}。{note}{source_text}"
            )
    else:
        lines.append("- 未启用。复制 `data/wallets.example.yaml` 为 `data/wallets.yaml` 后维护 20 个以内的高质量钱包。")
    lines.append("")
    lines.append("## 新项目 / 空投 Watchlist")
    lines.append("")
    if report.airdrops:
        for project in report.airdrops[:10]:
            source = project.get("source_name")
            source_url = project.get("source_url")
            evidence = project.get("evidence") or []
            next_actions = project.get("next_actions") or []
            source_text = f" 来源：[{source}]({source_url})。" if source and source_url else ""
            evidence_text = f" 证据：{evidence[0]}" if evidence else ""
            action_text = f" 下一步：{next_actions[0]}" if next_actions else ""
            lines.append(
                f"- {project.get('name')}：{project.get('category', 'unknown')} / {project.get('chain', 'unknown')}，"
                f"状态 {project.get('status', 'unknown')}，手动分 {project.get('manual_score')}，"
                f"交互成本约 {usd(project.get('interaction_cost_usd'))}。{evidence_text}{action_text}{source_text}"
            )
    else:
        lines.append("- 未启用。复制 `data/airdrop_projects.example.yaml` 为 `data/airdrop_projects.yaml` 后维护项目清单。")
    lines.append("")
    if report.external_signals:
        lines.append("## Dune 外部信号")
        lines.append("")
        for signal in report.external_signals:
            lines.append(f"- {signal.get('name')}：{signal.get('row_count')} rows from query {signal.get('query_id')}")
        lines.append("")
    lines.append("## 风险过滤器")
    lines.append("")
    for index, question in enumerate(RISK_FILTER_QUESTIONS, start=1):
        lines.append(f"{index}. {question}")
    lines.append("")
    lines.append("## 数据源状态")
    lines.append("")
    for status in report.source_status:
        marker = "OK" if status.ok else "WARN"
        lines.append(f"- {marker} {status.name}: {status.detail}")
    lines.append("")
    return "\n".join(lines)


def write_report_files(report: RadarReport, output_dir: str) -> dict[str, str]:
    out = ensure_dir(output_dir)
    safe_stamp = report.generated_at.replace(":", "").replace(" ", "_")
    markdown = render_markdown(report)
    md_path = out / f"{safe_stamp}.md"
    json_path = out / f"{safe_stamp}.json"
    latest_md = out / "latest.md"
    latest_json = out / "latest.json"

    md_path.write_text(markdown, encoding="utf-8")
    latest_md.write_text(markdown, encoding="utf-8")
    write_json(json_path, report.to_dict())
    write_json(latest_json, report.to_dict())

    return {
        "markdown": str(md_path),
        "json": str(json_path),
        "latest_markdown": str(latest_md),
        "latest_json": str(latest_json),
    }
