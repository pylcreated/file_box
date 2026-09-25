#主流程调度
import os
import sys
import signal
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from config import (
    init_env, N_ITERATIONS, N_LOCAL_SEARCH, PATIENCE,
    GLOBAL_SUMMARY_INTERVAL, DEFAULT_PARAMS,
    AGENT_RESULT_DIR, RESULT_IMG_DIR, PARAM_RANGES,
)
from evaluator import make_evaluator
from matrix_builder import construct_matrix
from local_search import local_search_two
from context_builder import build_context
from llm_agent import request_all_params, request_global_summary
from region_analysis import analyze_param_importance, get_active_params
from elite_archive import EliteArchive, REGION_BIN
from peak_finder import find_peaks, rank_peaks_ucb, EXPLORE_PHASE


def save_final_results(best_m1, best_m2, best_gain, base_gain,
                       best_params_1, best_params_2,
                       history_gains, history_records, global_summary,
                       archive):
    os.makedirs(AGENT_RESULT_DIR, exist_ok=True)

    np.save(os.path.join(AGENT_RESULT_DIR, "best_matrix_ris1.npy"), best_m1)
    np.save(os.path.join(AGENT_RESULT_DIR, "best_matrix_ris2.npy"), best_m2)
    np.save(os.path.join(AGENT_RESULT_DIR, "history_gains.npy"),
            np.array(history_gains, dtype=float))

    with open(os.path.join(AGENT_RESULT_DIR, "params_history.json"), "w",
              encoding="utf-8") as f:
        json.dump({
            "records": history_records,
            "best_gain": float(best_gain),
            "base_gain": float(base_gain),
            "best_params_ris1": best_params_1,
            "best_params_ris2": best_params_2,
            "global_summary": global_summary,
        }, f, ensure_ascii=False, indent=2)

    with open(os.path.join(AGENT_RESULT_DIR, "best_matrix.txt"), "w",
              encoding="utf-8") as f:
        f.write(f"# Agent 最佳增益: {best_gain:.2f} dB\n")
        f.write(f"# 公平基线 (flag_ris_num=2): {base_gain:.2f} dB\n")
        f.write(f"# 差距: {base_gain - best_gain:.2f} dB\n")
        f.write(f"# 是否达标（≤5 dB）: "
                f"{'通过' if base_gain - best_gain <= 5 else '未通过'}\n")
        f.write(f"# RIS1 参数: {json.dumps(best_params_1, ensure_ascii=False)}\n")
        f.write(f"# RIS2 参数: {json.dumps(best_params_2, ensure_ascii=False)}\n")
        f.write(f"# 精英存档区域数: {len(archive.regions)}\n")
        f.write("\n" + "=" * 70 + "\n")
        f.write("RIS1 码本矩阵 (16×16)\n")
        f.write("=" * 70 + "\n")
        for row in best_m1:
            f.write(" ".join(f"{int(v)}" for v in row) + "\n")
        f.write("\n" + "=" * 70 + "\n")
        f.write("RIS2 码本矩阵 (16×16)\n")
        f.write("=" * 70 + "\n")
        for row in best_m2:
            f.write(" ".join(f"{int(v)}" for v in row) + "\n")

    archive.save()
    print(f"精英存档已保存: {len(archive.regions)} 个区域")


def plot_results(best_m1, best_m2, base_gain, history_gains, env):
    os.makedirs(RESULT_IMG_DIR, exist_ok=True)
    plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
    plt.rcParams['axes.unicode_minus'] = False

    # ================= 1. Loss 曲线 =================
    plt.figure(figsize=(12, 5))
    plt.plot(range(1, len(history_gains) + 1), history_gains,
             'r-o', markersize=5, linewidth=2, label='Agent 每轮增益')
    plt.axhline(base_gain, color='g', linestyle='--',
                label=f'基线 {base_gain:.2f} dB')
    plt.axhline(base_gain - 5, color='orange', linestyle=':',
                label=f'及格线 {base_gain - 5:.2f} dB')
    plt.axvline(EXPLORE_PHASE, color='b', linestyle='--', alpha=0.5,
                label=f'分层切换 @ {EXPLORE_PHASE}')
    plt.xlabel('迭代次数', fontsize=12)
    plt.ylabel('增益 (dB)', fontsize=12)
    plt.title('Agent 双 RIS 优化 Loss 曲线 (16×16)', fontsize=13)
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(RESULT_IMG_DIR, 'agent_loss_curve.png'), dpi=150)
    plt.close()
    print(f"✅ 已保存: {RESULT_IMG_DIR}/agent_loss_curve.png")

    # ================= 2. 双 RIS 码本 =================
    fig, axes = plt.subplots(1, 2, figsize=(16, 7))
    for ax, mat, title in zip(axes, [best_m1, best_m2], ['RIS1', 'RIS2']):
        im = ax.imshow(mat, cmap='viridis', vmin=0, vmax=3)
        plt.colorbar(im, ax=ax, label='Code (0/1/2/3)')
        ax.set_title(f'{title} 最优码本 (16×16)', fontsize=13)
        for i in range(16):
            for j in range(16):
                val = int(mat[i, j])
                ax.text(j, i, str(val), ha='center', va='center',
                        color='white' if val <= 1 else 'black', fontsize=6)
    plt.tight_layout()
    plt.savefig(os.path.join(RESULT_IMG_DIR, 'agent_codebook_two_ris.png'),
                dpi=150)
    plt.close()
    print(f"✅ 已保存: {RESULT_IMG_DIR}/agent_codebook_two_ris.png")

    # ================= 3. 方向图绘制函数 =================
    def plot_pattern_from_field(field_2d, title, save_path):
        pattern = np.fft.fftshift(np.fft.fft2(field_2d, s=(512, 512)))
        pattern_dB = np.clip(
            20 * np.log10(np.abs(pattern) / np.abs(pattern).max() + 1e-12),
            -40, 0
        )
        plt.figure(figsize=(8, 7))
        plt.imshow(pattern_dB, cmap='jet',
                   extent=[-90, 90, -90, 90], origin='lower')
        plt.colorbar(label='Normalized Gain (dB)')
        plt.xlabel('Azimuth (°)')
        plt.ylabel('Elevation (°)')
        plt.title(title)
        plt.tight_layout()
        plt.savefig(save_path, dpi=150)
        plt.close()
        print(f"✅ 已保存: {save_path}")

    # ================= 4. RIS1 方向图 =================
    phi1 = np.exp(1j * best_m1.flatten(order='C') * (np.pi / 2))
    field_2d_ris1 = (env.g1.flatten() * phi1).reshape(16, 16)
    plot_pattern_from_field(
        field_2d_ris1,
        '实验二：Agent生成配置的 RIS1 方向图',
        os.path.join(RESULT_IMG_DIR, 'agent_pattern_ris1.png')
    )

    # ================= 5. RIS2 方向图 =================
    phi2 = np.exp(1j * best_m2.flatten(order='C') * (np.pi / 2))
    field_2d_ris2 = (env.g2.flatten() * phi2).reshape(16, 16)
    plot_pattern_from_field(
        field_2d_ris2,
        '实验二：Agent生成配置的 RIS2 方向图',
        os.path.join(RESULT_IMG_DIR, 'agent_pattern_ris2.png')
    )


def print_iteration_summary(analysis, current_params, new_params,
                            trial_gain, refined_gain, best_gain,
                            is_new_best, is_region_new, region_count,
                            current_region, phase):
    sentences = []
    buffer = ""
    for ch in analysis.strip():
        buffer += ch
        if ch in "。;；\n":
            if buffer.strip():
                sentences.append(buffer.strip())
            buffer = ""
    if buffer.strip():
        sentences.append(buffer.strip())

    print(f"  分析:")
    for sent in sentences:
        print(f"    - {sent}")

    changes = []
    for key in current_params:
        old_v = current_params[key]
        new_v = new_params[key]
        if abs(new_v - old_v) > 1e-6:
            changes.append(f"{key}: {old_v:.2f}→{new_v:.2f}")
    if changes:
        print(f"  参数变化:")
        for c in changes:
            print(f"    - {c}")
    else:
        print(f"  参数变化: 无")

    gain_delta = refined_gain - trial_gain
    print(f"  增益: 粗调 {trial_gain:.2f} dB → 精调 {refined_gain:.2f} dB "
          f"(局部搜索贡献 +{gain_delta:.2f} dB)")

    markers = []
    if is_new_best:
        markers.append("★全局新纪录")
    if is_region_new:
        markers.append("区域更新")
    marker_str = " " + " | ".join(markers) if markers else ""
    print(f"  当前最优: {best_gain:.2f} dB{marker_str}")
    print(f"  阶段: {phase} | 所在区域: {current_region} (已存档 {region_count} 区域)")


def main():
    global env
    env, base_gain = init_env()
    eval_two = make_evaluator(env)
    print(f"环境初始化完成，公平基线 (flag_ris_num=2): {base_gain:.2f} dB\n")

    archive = EliteArchive()
    if archive.load():
        print(f"已加载精英存档: {len(archive.regions)} 个区域")
        if archive.global_best:
            print(f"  历史最佳: {archive.global_best['gain']:.2f} dB")
    else:
        print("无历史存档，从零开始")

    def on_interrupt(signum, frame):
        print("\n\n检测到中断信号，正在保存精英存档...")
        try:
            archive.save()
            print(f"精英存档已保存: {len(archive.regions)} 个区域")
        except Exception as e:
            print(f"保存失败: {e}")
        sys.exit(0)

    signal.signal(signal.SIGINT, on_interrupt)

    params_1 = DEFAULT_PARAMS.copy()
    params_2 = DEFAULT_PARAMS.copy()

    m1_init = construct_matrix(params_1)
    m2_init = construct_matrix(params_2)
    init_gain = float(eval_two(m1_init, m2_init))

    history_1 = [(params_1.copy(), init_gain)]
    history_2 = [(params_2.copy(), init_gain)]
    history_gains = [init_gain]
    history_records = []

    best_gain = init_gain
    best_params_1 = params_1.copy()
    best_params_2 = params_2.copy()
    best_m1 = m1_init.copy()
    best_m2 = m2_init.copy()

    global_summary = ""
    active_params = None

    print(f"初始增益: {init_gain:.2f} dB")
    print(f"迭代轮数: 第 1 ~ {N_ITERATIONS} 轮")
    print(f"分层切换: 第 {EXPLORE_PHASE} 轮（粗网格 → 细网格）\n")

    for iteration in range(1, N_ITERATIONS + 1):
        phase = "coarse" if iteration <= EXPLORE_PHASE else "fine"

        # 刷新全局规律
        if iteration > 1 and (iteration - 1) % GLOBAL_SUMMARY_INTERVAL == 0:
            full_history = history_1 + history_2
            if len(full_history) >= 10:
                print(f"\n[刷新全局规律 @ Iter {iteration}]")
                try:
                    global_summary = request_global_summary(
                        full_history, best_gain)
                    print(f"  全局规律已更新：")
                    for line in global_summary.strip().split("\n"):
                        print(f"    {line}")
                    print()
                except Exception as e:
                    print(f"  全局规律刷新失败: {e}\n")

        # 锁定活跃参数
        if active_params is None and len(history_1) + len(history_2) >= 10:
            full_history = history_1 + history_2
            importance = analyze_param_importance(full_history)
            active_params = get_active_params(importance)
            print(f"\n[锁定活跃参数] {active_params}\n")

        # 双 RIS 交替
        if iteration % 2 == 1:
            ris_id = 1
            current_history = history_1
            current_params = params_1
            fixed_params = params_2
            best_p = best_params_1
        else:
            ris_id = 2
            current_history = history_2
            current_params = params_2
            fixed_params = params_1
            best_p = best_params_2

        # 当前区域
        current_region = None
        if active_params is not None:
            bins = tuple(int(current_params[k] / REGION_BIN)
                         for k in active_params)
            current_region = str(bins)

        # UCB 推荐
        recommended_region = None
        if len(history_1) + len(history_2) >= 10 and archive.regions:
            peaks = find_peaks(archive)
            ranked = rank_peaks_ucb(
                peaks, archive, iteration,
                use_coarse=(iteration <= EXPLORE_PHASE)
            )
            if ranked:
                top = ranked[0]
                if top["visits"] == 0 or top["region"] != current_region:
                    recommended_region = top["representative"]

        print(f"[Iter {iteration:3d}] RIS{ris_id} | 阶段: {phase}")

        try:
            context = build_context(
                current_history, global_summary, archive,
                active_params=active_params,
                current_region=current_region,
                iteration=iteration,
            )
            analysis, new_params = request_all_params(
                ris_id, context, best_gain, best_p, iteration,
                recommended_region=recommended_region,
            )

            # ★ 强制掰到推荐区域（避免大模型“言行不一”）
            if recommended_region is not None and active_params is not None:
                new_bins = tuple(int(new_params[k] / REGION_BIN)
                                 for k in active_params)
                new_region = str(new_bins)
                if new_region != recommended_region:
                    try:
                        target_bins = eval(recommended_region)
                    except Exception:
                        target_bins = None
                    if target_bins is not None:
                        print(f"  ⚠️ 大模型未按推荐落地：期望 {recommended_region}，实际 {new_region}")
                        print(f"  ⚠️ Python 强制掰到推荐区域")
                        for k, tb in zip(active_params, target_bins):
                            new_params[k] = tb * REGION_BIN + REGION_BIN / 2
                        print(f"  已掰参数: {[(k, round(new_params[k], 2)) for k in active_params]}")

            if ris_id == 1:
                m1 = construct_matrix(new_params)
                m2 = construct_matrix(fixed_params)
            else:
                m1 = construct_matrix(fixed_params)
                m2 = construct_matrix(new_params)

            trial_gain = float(eval_two(m1, m2))
            r_m1, r_m2, refined_gain = local_search_two(
                m1, m2, eval_two,
                n_iter=N_LOCAL_SEARCH, patience=PATIENCE
            )

            current_history.append((new_params.copy(), refined_gain))
            history_gains.append(float(refined_gain))
            history_records.append({
                "iteration": iteration,
                "ris": ris_id,
                "params": new_params.copy(),
                "analysis": analysis[:200],
                "gain": float(refined_gain),
                "phase": phase,
            })

            if ris_id == 1:
                params_1 = new_params.copy()
            else:
                params_2 = new_params.copy()

            is_new_best = False
            if refined_gain > best_gain:
                best_gain = float(refined_gain)
                best_m1 = r_m1.copy()
                best_m2 = r_m2.copy()
                if ris_id == 1:
                    best_params_1 = new_params.copy()
                    best_params_2 = fixed_params.copy()
                else:
                    best_params_1 = fixed_params.copy()
                    best_params_2 = new_params.copy()
                is_new_best = True

            # 更新精英存档
            if ris_id == 1:
                full_p1 = new_params.copy()
                full_p2 = fixed_params.copy()
            else:
                full_p1 = fixed_params.copy()
                full_p2 = new_params.copy()

            if active_params is None:
                active_params = ["h_grad", "curvature"]

            _, is_region_new = archive.update(
                full_p1, full_p2, refined_gain, r_m1, r_m2, active_params
            )

            new_region = None
            if active_params is not None:
                bins = tuple(int(full_p1[k] / REGION_BIN)
                             for k in active_params)
                new_region = str(bins)

            print_iteration_summary(
                analysis, current_params, new_params,
                trial_gain, refined_gain, best_gain,
                is_new_best, is_region_new, len(archive.regions),
                new_region, phase,
            )

            try:
                archive.save()
            except Exception as e:
                print(f"  存档保存失败: {e}")

        except Exception as exc:
            print(f"  迭代失败: {exc}")
            history_gains.append(-100.0)

        print()

    # ================= 保存结果 =================
    save_final_results(best_m1, best_m2, best_gain, base_gain,
                       best_params_1, best_params_2,
                       history_gains, history_records, global_summary,
                       archive)
    plot_results(best_m1, best_m2, base_gain, history_gains, env)

    # ================= 最终输出 =================
    print("=" * 70)
    print("最终结果")
    print("=" * 70)
    print(f"Agent 最佳增益: {best_gain:.2f} dB")
    print(f"公平基线 (2 RIS): {base_gain:.2f} dB")
    print(f"差距:           {base_gain - best_gain:.2f} dB")
    print(f"是否达标:       {'通过' if base_gain - best_gain <= 5 else '未通过'}")
    print(f"精英存档区域数: {len(archive.regions)}")
    print("=" * 70)
    print(f"最佳参数 RIS1: {json.dumps(best_params_1, ensure_ascii=False)}")
    print(f"最佳参数 RIS2: {json.dumps(best_params_2, ensure_ascii=False)}")

    print("\n" + "=" * 70)
    print("RIS1 最优码本矩阵 (16×16)")
    print("=" * 70)
    for row in best_m1:
        print(" ".join(f"{int(v)}" for v in row))

    print("\n" + "=" * 70)
    print("RIS2 最优码本矩阵 (16×16)")
    print("=" * 70)
    for row in best_m2:
        print(" ".join(f"{int(v)}" for v in row))

    print("\n" + "=" * 70)
    print("精英存档概览")
    print("=" * 70)
    for region, data in archive.list_regions(top_k=15):
        visits = archive.explore_counts.get(region, 0)
        print(f"  区域 {region:<12} | 增益 {data['gain']:>6.2f} dB | "
              f"探索 {visits} 次")


if __name__ == "__main__":
    main()