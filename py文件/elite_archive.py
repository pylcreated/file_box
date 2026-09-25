#精英存档多峰管理
import os
import json
import numpy as np

ARCHIVE_FILE = "agent_result/elite_archive.json"
REGION_BIN = 0.15
MAX_REGIONS = 100


def _matrix_to_str(m):
    """矩阵 → 一行逗号字符串"""
    return ",".join(str(int(v)) for v in np.array(m).flatten(order='C'))


def _str_to_matrix(s):
    """一行逗号字符串 → 16×16 矩阵"""
    arr = np.array([int(v) for v in s.split(",")])
    return arr.reshape(16, 16)


class EliteArchive:
    """
    精简精英存档：
    - global_best：完整矩阵（用紧凑字符串存储）
    - regions：只存峰值 + 参数
    """

    def __init__(self):
        self.global_best = None
        self.regions = {}
        self.explore_counts = {}

    def _make_region_key(self, params, active_params):
        bins = tuple(int(params[k] / REGION_BIN) for k in active_params)
        return str(bins)

    def update(self, params_1, params_2, gain, m1, m2, active_params):
        region_key = self._make_region_key(params_1, active_params)
        self.explore_counts[region_key] = self.explore_counts.get(region_key, 0) + 1

        # 全局最佳（存矩阵）
        is_global_new = False
        if self.global_best is None or gain > self.global_best["gain"]:
            self.global_best = {
                "gain": float(gain),
                "params_1": dict(params_1),
                "params_2": dict(params_2),
                "m1": np.array(m1).tolist(),
                "m2": np.array(m2).tolist(),
                "region": region_key,
            }
            is_global_new = True

        # 区域峰值（只存参数）
        is_region_new = False
        if region_key not in self.regions:
            if len(self.regions) >= MAX_REGIONS:
                worst_key = min(self.regions, key=lambda k: self.regions[k]["gain"])
                if gain <= self.regions[worst_key]["gain"]:
                    return is_global_new, False
                del self.regions[worst_key]

            self.regions[region_key] = {
                "gain": float(gain),
                "params_1": dict(params_1),
                "params_2": dict(params_2),
            }
            is_region_new = True
        elif gain > self.regions[region_key]["gain"]:
            self.regions[region_key] = {
                "gain": float(gain),
                "params_1": dict(params_1),
                "params_2": dict(params_2),
            }
            is_region_new = True

        return is_global_new, is_region_new

    def get_global_best(self):
        return self.global_best

    def list_regions(self, top_k=10):
        return sorted(self.regions.items(), key=lambda x: -x[1]["gain"])[:top_k]

    def format_for_context(self, active_params, top_k=8):
        if not self.regions:
            return "【精英存档】\n  （暂无存档）"

        sorted_regions = self.list_regions(top_k)
        lines = []
        lines.append(f"【精英存档】（已保存 {len(self.regions)} 个区域的峰值）")
        lines.append(f"  {'区域':<12} | {'参数摘要':<50} | 增益(dB) | 探索次数")
        lines.append("  " + "-" * 82)

        for region, data in sorted_regions:
            param_str = ", ".join(
                f"{k}={data['params_1'][k]:.2f}" for k in active_params
            )
            visits = self.explore_counts.get(region, 0)
            lines.append(
                f"  {region:<12} | {param_str:<50} | "
                f"{data['gain']:>6.2f}  | {visits:>3}"
            )

        return "\n".join(lines)

    # ================= 精简序列化 =================
    def save(self, path=ARCHIVE_FILE):
        os.makedirs(os.path.dirname(path), exist_ok=True)

        # 全局最佳：矩阵用一行字符串
        best = None
        if self.global_best is not None:
            best = {
                "g": self.global_best["gain"],
                "p1": self.global_best["params_1"],
                "p2": self.global_best["params_2"],
                "m1": _matrix_to_str(self.global_best["m1"]),
                "m2": _matrix_to_str(self.global_best["m2"]),
                "r": self.global_best["region"],
            }

        # regions：只存增益 + 参数
        regions = {}
        for k, v in self.regions.items():
            regions[k] = {
                "g": v["gain"],
                "p1": v["params_1"],
                "p2": v["params_2"],
            }

        data = {
            "best": best,
            "regions": regions,
            "counts": self.explore_counts,
        }

        with open(path, "w", encoding="utf-8") as f:
            # ★ 无缩进、无空格
            json.dump(data, f, ensure_ascii=False,
                      separators=(',', ':'))

    def load(self, path=ARCHIVE_FILE):
        if not os.path.exists(path):
            return False
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)

            # 还原 global_best
            best = data.get("best")
            if best is not None:
                self.global_best = {
                    "gain": best["g"],
                    "params_1": best["p1"],
                    "params_2": best["p2"],
                    "m1": _str_to_matrix(best["m1"]).tolist(),
                    "m2": _str_to_matrix(best["m2"]).tolist(),
                    "region": best["r"],
                }
            else:
                self.global_best = None

            # 还原 regions
            self.regions = {}
            for k, v in data.get("regions", {}).items():
                self.regions[k] = {
                    "gain": v["g"],
                    "params_1": v["p1"],
                    "params_2": v["p2"],
                }

            self.explore_counts = data.get("counts", {})
            return True
        except Exception:
            return False