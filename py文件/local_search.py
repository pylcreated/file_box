#贪心爬山
import numpy as np


def local_search_two(m1, m2, eval_fn, n_iter=300, patience=50):
    best1 = m1.copy()
    best2 = m2.copy()
    best_gain = eval_fn(best1, best2)
    no_improve = 0

    for _ in range(n_iter):
        target = np.random.randint(0, 2)
        i = np.random.randint(0, 16)
        j = np.random.randint(0, 16)
        cur = best1[i, j] if target == 0 else best2[i, j]

        improved = False
        for new_val in range(4):
            if new_val == cur:
                continue
            t1 = best1.copy(); t2 = best2.copy()
            if target == 0:
                t1[i, j] = new_val
            else:
                t2[i, j] = new_val
            g = eval_fn(t1, t2)
            if g > best_gain:
                best_gain = g
                best1 = t1
                best2 = t2
                improved = True
                break

        if improved:
            no_improve = 0
        else:
            no_improve += 1
            if no_improve >= patience:
                break

    return best1, best2, best_gain