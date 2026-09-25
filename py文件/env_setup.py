import numpy as np


class Env:
    def __init__(self):
        # 全局参数
        self.f = 5.25e9
        self.c = 3e8
        self.lambda_ = self.c / self.f
        self.d = 0.0195
        self.BB = 0.178 ** 2

        self.Nx = 16
        self.Ny = 16
        self.M = self.Nx * self.Ny

        # 坐标（示例）
        self.Tx = np.array([5.156, 5.5, 1.0])
        self.Rx = np.array([6.0, 6.0, 1.0])

        # RIS 坐标容器
        self.cor_ris1_x = None; self.cor_ris1_y = None; self.cor_ris1_z = None
        self.cor_ris2_x = None; self.cor_ris2_y = None; self.cor_ris2_z = None
        self.cor_ris3_x = None; self.cor_ris3_y = None; self.cor_ris3_z = None
        self.cor_ris4_x = None; self.cor_ris4_y = None; self.cor_ris4_z = None

        self.center_ris1_x = None; self.center_ris1_y = None; self.center_ris1_z = None
        self.center_ris2_x = None; self.center_ris2_y = None; self.center_ris2_z = None
        self.center_ris3_x = None; self.center_ris3_y = None; self.center_ris3_z = None
        self.center_ris4_x = None; self.center_ris4_y = None; self.center_ris4_z = None

        # 信道容器
        self.g1 = None; self.g2 = None; self.g3 = None; self.g4 = None
        self.u1 = None; self.u2 = None; self.u3 = None; self.u4 = None
        self.h12 = None; self.h13 = None; self.h14 = None
        self.h23 = None; self.h24 = None; self.h34 = None
        self.Los = None


def sset_ris(z, ds, theta_deg, phi_deg, Nx, Ny, d):
    """生成 Nx × Ny 平面阵的 3D 坐标，返回 1D 数组（长度 M = Nx*Ny）"""
    theta = np.deg2rad(theta_deg)
    phi = np.deg2rad(phi_deg)

    start_x = ds * np.cos(theta)
    start_y = ds * np.sin(theta)

    # 水平方向偏移（沿 phi 方向，Nx 个）
    x_offsets = np.arange(Nx) * d * np.cos(phi)
    y_offsets = np.arange(Nx) * d * np.sin(phi)

    # 垂直方向偏移（沿 z 轴，Ny 个，从上到下）
    z_offsets = (Ny - 1 - np.arange(Ny)) * d

    # 组合成 3D 网格（行主序）
    cor_x = np.zeros(Nx * Ny)
    cor_y = np.zeros(Nx * Ny)
    cor_z = np.zeros(Nx * Ny)
    for i in range(Nx):        # 水平
        for j in range(Ny):    # 垂直
            k = i * Ny + j
            cor_x[k] = start_x + x_offsets[i]
            cor_y[k] = start_y + y_offsets[i]
            cor_z[k] = z + z_offsets[j]

    center_x = start_x + (Nx - 1) / 2 * d * np.cos(phi)
    center_y = start_y + (Nx - 1) / 2 * d * np.sin(phi)
    center_z = z + (Ny - 1) / 2 * d

    return cor_x, cor_y, cor_z, center_x, center_y, center_z


def set_4_ris(env: Env):
    M = env.M; d = env.d
    Nx, Ny = env.Nx, env.Ny
    p1, p2, p3, p4 = 180, 90, 90, 0

    # RIS 1
    x1, y1, z1 = 5.1463, 5.0, 1.0
    theta1 = np.rad2deg(np.arctan2(y1, x1)); r1 = np.sqrt(x1 ** 2 + y1 ** 2)
    (env.cor_ris1_x, env.cor_ris1_y, env.cor_ris1_z,
     env.center_ris1_x, env.center_ris1_y, env.center_ris1_z) = sset_ris(
        z1, r1, theta1, p1, Nx, Ny, d)

    # RIS 2
    x2, y2, z2 = 3.9, 6.7, 1.0
    theta2 = np.rad2deg(np.arctan2(y2, x2)); r2 = np.sqrt(x2 ** 2 + y2 ** 2)
    (env.cor_ris2_x, env.cor_ris2_y, env.cor_ris2_z,
     env.center_ris2_x, env.center_ris2_y, env.center_ris2_z) = sset_ris(
        z2, r2, theta2, p2, Nx, Ny, d)

    # RIS 3（虚拟位置，仅避免 nan）
    x3, y3, z3 = 4.5, 6.0, 1.0
    theta3 = np.rad2deg(np.arctan2(y3, x3)); r3 = np.sqrt(x3 ** 2 + y3 ** 2)
    (env.cor_ris3_x, env.cor_ris3_y, env.cor_ris3_z,
     env.center_ris3_x, env.center_ris3_y, env.center_ris3_z) = sset_ris(
        z3, r3, theta3, p3, Nx, Ny, d)

    # RIS 4（虚拟位置，仅避免 nan）
    x4, y4, z4 = 4.0, 6.5, 1.0
    theta4 = np.rad2deg(np.arctan2(y4, x4)); r4 = np.sqrt(x4 ** 2 + y4 ** 2)
    (env.cor_ris4_x, env.cor_ris4_y, env.cor_ris4_z,
     env.center_ris4_x, env.center_ris4_y, env.center_ris4_z) = sset_ris(
        z4, r4, theta4, p4, Nx, Ny, d)

    return env