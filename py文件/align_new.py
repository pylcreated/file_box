import numpy as np
from utils import Q2bit


def Align_New(env, times=50, flag_ris_num=2):
    M = env.M

    phi1 = np.ones(M, dtype=complex)
    phi2 = np.ones(M, dtype=complex)
    phi3 = np.ones(M, dtype=complex)
    phi4 = np.ones(M, dtype=complex)

    dB_H = []

    for _ in range(times):
        g1, g2, g3, g4 = env.g1.flatten(), env.g2.flatten(), env.g3.flatten(), env.g4.flatten()
        u1, u2, u3, u4 = env.u1.flatten(), env.u2.flatten(), env.u3.flatten(), env.u4.flatten()
        h12, h13, h14 = env.h12, env.h13, env.h14
        h23, h24, h34 = env.h23, env.h24, env.h34
        Los = env.Los

        D_g1, D_g2 = np.diag(g1), np.diag(g2)
        D_g3, D_g4 = np.diag(g3), np.diag(g4)

        if flag_ris_num >= 1:
            D_p2, D_p3, D_p4 = np.diag(phi2), np.diag(phi3), np.diag(phi4)
            A = D_g1 @ h12 @ D_p2 @ h23 @ D_p3 @ h34 @ D_p4 @ u4
            B = D_g1 @ h12 @ D_p2 @ h23 @ D_p3 @ u3
            C = D_g1 @ h12 @ D_p2 @ h24 @ D_p4 @ u4
            D = D_g1 @ h12 @ D_p2 @ u2
            E = D_g1 @ h13 @ D_p3 @ h34 @ D_p4 @ u4
            F = D_g1 @ h13 @ D_p3 @ u3
            G = D_g1 @ h14 @ D_p4 @ u4
            H = D_g1 @ u1
            I = g2 @ D_p2 @ h23 @ D_p3 @ u3
            J = g2 @ D_p2 @ h23 @ D_p3 @ h34 @ D_p4 @ u4
            K = g2 @ D_p2 @ h24 @ D_p4 @ u4
            L = g2 @ D_p2 @ u2
            Mv = g3 @ D_p3 @ h34 @ D_p4 @ u4
            Nv = g3 @ D_p3 @ u3
            O, P = g4 @ D_p4 @ u4, Los
            phi1 = (I + J + K + L + Mv + Nv + O + P) / (A + B + C + D + E + F + G + H + 1e-12)
            phi1 /= np.abs(phi1) + 1e-12

        if flag_ris_num >= 2:
            D_p1, D_p3, D_p4 = np.diag(phi1), np.diag(phi3), np.diag(phi4)
            gh1 = np.diag(g1 @ D_p1 @ h12)
            A = gh1 @ h23 @ D_p3 @ h34 @ D_p4 @ u4
            B = gh1 @ h23 @ D_p3 @ u3
            C = gh1 @ h24 @ D_p4 @ u4
            D = gh1 @ u2
            E = D_g2 @ h23 @ D_p3 @ u3
            F = D_g2 @ h23 @ D_p3 @ h34 @ D_p4 @ u4
            G = D_g2 @ h24 @ D_p4 @ u4
            H = D_g2 @ u2
            I = g1 @ D_p1 @ h13 @ D_p3 @ h34 @ D_p4 @ u4
            J = g1 @ D_p1 @ h13 @ D_p3 @ u3
            K = g1 @ D_p1 @ h14 @ D_p4 @ u4
            L = g1 @ D_p1 @ u1
            Mv = g3 @ D_p3 @ h34 @ D_p4 @ u4
            Nv = g3 @ D_p3 @ u3
            O, P = g4 @ D_p4 @ u4, Los
            phi2 = (I + J + K + L + Mv + Nv + O + P) / (A + B + C + D + E + F + G + H + 1e-12)
            phi2 /= np.abs(phi2) + 1e-12

        if flag_ris_num >= 3:
            D_p1, D_p2, D_p4 = np.diag(phi1), np.diag(phi2), np.diag(phi4)
            gh12 = np.diag(g1 @ D_p1 @ h12 @ D_p2 @ h23)
            gh13 = np.diag(g1 @ D_p1 @ h13)
            gh23 = np.diag(g2 @ D_p2 @ h23)
            A = gh12 @ h34 @ D_p4 @ u4
            B = gh12 @ u3
            C = gh13 @ h34 @ D_p4 @ u4
            D = gh13 @ u3
            E = gh23 @ u3
            F = gh23 @ h34 @ D_p4 @ u4
            G = D_g3 @ h34 @ D_p4 @ u4
            H = D_g3 @ u3
            I = g1 @ D_p1 @ h12 @ D_p2 @ h24 @ D_p4 @ u4
            J = g1 @ D_p1 @ h12 @ D_p2 @ u2
            K = g1 @ D_p1 @ h14 @ D_p4 @ u4
            L = g1 @ D_p1 @ u1
            Mv = g2 @ D_p2 @ h24 @ D_p4 @ u4
            Nv = g2 @ D_p2 @ u2
            O, P = g4 @ D_p4 @ u4, Los
            phi3 = (I + J + K + L + Mv + Nv + O + P) / (A + B + C + D + E + F + G + H + 1e-12)
            phi3 /= np.abs(phi3) + 1e-12

        if flag_ris_num >= 4:
            D_p1, D_p2, D_p3 = np.diag(phi1), np.diag(phi2), np.diag(phi3)
            D_4a = np.diag(g1 @ D_p1 @ h12 @ D_p2 @ h23 @ D_p3 @ h34)
            D_4b = np.diag(g1 @ D_p1 @ h12 @ D_p2 @ h24)
            D_4d = np.diag(g3 @ D_p3 @ h34)
            D_4e = np.diag(g2 @ D_p2 @ h24)
            D_4f = np.diag(g2 @ D_p2 @ h23 @ D_p3 @ h34)
            D_4g = np.diag(g1 @ D_p1 @ h14)
            D_4h = np.diag(g1 @ D_p1 @ h13 @ D_p3 @ h34)
            A, B, C = D_4a @ u4, D_4b @ u4, D_g4 @ u4
            D, E, F = D_4d @ u4, D_4e @ u4, D_4f @ u4
            G, H = D_4g @ u4, D_4h @ u4
            I = g1 @ D_p1 @ h12 @ D_p2 @ h23 @ D_p3 @ u3
            J = g1 @ D_p1 @ h12 @ D_p2 @ u2
            K = g1 @ D_p1 @ h13 @ D_p3 @ u3
            L = g1 @ D_p1 @ u1
            Mv = g2 @ D_p2 @ h23 @ D_p3 @ u3
            Nv = g2 @ D_p2 @ u2
            O, P = g3 @ D_p3 @ u3, Los
            phi4 = (I + J + K + L + Mv + Nv + O + P) / (A + B + C + D + E + F + G + H + 1e-12)
            phi4 /= np.abs(phi4) + 1e-12

        phi1 = Q2bit(phi1)
        phi2 = Q2bit(phi2)
        phi3 = Q2bit(phi3)
        phi4 = Q2bit(phi4)

        D_p1, D_p2, D_p3, D_p4 = np.diag(phi1), np.diag(phi2), np.diag(phi3), np.diag(phi4)
        H = (g1 @ D_p1 @ h12 @ D_p2 @ h23 @ D_p3 @ h34 @ D_p4 @ u4
             + g1 @ D_p1 @ h12 @ D_p2 @ h23 @ D_p3 @ u3
             + g1 @ D_p1 @ h12 @ D_p2 @ h24 @ D_p4 @ u4
             + g1 @ D_p1 @ h12 @ D_p2 @ u2
             + g1 @ D_p1 @ h13 @ D_p3 @ h34 @ D_p4 @ u4
             + g1 @ D_p1 @ h13 @ D_p3 @ u3
             + g1 @ D_p1 @ h14 @ D_p4 @ u4
             + g1 @ D_p1 @ u1
             + g2 @ D_p2 @ h23 @ D_p3 @ u3
             + g2 @ D_p2 @ h23 @ D_p3 @ h34 @ D_p4 @ u4
             + g2 @ D_p2 @ h24 @ D_p4 @ u4
             + g2 @ D_p2 @ u2
             + g3 @ D_p3 @ h34 @ D_p4 @ u4
             + g3 @ D_p3 @ u3
             + g4 @ D_p4 @ u4)
        dB_H.append(float(20 * np.log10(np.abs(H) + 1e-12)))

    return phi1, phi2, phi3, phi4, dB_H
