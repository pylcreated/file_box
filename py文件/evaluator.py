#信道增益计算
import numpy as np


def compute_H(env, phi1, phi2, phi3, phi4):
    g1 = env.g1.flatten(); g2 = env.g2.flatten()
    g3 = env.g3.flatten(); g4 = env.g4.flatten()
    u1 = env.u1.flatten(); u2 = env.u2.flatten()
    u3 = env.u3.flatten(); u4 = env.u4.flatten()
    h12, h13, h14 = env.h12, env.h13, env.h14
    h23, h24, h34 = env.h23, env.h24, env.h34
    D1 = np.diag(phi1); D2 = np.diag(phi2)
    D3 = np.diag(phi3); D4 = np.diag(phi4)
    return (
        g1 @ D1 @ h12 @ D2 @ h23 @ D3 @ h34 @ D4 @ u4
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
        + env.Los
    )


def make_evaluator(env):
    """双 RIS 模式：优化 phi1 + phi2，phi3=phi4=1。"""
    def eval_two(m1, m2):
        try:
            m1 = np.clip(np.round(m1), 0, 3).astype(int)
            m2 = np.clip(np.round(m2), 0, 3).astype(int)
            phi1 = np.exp(1j * m1.flatten(order='C') * (np.pi / 2))
            phi2 = np.exp(1j * m2.flatten(order='C') * (np.pi / 2))
            H = compute_H(env, phi1, phi2,
                          np.ones(env.M), np.ones(env.M))
            return 20 * np.log10(np.abs(H) + 1e-12)
        except Exception:
            return -100.0

    return eval_two