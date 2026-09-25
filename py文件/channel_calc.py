import numpy as np
from env_setup import Env


def calc_h_matrix(pos1, pos2, K, lambda_, BB):
    diff = pos1[:, None, :] - pos2[None, :, :]
    dis = np.sqrt(np.sum(diff ** 2, axis=-1))
    dis = np.maximum(dis, 1e-3)        
    dis_h = np.sqrt(BB) / (dis ** (K / 2))
    return dis_h * np.exp(1j * 2 * np.pi * dis / lambda_)


def calc_g(pos, Tx, K, lambda_, BB):
    dis = np.sqrt(np.sum((pos - Tx) ** 2, axis=-1))
    dis = np.maximum(dis, 1e-3)   
    return (np.sqrt(BB) / (dis ** (K / 2)) *
            np.exp(1j * 2 * np.pi * dis / lambda_)).reshape(1, -1)


def calc_u(pos, Rx, K, lambda_, BB):
    dis = np.sqrt(np.sum((pos - Rx) ** 2, axis=-1))
    dis = np.maximum(dis, 1e-3)    
    return (np.sqrt(BB) / (dis ** (K / 2)) *
            np.exp(1j * 2 * np.pi * dis / lambda_)).reshape(-1, 1)

def cal_channel(env: Env, K=2):
    lambda_, BB = env.lambda_, env.BB
    Tx, Rx = env.Tx, env.Rx

    def pos(rx_, ry_, rz_):
        return np.stack([rx_, ry_, rz_], axis=-1)

    p1 = pos(env.cor_ris1_x, env.cor_ris1_y, env.cor_ris1_z)
    p2 = pos(env.cor_ris2_x, env.cor_ris2_y, env.cor_ris2_z)
    p3 = pos(env.cor_ris3_x, env.cor_ris3_y, env.cor_ris3_z)
    p4 = pos(env.cor_ris4_x, env.cor_ris4_y, env.cor_ris4_z)

    env.g1 = calc_g(p1, Tx, K, lambda_, BB)
    env.g2 = calc_g(p2, Tx, K, lambda_, BB)
    env.g3 = calc_g(p3, Tx, K, lambda_, BB)
    env.g4 = calc_g(p4, Tx, K, lambda_, BB)

    env.u1 = calc_u(p1, Rx, K, lambda_, BB)
    env.u2 = calc_u(p2, Rx, K, lambda_, BB)
    env.u3 = calc_u(p3, Rx, K, lambda_, BB)
    env.u4 = calc_u(p4, Rx, K, lambda_, BB)

    env.h12 = calc_h_matrix(p1, p2, K, lambda_, BB)
    env.h13 = calc_h_matrix(p1, p3, K, lambda_, BB)
    env.h14 = calc_h_matrix(p1, p4, K, lambda_, BB)
    env.h23 = calc_h_matrix(p2, p3, K, lambda_, BB)
    env.h24 = calc_h_matrix(p2, p4, K, lambda_, BB)
    env.h34 = calc_h_matrix(p3, p4, K, lambda_, BB)

    env.Los = 0
    return env