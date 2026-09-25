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
print("验证 Align_New 报告的 59.33 dB")
print("=" * 70)

# ================= 跑 Align_New =================
p1, p2, p3, p4, dB_H = Align_New(env, times=50, flag_ris_num=2)

print(f"\n【1】dB_H 列表信息")
print(f"  总轮数:          {len(dB_H)}")
print(f"  第 1 轮:         {dB_H[0]:.4f} dB")
print(f"  第 25 轮:        {dB_H[24]:.4f} dB")
print(f"  第 50 轮（最后）: {dB_H[-1]:.4f} dB")
print(f"  max(dB_H):       {max(dB_H):.4f} dB")
print(f"  最大值出现在:    第 {int(np.argmax(dB_H)) + 1} 轮")

# ================= 检查 dB_H 是否单调 =================
increases = sum(1 for i in range(1, len(dB_H)) if dB_H[i] > dB_H[i-1])
decreases = sum(1 for i in range(1, len(dB_H)) if dB_H[i] < dB_H[i-1])
print(f"\n【2】dB_H 波动性")
print(f"  上升次数: {increases}")
print(f"  下降次数: {decreases}")
if decreases > 5:
    print("  ⚠️  Align_New 不是单调上升，max 可能来自中途某轮")
else:
    print("  ✅ Align_New 基本单调上升")

# ================= 用返回的相位复算 =================
print(f"\n【3】用返回的 phi1/phi2 复算")
print(f"  phi1 shape: {p1.shape}")
print(f"  phi2 shape: {p2.shape}")

# ★★★ 关键：Align_New 返回的相位是什么形式？★★★
print(f"  phi1[0]:    {p1[0]}")
print(f"  phi1[1]:    {p1[1]}")
print(f"  |phi1[0]|:  {abs(p1[0]):.4f}（应该是 1.0，说明是纯相位）")

# 方法 A：直接取相位角，转 0/1/2/3 码本
p1_angles = np.angle(p1.flatten())   # 相位角，范围 [-π, π]
p1_codes = (np.round(p1_angles / (np.pi/2)).astype(int)) % 4

p2_angles = np.angle(p2.flatten())
p2_codes = (np.round(p2_angles / (np.pi/2)).astype(int)) % 4

p1_2d = p1_codes.reshape(16, 16)
p2_2d = p2_codes.reshape(16, 16)

gain_recomputed = eval_two(p1_2d, p2_2d)
print(f"\n  用 phi1/phi2 复算增益: {gain_recomputed:.4f} dB")

# ================= 关键判定 =================
print("\n" + "=" * 70)
print("判定结果")
print("=" * 70)
print(f"  Align_New 自报 max(dB_H):  {max(dB_H):.4f} dB")
print(f"  用返回相位复算:             {gain_recomputed:.4f} dB")
print(f"  差异:                       {abs(max(dB_H) - gain_recomputed):.4f} dB")

diff = abs(max(dB_H) - gain_recomputed)
if diff < 0.1:
    print(f"\n  ✅ PASS: 数据一致")
    print(f"     59.33 dB 是真实的，可以信任")
elif diff < 1.0:
    print(f"\n  ⚠️  WARN: 差异在 0.1~1.0 dB")
    print(f"     可能是量化或索引误差")
else:
    print(f"\n  ❌ FAIL: 差异超过 1.0 dB")
    print(f"     max(dB_H) 和返回的相位不匹配！")
    print(f"     说明 max(dB_H) 来自中途某轮，但返回的是最后一轮的相位")
    print(f"     真实的增益应该是复算的结果: {gain_recomputed:.4f} dB")

# ================= 扫描中间各轮 =================
print(f"\n【4】dB_H 每 5 轮采样")
for i in range(0, len(dB_H), 5):
    print(f"  第 {i+1:3d} 轮: {dB_H[i]:.4f} dB")
print(f"  第 {len(dB_H):3d} 轮: {dB_H[-1]:.4f} dB")