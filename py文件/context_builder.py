#记忆组装
from config import PARAM_NAMES
from region_analysis import (
    format_region_summary,
    analyze_param_importance,
    get_active_params,
)
from peak_finder import (
    find_peaks, rank_peaks_ucb, format_exploration_guide, EXPLORE_PHASE
)


def format_row(params, gain):
    return (
        f"{params['h_grad']:>6.2f} | "
        f"{params['v_grad']:>6.2f} | "
        f"{params['curvature']:>5.2f} | "
        f"{params['offset']:>6.2f} | "
        f"{params['row_variation']:>7.2f} | "
        f"{params['edge_boost']:>6.2f} | "
        f"{gain:>8.2f}"
    )


def build_data_table(history, max_recent=5):
    if not history:
        return "（暂无数据）"

    best_idx = max(range(len(history)), key=lambda i: history[i][1])
    best_params, best_gain = history[best_idx]
    recent_5 = history[-max_recent:]

    lines = []
    lines.append("=" * 76)
    lines.append("【全局最佳】")
    lines.append("=" * 76)
    lines.append("h_grad | v_grad | curv  | offset | row_var | edge   | 增益(dB)")
    lines.append("-" * 76)
    lines.append(format_row(best_params, best_gain))
    lines.append("=" * 76)

    lines.append("")
    lines.append(f"【最近 {len(recent_5)} 条记录】")
    lines.append("h_grad | v_grad | curv  | offset | row_var | edge   | 增益(dB)")
    lines.append("-" * 76)
    for params, gain in recent_5:
        lines.append(format_row(params, gain))

    return "\n".join(lines)


def build_local_trend(history, k=5):
    recent = history[-k:]
    if len(recent) < 2:
        return "【局部趋势】\n- 数据不足，暂无趋势"

    h_grads = [p["h_grad"] for p, _ in recent]
    curvatures = [p["curvature"] for p, _ in recent]
    region = (f"h_grad ∈ [{min(h_grads):.2f}, {max(h_grads):.2f}]，"
              f"curvature ∈ [{min(curvatures):.2f}, {max(curvatures):.2f}]")

    gains = [g for _, g in recent]
    gain_seq = " → ".join(f"{g:.1f}" for g in gains)

    if gains[-1] > gains[0] + 0.5:
        trend = "持续上升"
    elif gains[-1] < gains[0] - 0.5:
        trend = "持续下降"
    else:
        trend = "基本平稳"

    delta = gains[-1] - gains[0]
    key = f"最近 {k} 轮增益变化 {delta:+.2f} dB"

    lines = [
        f"【局部趋势】（基于最近 {len(recent)} 条）",
        f"- 当前探索区域：{region}",
        f"- 增益变化序列：{gain_seq}",
        f"- 趋势判断：{trend}",
        f"- 关键信息：{key}",
    ]
    return "\n".join(lines)


def build_global_summary(global_summary):
    if not global_summary:
        return "【全局规律】\n- （尚未生成，将在第 10 轮后自动生成）"
    return f"【全局规律】\n{global_summary}"


def build_context(history, global_summary, archive=None,
                  active_params=None, current_region=None,
                  iteration=1):
    parts = []

    parts.append(build_global_summary(global_summary))
    parts.append("")

    parts.append(build_local_trend(history))
    parts.append("")

    parts.append(format_region_summary(history))

    if archive is not None and active_params is not None and len(history) >= 5:
        parts.append("")
        parts.append(archive.format_for_context(active_params, top_k=8))

        use_coarse = iteration <= EXPLORE_PHASE
        peaks = find_peaks(archive)
        ranked = rank_peaks_ucb(peaks, archive, iteration, use_coarse=use_coarse)

        phase = "coarse" if use_coarse else "fine"
        parts.append("")
        parts.append(format_exploration_guide(
            ranked, current_region=current_region, top_k=5, phase=phase
        ))

    parts.append("")
    parts.append(build_data_table(history))

    return "\n".join(parts)