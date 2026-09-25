import numpy as np


def rreshape(matrix, A, B):
    """MATLAB 风格的 reshape（列优先 / Fortran order）。
    如果输入为向量，直接按列优先重塑为 (A,B)。
    """
    return np.reshape(matrix, (A, B), order='F')


def Q2bit(phi):
    """将复数相位量化为 2-bit 相位：0, 90, 180, 270 度（返回单位幅度的复数）。
    输入 phi 可为向量或矩阵（complex）。
    """
    phase = np.angle(phi) % (2 * np.pi)
    Phase = np.zeros_like(phi, dtype=complex)

    Phase[phase < np.pi / 2] = np.exp(1j * 0)
    Phase[(phase >= np.pi / 2) & (phase < np.pi)] = np.exp(1j * np.pi / 2)
    Phase[(phase >= np.pi) & (phase < 3 * np.pi / 2)] = np.exp(1j * np.pi)
    Phase[phase >= 3 * np.pi / 2] = np.exp(1j * 3 * np.pi / 2)

    return Phase


def coding_0123(phi1, phi2, phi3, phi4, Nx, Ny, num=4, flag1=0, flag_deg=0):
    """将输入相位（复数向量/矩阵）量化为 0/1/2/3 码本（整数矩阵）。
    返回四个 Nx x Ny 的整数矩阵（如果 num < k 则返回全 0 矩阵）。
    """
    flag_rad = np.deg2rad(flag_deg % 360)

    def quantize(phi):
        ph = np.angle(phi) % (2 * np.pi)
        code = np.zeros(ph.shape, dtype=int)
        # 将分区相对于 flag_rad 划分为 4 区间
        # 注意：这里直接以区间边界 flag_rad + {0, pi/2, pi, 3pi/2}
        boundaries = (flag_rad, flag_rad + np.pi / 2, flag_rad + np.pi, flag_rad + 3 * np.pi / 2)
        # 归一到 [0,2pi)
        ph_shifted = (ph - flag_rad) % (2 * np.pi)
        code[(ph_shifted >= 0) & (ph_shifted < np.pi / 2)] = 0
        code[(ph_shifted >= np.pi / 2) & (ph_shifted < np.pi)] = 1
        code[(ph_shifted >= np.pi) & (ph_shifted < 3 * np.pi / 2)] = 2
        code[ph_shifted >= 3 * np.pi / 2] = 3
        return code

    M = Nx * Ny
    # 保证输入为一维向量或与 M 匹配
    def to_vec(x):
        if x is None:
            return np.zeros(M, dtype=complex)
        arr = np.asarray(x).flatten()
        if arr.size != M:
            # 尝试截取或填充
            a = np.zeros(M, dtype=complex)
            a[:min(arr.size, M)] = arr[:M]
            return a
        return arr

    v1 = to_vec(phi1)
    v2 = to_vec(phi2)
    v3 = to_vec(phi3)
    v4 = to_vec(phi4)

    Phase1 = quantize(v1).reshape((Nx, Ny), order='F') if num >= 1 else np.zeros((Nx, Ny), dtype=int)
    Phase2 = quantize(v2).reshape((Nx, Ny), order='F') if num >= 2 else np.zeros((Nx, Ny), dtype=int)
    Phase3 = quantize(v3).reshape((Nx, Ny), order='F') if num >= 3 else np.zeros((Nx, Ny), dtype=int)
    Phase4 = quantize(v4).reshape((Nx, Ny), order='F') if num >= 4 else np.zeros((Nx, Ny), dtype=int)

    return Phase1, Phase2, Phase3, Phase4
