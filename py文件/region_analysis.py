import numpy as np
from config import PARAM_NAMES


def analyze_param_importance(history):
    """
    分析每个参数对增益的重要性（相关系数平方）。
    返回归一化后的重要性权重。
    """
    n_params = len(PARAM_NAMES)

    if len(history) < 5:
        return {k: 1.0 / n_params for k in PARAM_NAMES}

    gains = np.array([g for _, g in history])
    if np.std(gains) < 1e-6:
        return {k: 1.0 / n_params for k in PARAM_NAMES}

    importance = {}
    for key in PARAM_NAMES:
        values = np.array([p[key] for p, _ in history])
        if np.std(values) < 1e-6:
            importance[key] = 0.0
            continue
        corr = np.corrcoef(values, gains)[0, 1]
        importance[key] = float(corr ** 2) if not np.isnan(corr) else 0.0

    total = sum(importance.values())
    if total > 1e-6:
        importance = {k: v / total for k, v in importance.items()}
    else:
        importance = {k: 1.0 / n_params for k in PARAM_NAMES}
    return importance


def get_active_params(importance, threshold=0.15, max_n=3):
    """
    筛选活跃参数（重要性 ≥ threshold）。
    至少保留前 2 个，最多保留 max_n 个。
    """
    sorted_keys = sorted(importance, key=lambda k: -importance[k])
    active = [k for k in sorted_keys if importance[k] >= threshold]
    if len(active) < 2:
        active = sorted_keys[:2]
    return active[:max_n]


def params_to_region(params, active_params, bin_size=0.3):
    """参数 → 区域 key"""
    return tuple(int(params[k] / bin_size) for k in active_params)


def select_diverse_topk(history, importance, k=5):
    """
    按区域分散选 Top-K。
    每个区域只取增益最高的一条。
    """
    active_params = get_active_params(importance)
    sorted_by_gain = sorted(history, key=lambda x: -x[1])

    selected = []
    seen_regions = set()
    for params, gain in sorted_by_gain:
        region = params_to_region(params, active_params)
        if region not in seen_regions:
            seen_regions.add(region)
            selected.append((params, gain, region))
        if len(selected) >= k:
            break

    return selected, active_params


def format_region_summary(history, k=5):
    """
    格式化区域摘要：
    - 参数重要性分析
    - 多区域探索列表
    """
    if len(history) < 5:
        return "【区域分析】\n  （历史记录不足，暂无区域分析）"

    importance = analyze_param_importance(history)
    top_k, active_params = select_diverse_topk(history, importance, k=k)

    sorted_imp = sorted(importance.items(), key=lambda x: -x[1])

    lines = []
    lines.append("【参数重要性分析】（影响增益的权重）")
    for key, val in sorted_imp[:4]:
        bar = "█" * int(val * 20)
        lines.append(f"  {key:<15} {val:.2f}  {bar}")
    lines.append(f"  活跃参数: {', '.join(active_params)}")
    lines.append("")
    lines.append(f"【多区域探索】（已发现 {len(top_k)} 个不同区域）")
    lines.append(f"  {'区域':<10} | {'参数摘要':<45} | 增益(dB)")
    lines.append("  " + "-" * 76)
    for params, gain, region in top_k:
        param_str = ", ".join(
            f"{k}={params[k]:.2f}" for k in active_params
        )
        lines.append(f"  {str(region):<10} | {param_str:<45} | {gain:>6.2f}")

    return "\n".join(lines)