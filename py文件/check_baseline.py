import numpy as np
from env_setup import Env, set_4_ris
from channel_calc import cal_channel
from align_new import Align_New
from evaluator import make_evaluator
from matrix_builder import construct_matrix

# ================= 初始化 =================
env = Env()
env.Nx = env.Ny = 16
env.M = 256
set_4_ris(env)
cal_channel(env)

eval_two = make_evaluator(env)

print("=" * 70)
print("诊断：算法基线 vs Agent 存档")
print("=" * 70)

# ================= 1. 算法基线 =================
p1, p2, p3, p4, dB_H = Align_New(env, times=50, flag_ris_num=2)
baseline_gain = max(dB_H)

print(f"\n[1] Align_New 内部报告的增益: {baseline_gain:.4f} dB")
print(f"    dB_H 前 5 轮: {[round(x,2) for x in dB_H[:5]]}")
print(f"    dB_H 后 5 轮: {[round(x,2) for x in dB_H[-5:]]}")

# ================= 2. 用 eval_two 复算基线 =================
# 把 Align_New 输出的 256 维相位向量，reshape 成 16×16 矩阵
p1_2d = np.angle(p1).reshape(16, 16)   # (16,16)，值是弧度
p2_2d = np.angle(p2).reshape(16, 16)

# 量化到 0/1/2/3
from utils import Q2bit
p1_q = np.round(p1_2d / (np.pi/2)).astype(int) % 4
p2_q = np.round(p2_2d / (np.pi/2)).astype(int) % 4

gain_via_eval = eval_two(p1_q, p2_q)
print(f"\n[2] 用 eval_two 复算 Align_New 结果: {gain_via_eval:.4f} dB")

# ================= 3. Agent 存档 =================
try:
    m1 = np.load('agent_result/best_matrix_ris1.npy')
    m2 = np.load('agent_result/best_matrix_ris2.npy')
    gain_agent = eval_two(m1, m2)
    print(f"\n[3] Agent 存档矩阵重算: {gain_agent:.4f} dB")
    print(f"    Agent 存档矩阵形状: m1={m1.shape}, m2={m2.shape}")
except FileNotFoundError:
    gain_agent = None
    print("\n[3] Agent 存档不存在（先跑 agent.py）")

# ================= 4. 三方对比 =================
print("\n" + "=" * 70)
print("对比结果")
print("=" * 70)
print(f"Align_New 内部报告: {baseline_gain:.4f} dB")
print(f"eval_two 复算 Align: {gain_via_eval:.4f} dB")
if gain_agent is not None:
    print(f"Agent 存档:          {gain_agent:.4f} dB")
    print(f"Agent - 基线:        {gain_agent - baseline_gain:+.4f} dB")

# ================= 5. 一致性判定 =================
diff_1_2 = abs(baseline_gain - gain_via_eval)
print("\n" + "=" * 70)
if diff_1_2 < 0.1:
    print(f"[PASS] Align_New 内部与 eval_two 一致（差异 {diff_1_2:.4f} dB）")
    print("       → 评估器没有 bug，数据可信")
else:
    print(f"[FAIL] Align_New 内部与 eval_two 不一致（差异 {diff_1_2:.4f} dB）")
    print("       → 评估口径有问题，需要检查")
print("=" * 70)