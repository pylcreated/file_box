import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False
os.makedirs('结果图', exist_ok=True)

from env_setup import Env, set_4_ris
from channel_calc import cal_channel
from align_new import Align_New
from utils import coding_0123

# ============================================================
# ★★★ 大模型输出的 8×8 矩阵 ★★★
# ============================================================
LLM_MATRIX = [
    [0, 0, 1, 1, 2, 2, 3, 3],
    [0, 0, 1, 1, 2, 2, 3, 3],
    [0, 0, 1, 1, 2, 2, 3, 3],
    [0, 0, 1, 1, 2, 2, 3, 3],
    [0, 0, 1, 1, 2, 2, 3, 3],
    [0, 0, 1, 1, 2, 2, 3, 3],
    [0, 0, 1, 1, 2, 2, 3, 3],
    [0, 0, 1, 1, 2, 2, 3, 3],
]
# ============================================================


def decode(coding, Nx, Ny):
    coding = np.asarray(coding)
    assert coding.shape == (Nx, Ny)
    phase_rad = coding * (np.pi / 2)
    return np.exp(1j * phase_rad).flatten(order='F')


def compute_H(env, phi1, phi2, phi3, phi4):
    g1 = env.g1.flatten(); g2 = env.g2.flatten()
    g3 = env.g3.flatten(); g4 = env.g4.flatten()
    u1 = env.u1.flatten(); u2 = env.u2.flatten()
    u3 = env.u3.flatten(); u4 = env.u4.flatten()
    h12, h13, h14 = env.h12, env.h13, env.h14
    h23, h24, h34 = env.h23, env.h24, env.h34
    D1 = np.diag(phi1); D2 = np.diag(phi2)
    D3 = np.diag(phi3); D4 = np.diag(phi4)
    return (g1 @ D1 @ h12 @ D2 @ h23 @ D3 @ h34 @ D4 @ u4
            + g1 @ D1 @ h12 @ D2 @ h23 @ D3 @ u3
            + g1 @ D1 @ h12 @ D2 @ h24 @ D4 @ u4
            + g1 @ D1 @ h12 @ D2 @ u2
            + g1 @ D1 @ h13 @ D3 @ h34 @ D4 @ u4
            + g1 @ D1 @ h13 @ D3 @ u3
            + g1 @ D1 @ h14 @ D4 @ u4
            + g1 @ D1 @ u1
            + g2 @ D2 @ h23 @ D3 @ u3
            + g2 @ D2 @ h23 @ D3 @ h34 @ D4 @ u4
            + g2 @ D2 @ h24 @ D4 @ u4
            + g2 @ D2 @ u2
            + g3 @ D3 @ h34 @ D4 @ u4
            + g3 @ D3 @ u3
            + g4 @ D4 @ u4
            + env.Los)


def plot_3d_deployment(env):
    """图1：3D部署图"""
    fig = plt.figure(figsize=(8, 6))
    ax = fig.add_subplot(111, projection='3d')

    # 4 个 RIS 中心
    ris_centers = [
        (env.center_ris1_x, env.center_ris1_y, env.center_ris1_z, 'r', 'RIS1'),
        (env.center_ris2_x, env.center_ris2_y, env.center_ris2_z, 'g', 'RIS2'),
        (env.center_ris3_x, env.center_ris3_y, env.center_ris3_z, 'm', 'RIS3'),
        (env.center_ris4_x, env.center_ris4_y, env.center_ris4_z, 'y', 'RIS4'),
    ]
    for cx, cy, cz, c, name in ris_centers:
        ax.scatter(cx, cy, cz, c=c, s=100, marker='s', label=name)

    ax.scatter(*env.Tx, c='b', s=120, marker='*', label='Tx')
    ax.scatter(*env.Rx, c='r', s=120, marker='*', label='Rx')

    ax.set_xlabel('x (m)')
    ax.set_ylabel('y (m)')
    ax.set_zlabel('z (m)')
    ax.set_title('3D部署图：Tx / Rx / 4个RIS')
    ax.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig('结果图/1_3D部署图.png', dpi=150)
    plt.close()


def plot_convergence(dB_H):
    """图2：算法收敛曲线"""
    plt.figure(figsize=(8, 5))
    plt.plot(range(1, len(dB_H) + 1), dB_H, 'b-o', markersize=4, linewidth=1.5)
    plt.xlabel('迭代次数')
    plt.ylabel('增益 (dB)')
    plt.title('Align_New 算法收敛曲线（8×8阵列）')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig('结果图/2_算法收敛曲线.png', dpi=150)
    plt.close()
    


def plot_pattern_from_field(field_2d, Nx, Ny, title, save_path):
    """通用方向图绘制（FFT法）"""
    pattern = np.fft.fftshift(np.fft.fft2(field_2d, s=(512, 512)))
    pattern_dB = np.clip(
        20 * np.log10(np.abs(pattern) / np.abs(pattern).max() + 1e-12), -40, 0)
    plt.figure(figsize=(6, 5))
    plt.imshow(pattern_dB, cmap='jet', extent=[-90, 90, -90, 90], origin='lower')
    plt.colorbar(label='Normalized Gain (dB)')
    plt.title(title)
    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.close()
    


def plot_4ris_patterns(env, phi1, phi2, phi3, phi4, Nx, Ny):
    """图3：4个RIS的方向图（2×2子图）"""
    fig, axes = plt.subplots(2, 2, figsize=(11, 10))
    titles = ['RIS1', 'RIS2', 'RIS3', 'RIS4']
    phis = [phi1, phi2, phi3, phi4]

    # 对每个RIS，用g1与相位相乘作为等效场（简化模型）
    for ax, phi, t in zip(axes.flat, phis, titles):
        field = env.g1.flatten() * phi.flatten()
        field_2d = field.reshape(Nx, Ny)
        pattern = np.fft.fftshift(np.fft.fft2(field_2d, s=(512, 512)))
        pattern_dB = np.clip(
            20 * np.log10(np.abs(pattern) / np.abs(pattern).max() + 1e-12),
            -40, 0)
        im = ax.imshow(pattern_dB, cmap='jet',
                       extent=[-90, 90, -90, 90], origin='lower')
        ax.set_title(f'{t} 方向图')
        ax.set_xlabel('Azimuth (°)')
        ax.set_ylabel('Elevation (°)')
        plt.colorbar(im, ax=ax, label='dB')

    plt.tight_layout()
    plt.savefig('结果图/3_RIS1234方向图.png', dpi=150)
    plt.close()
    


def main():
    np.random.seed(42)
    env = Env()
    env.Nx = 8
    env.Ny = 8
    env.M = env.Nx * env.Ny
    set_4_ris(env)
    cal_channel(env)

    Nx, Ny, M = env.Nx, env.Ny, env.M
    print(f"阵列规模: {Nx}×{Ny}, M = {M}\n")

    # ============ 图1：3D部署图 ============
    plot_3d_deployment(env)

    # ============ 算法版 ============
    p1_alg, p2_alg, p3_alg, p4_alg, dB_list = Align_New(
        env, times=50, flag_ris_num=2)
    gain_alg = max(dB_list)
    print(f"算法最优增益:    {gain_alg:.2f} dB")

    # ============ 图2：收敛曲线 ============
    plot_convergence(dB_list)

    # ============ 图3：4个RIS方向图 ============
    plot_4ris_patterns(env, p1_alg, p2_alg, p3_alg, p4_alg, Nx, Ny)

    # ============ 大模型版 ============
    p1_llm = decode(LLM_MATRIX, Nx, Ny)
    H_llm = compute_H(env, p1_llm, p2_alg, p3_alg, p4_alg)
    gain_llm = 20 * np.log10(np.abs(H_llm) + 1e-12)
    print(f"大模型矩阵增益:  {gain_llm:.2f} dB")
    print(f"算法版 :        {gain_alg:.2f} dB")
    print(f"大模型版 :      {gain_llm:.2f} dB")
    print(f"与算法版差距:   {gain_alg - gain_llm:.2f} dB")
    passed = (gain_alg - gain_llm) <= 5
    print(f"是否达标: {' 通过' if passed else ' 未通过'}")
   

    # ============ 图4：柱状对比图 ============
    fig, ax = plt.subplots(figsize=(7, 5))
    labels = ['算法版\n(全优化)', '大模型版\n(LLM phi1)']
    vals = [gain_alg, gain_llm]
    bars = ax.bar(labels, vals, color=['steelblue', 'orange'])
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.5,
                f'{v:.2f}', ha='center', fontweight='bold')
    ax.axhline(gain_alg - 5, color='red', linestyle='--',
               label=f'及格线 ({gain_alg - 5:.2f} dB)')
    ax.set_ylabel('增益 (dB)')
    ax.set_title(f'实验一：大模型 {Nx}×{Ny} 矩阵 vs 算法版')
    ax.legend()
    ax.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    plt.savefig('结果图/4_大模型矩阵评估.png', dpi=150)
    plt.close()

    # ============ 图5：大模型方向图 ============
    field = env.g1.flatten() * p1_llm.flatten()
    field_2d = field.reshape(Nx, Ny)
    plot_pattern_from_field(field_2d, Nx, Ny,
                            f'实验一：大模型配置的 RIS1 方向图',
                            '结果图/5_大模型方向图.png')


if __name__ == '__main__':
    main()