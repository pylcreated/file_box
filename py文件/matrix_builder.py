#参数生成矩阵
import numpy as np


def construct_matrix(params, N=16):
    h_grad = params.get("h_grad", 0.5)
    v_grad = params.get("v_grad", 0.0)
    curvature = params.get("curvature", 0.5)
    offset = params.get("offset", 0.0)
    row_variation = params.get("row_variation", 0.0)
    edge_boost = params.get("edge_boost", 0.0)

    center = (N - 1) / 2.0
    matrix = np.zeros((N, N), dtype=float)

    for i in range(N):
        for j in range(N):
            phase = h_grad * j
            phase += v_grad * i
            phase += curvature * (((i - center) ** 2 + (j - center) ** 2) / (N * N))
            phase += offset
            phase += row_variation * np.sin(i * 0.7)
            if i < 2 or j < 2 or i > N - 3 or j > N - 3:
                phase += edge_boost
            matrix[i, j] = phase

    return np.round(matrix).astype(int) % 4