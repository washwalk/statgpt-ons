import math

from .models import ONSResponse


def format_response(response: ONSResponse) -> str:
    if response.error:
        return _format_error(response)
    if not response.latest:
        return _format_error(response, "No data available.")

    lines: list[str] = []
    intent = response.query

    lines.append(f"## {intent.display_name}")
    lines.append("")
    lines.append(
        f"**Source:** ONS ({intent.dataset_id}) — {intent.dataset_title}"
    )
    if response.dataset_info:
        freq = response.dataset_info.get("release_frequency", "")
        if freq:
            lines.append(f"**Release frequency:** {freq}")
    lines.append("")

    lines.append("### Latest Value")
    lines.append("")
    lines.append("| Metric | Value | Period |")
    lines.append("|--------|-------|--------|")
    unit = f" {intent.unit}" if intent.unit else ""
    lines.append(
        f"| {intent.display_name} | {_fmt_val(response.latest.value)}{unit} | {response.latest.time_period} |"
    )
    lines.append("")

    if response.trend and len(response.trend) > 1:
        lines.append(f"### Trend (Last {len(response.trend)} periods)")
        lines.append("")
        lines.append("| Period | Value | Change |")
        lines.append("|--------|-------|--------|")
        prev_val: float | None = None
        for obs in response.trend:
            change = ""
            if prev_val is not None and not math.isnan(obs.value) and not math.isnan(prev_val):
                diff = obs.value - prev_val
                pct = (diff / prev_val) * 100 if prev_val != 0 else 0
                change = f"{diff:+.1f} ({pct:+.2f}%)"
            unit_short = f" {intent.unit}" if intent.unit else ""
            lines.append(f"| {obs.time_period} | {_fmt_val(obs.value)}{unit_short} | {change} |")
            if not math.isnan(obs.value):
                prev_val = obs.value
        lines.append("")

    lines.append("---")
    lines.append(
        f"*Data from ONS API. Dataset: [{intent.dataset_id}](https://www.ons.gov.uk/datasets/{intent.dataset_id})*"
    )

    return "\n".join(lines)


def _format_error(response: ONSResponse, custom_msg: str | None = None) -> str:
    lines: list[str] = []
    lines.append(f"## {response.query.display_name}")
    lines.append("")
    msg = custom_msg or response.error
    lines.append(f"⚠️ **Error:** {msg}")
    lines.append("")
    lines.append(f"**Dataset:** {response.query.dataset_id} — {response.query.dataset_title}")
    lines.append("")
    lines.append("Try rephrasing your query, or check the dataset is available at:")
    lines.append(f"https://www.ons.gov.uk/datasets/{response.query.dataset_id}")
    return "\n".join(lines)


def _fmt_val(value: float) -> str:
    if math.isnan(value):
        return "N/A"
    if value == int(value):
        return f"{int(value):,}"
    if abs(value) >= 1000:
        return f"{value:,.1f}"
    if abs(value) >= 1:
        return f"{value:.1f}"
    return f"{value:.2f}"
