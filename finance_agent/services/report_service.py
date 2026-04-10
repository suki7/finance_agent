"""Text report generation service."""

from __future__ import annotations

from datetime import datetime

from finance_agent.models import FundRecord, IngestionFailure


class ReportService:
    DISCLAIMER = "免责声明：本报告仅供信息参考，不构成任何投资建议。"

    def generate(
        self,
        trade_date: str,
        records: list[FundRecord],
        failures: list[IngestionFailure],
        *,
        cache_hit: bool,
    ) -> str:
        active = sorted(
            [r for r in records if r.fund_type == "active"],
            key=lambda item: item.daily_return,
            reverse=True,
        )
        passive = sorted(
            [r for r in records if r.fund_type == "passive"],
            key=lambda item: item.daily_return,
            reverse=True,
        )

        all_sorted = sorted(records, key=lambda item: item.daily_return, reverse=True)
        top_gain = all_sorted[:3]
        top_loss = list(reversed(all_sorted[-3:])) if len(all_sorted) >= 3 else list(reversed(all_sorted))

        lines: list[str] = []
        fetch_window = self._fetch_window(records)
        lines.append(f"美股基金日报 | 日期: {trade_date}")
        lines.append(f"生成时间(UTC): {datetime.utcnow().isoformat()}")
        lines.append(f"数据抓取时间范围(UTC): {fetch_window}")
        lines.append(f"缓存命中: {'是' if cache_hit else '否'}")
        lines.append("")

        lines.append("一、主动基金摘要")
        lines.extend(self._format_group(active))
        lines.append("")

        lines.append("二、被动基金摘要")
        lines.extend(self._format_group(passive))
        lines.append("")

        lines.append("三、全量 Top 涨幅")
        lines.extend(self._format_rank(top_gain))
        lines.append("")

        lines.append("四、全量 Top 跌幅")
        lines.extend(self._format_rank(top_loss))
        lines.append("")

        if failures:
            lines.append("五、数据完整性说明")
            lines.append(f"存在 {len(failures)} 个基金获取失败：")
            for failure in failures[:10]:
                lines.append(f"- {failure.fund_type}:{failure.fund_id} -> {failure.reason}")
            lines.append("")
        else:
            lines.append("五、数据完整性说明")
            lines.append("本次采集未发现失败项。")
            lines.append("")

        lines.append("六、说明")
        lines.append(self.DISCLAIMER)
        return "\n".join(lines)

    @staticmethod
    def _format_group(records: list[FundRecord]) -> list[str]:
        if not records:
            return ["- 无可用数据"]
        avg = sum(r.daily_return for r in records) / len(records)
        lines = [f"- 样本数: {len(records)}", f"- 平均日收益: {avg:.4%}"]
        lines.append("- 前3名:")
        for item in records[:3]:
            lines.append(f"  - {item.fund_id}: {item.daily_return:.4%}")
        return lines

    @staticmethod
    def _format_rank(records: list[FundRecord]) -> list[str]:
        if not records:
            return ["- 无可用数据"]
        return [f"- {item.fund_id} ({item.fund_type}): {item.daily_return:.4%}" for item in records]

    @staticmethod
    def _fetch_window(records: list[FundRecord]) -> str:
        if not records:
            return "无"
        fetched = sorted([r.fetched_at for r in records if r.fetched_at])
        if not fetched:
            return "无"
        return fetched[0] if len(fetched) == 1 else f"{fetched[0]} ~ {fetched[-1]}"
