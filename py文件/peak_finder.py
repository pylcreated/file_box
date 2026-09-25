#ucd排名，分层搜索
import math
import ast

from config import (
    PHASE1_END, PHASE1_MAX_VISITS,
    PHASE2_TOP_K, PHASE2_MAX_VISITS,
    UCB_C,
)

# ★ 兼容旧接口：EXPLORE_PHASE = PHASE1_END
EXPLORE_PHASE = PHASE1_END

COARSE_FACTOR = 3


def parse_region_key(region_key):
    try:
        return ast.literal_eval(region_key)
    except Exception:
        return None


def aggregate_to_coarse(region_key, factor=COARSE_FACTOR):
    region_tuple = parse_region_key(region_key)
    if region_tuple is None:
        return region_key
    coarse_tuple = tuple(int(x / factor) for x in region_tuple)
    return str(coarse_tuple)


def find_peaks(archive):
    if not archive.regions:
        return []

    peaks = []
    for region_key, data in archive.regions.items():
        region_tuple = parse_region_key(region_key)
        if region_tuple is None:
            continue

        gain = data["gain"]

        neighbors_gain = []
        for i in range(len(region_tuple)):
            for delta in [-1, 1]:
                neighbor = list(region_tuple)
                neighbor[i] += delta
                neighbor_key = str(tuple(neighbor))
                if neighbor_key in archive.regions:
                    neighbors_gain.append(archive.regions[neighbor_key]["gain"])

        is_peak = (not neighbors_gain) or (gain >= max(neighbors_gain))

        if is_peak:
            peaks.append({
                "region": region_key,
                "gain": gain,
                "neighbor_count": len(neighbors_gain),
            })

    return sorted(peaks, key=lambda x: -x["gain"])


def rank_peaks_ucb(peaks, archive, iteration, use_coarse=False):
    """
    两阶段 UCB 排名：
    - 阶段1（iteration ≤ PHASE1_END）：广度优先，每区域 ≤ PHASE1_MAX_VISITS 次
    - 阶段2（iteration > PHASE1_END）：深度优先，只保留 Top5，允许深挖
    """
    if not peaks:
        return []

    N = max(iteration, 2)
    ranked = []

    # ================= 阶段1：广度优先 =================
    if iteration <= PHASE1_END:
        max_visits = PHASE1_MAX_VISITS
        peaks_filtered = peaks   # 不过滤，所有峰都参与

    # ================= 阶段2：深度优先 =================
    else:
        max_visits = PHASE2_MAX_VISITS
        # ★ 只保留增益 Top5 的峰
        peaks_sorted = sorted(peaks, key=lambda x: -x["gain"])
        peaks_filtered = peaks_sorted[:PHASE2_TOP_K]

    # ================= 计算 UCB =================
    if use_coarse:
        coarse_groups = {}
        for peak in peaks_filtered:
            coarse_key = aggregate_to_coarse(peak["region"])
            gain = peak["gain"]
            visits = archive.explore_counts.get(peak["region"], 0)

            if coarse_key not in coarse_groups:
                coarse_groups[coarse_key] = {
                    "best_gain": gain,
                    "regions": [peak["region"]],
                    "total_visits": visits,
                }
            else:
                coarse_groups[coarse_key]["best_gain"] = max(
                    coarse_groups[coarse_key]["best_gain"], gain
                )
                coarse_groups[coarse_key]["regions"].append(peak["region"])
                coarse_groups[coarse_key]["total_visits"] += visits

        for coarse_key, group in coarse_groups.items():
            n = group["total_visits"]

            # 超过上限：跳过
            if n >= max_visits:
                continue

            if n == 0:
                ucb = float('inf')
            else:
                ucb = group["best_gain"] + UCB_C * math.sqrt(math.log(N) / n)

            ranked.append({
                "region": coarse_key,
                "gain": group["best_gain"],
                "visits": n,
                "ucb": ucb,
                "representative": group["regions"][0],
                "is_coarse": True,
            })

    else:
        for peak in peaks_filtered:
            region = peak["region"]
            gain = peak["gain"]
            n = archive.explore_counts.get(region, 0)

            # 超过上限：跳过
            if n >= max_visits:
                continue

            if n == 0:
                ucb = float('inf')
            else:
                ucb = gain + UCB_C * math.sqrt(math.log(N) / n)

            ranked.append({
                "region": region,
                "gain": gain,
                "visits": n,
                "ucb": ucb,
                "representative": region,
                "is_coarse": False,
            })

    ranked.sort(key=lambda x: (-x["ucb"], -x["gain"]))
    return ranked


def format_exploration_guide(ranked_peaks, current_region=None,
                              top_k=5, phase="fine", iteration=1):
    if not ranked_peaks:
        return ("【探索推荐】\n"
                "  ⚠️ 所有区域的探索次数都已达上限，建议扰动生成新起点")

    # 两阶段提示
    if iteration <= PHASE1_END:
        phase_str = f"阶段1 · 广度优先（每区域 ≤ {PHASE1_MAX_VISITS} 次）"
        hint = "  💡 当前目标：快速覆盖所有区域，找出大致方向"
    else:
        phase_str = f"阶段2 · 深度优先（Top{PHASE2_TOP_K} 深挖）"
        hint = "  💡 当前目标：在 Top 区域内精细搜索峰顶"

    lines = []
    lines.append(f"【探索推荐 · {phase_str}】（UCB 排名）")
    lines.append(
        f"  {'排名':<5} | {'区域':<12} | {'增益(dB)':<10} | "
        f"{'探索次数':<8} | {'UCB':<10}"
    )
    lines.append("  " + "-" * 78)

    for i, peak in enumerate(ranked_peaks[:top_k], 1):
        marker = " ←当前" if peak["region"] == current_region else ""
        ucb_str = "∞" if peak["ucb"] == float('inf') else f"{peak['ucb']:.2f}"
        lines.append(
            f"  Top{i:<2} | {peak['region']:<12} | "
            f"{peak['gain']:>8.2f} | {peak['visits']:>8} | "
            f"{ucb_str:>10}{marker}"
        )

    lines.append("")
    lines.append(hint)
    lines.append("")
    top = ranked_peaks[0]
    if top["ucb"] == float('inf'):
        lines.append(f"  ★ 推荐：{top['region']}（未探索，优先覆盖）")
    else:
        lines.append(
            f"  ★ 推荐：{top['region']}"
            f"（增益 {top['gain']:.2f} dB，探索 {top['visits']} 次，"
            f"UCB {top['ucb']:.2f}）"
        )

    return "\n".join(lines)