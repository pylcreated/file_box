import numpy as np
from env_setup import Env, set_4_ris
from channel_calc import cal_channel
from align_new import Align_New
from evaluator import make_evaluator

# ================= 初始化 =================
env = Env()
env.Nx = env.Ny = 16
env.M = 256
set_4_ris(env)
cal_channel(env)
eval_two = make_evaluator(env)

print("=" * 70)
print("基线配置诊断")
print("=" * 70)

# ================= 步骤1：内部一致性 =================
print("\n【步骤1】内部一致性检验")
print("  验证：Align_New 自报的 max(dB_H) 和用 eval_two 复算是否一致")

p1, p2, _, _, dB_H = Align_New(env, times=50, flag_ris_num=2)
align_self_gain = max(dB_H)

# 复算：把 Align_New 输出的复数相位转回 0/1/2/3 矩阵
p1_q = (np.round(np.angle(p1.flatten()) / (np.pi/2)).astype(int)) % 4
p2_q = (np.round(np.angle(p2.flatten()) / (np.pi/2)).astype(int)) % 4
p1_2d = p1_q.reshape(16, 16)
p2_2d = p2_q.reshape(16, 16)

align_recomputed = eval_two(p1_2d, p2_2d)
diff_1 = abs(align_self_gain - align_recomputed)

print(f"  Align_New 自报:     {align_self_gain:.4f} dB")
print(f"  eval_two 复算:      {align_recomputed:.4f} dB")
print(f"  差异:               {diff_1:.4f} dB")
if diff_1 < 0.1:
    print("  ✅ PASS：评估器无 bug")
elif diff_1 < 1.0:
    print("  ⚠️  WARN：差异略大，可能是量化或索引问题")
else:
    print("  ❌ FAIL：评估器口径不一致")

# ================= 步骤2：口径一致性 =================
print("\n【步骤2】口径一致性检验")
print("  验证：Agent 存档和基线用同一评估器")

try:
    m1 = np.load('agent_result/best_matrix_ris1.npy')
    m2 = np.load('agent_result/best_matrix_ris2.npy')
    agent_gain = eval_two(m1, m2)
    print(f"  Agent 存档:         {agent_gain:.4f} dB")
    print(f"  基线:               {align_self_gain:.4f} dB")
    print(f"  Agent - 基线:       {agent_gain - align_self_gain:+.4f} dB")
    if agent_gain - align_self_gain < 0:
        print("  ✅ PASS：Agent 未超过基线（正常）")
    elif agent_gain - align_self_gain < 2:
        print("  ⚠️  WARN：Agent 略高（可能避开了量化损失）")
    else:
        print("  ❌ FAIL：Agent 高出太多，可疑")
except FileNotFoundError:
    print("  ⚠️  Agent 存档不存在，先跑 agent.py")

# ================= 步骤3：收敛性验证 =================
print("\n【步骤3】收敛性验证")
print("  验证：加大 times，看基线是否还在涨")
print("  如果涨幅 < 0.1 dB → 已收敛（配置正常）")
print("  如果涨幅 > 0.5 dB → 迭代次数不够（配置需要调）")

for times in [50, 100, 200]:
    _, _, _, _, dB_H_t = Align_New(env, times=times, flag_ris_num=2)
    print(f"  times={times:3d}: {max(dB_H_t):.4f} dB")

# ================= 步骤4：物理合理性 =================
print("\n【步骤4】物理合理性检验")
print("  理论：单 RIS 阵列增益 = 10*log10(256) ≈ 24 dB")
print("        双 RIS 级联      ≈ 48 dB")

theoretical_upper = 10 * np.log10(256) * 2
print(f"  理论上限:           {theoretical_upper:.2f} dB")
print(f"  基线:               {align_self_gain:.4f} dB")
print(f"  差距:               {theoretical_upper - align_self_gain:.4f} dB")
if align_self_gain <= theoretical_upper + 2:
    print("  ✅ PASS：基线在物理上限内")
else:
    print("  ❌ FAIL：基线超过理论上限，评估器有 bug")

# ================= 步骤5：场景一致性 =================
print("\n【步骤5】场景一致性检验")
print(f"  Nx:                 {env.Nx}")
print(f"  Ny:                 {env.Ny}")
print(f"  M:                  {env.M}")
print(f"  flag_ris_num:       2（双 RIS 联合优化）")
print(f"  Tx:                 {env.Tx}")
print(f"  Rx:                 {env.Rx}")
print("  ✅ 请人工确认：Agent 和基线使用同一份 env 配置")

print("\n" + "=" * 70)
print("诊断完成")
print("=" * 70)