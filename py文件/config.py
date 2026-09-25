import os
import numpy as np

from env_setup import Env, set_4_ris
from channel_calc import cal_channel
from align_new import Align_New

# ================= API 配置 =================
API_KEY = "sk-qyoigryshjkbjdxadhbpsevlbbykjjgqaicnmbvdyabaozwz"
BASE_URL = "https://api.siliconflow.cn/v1"
MODEL_NAME = "Qwen/Qwen2.5-7B-Instruct"

# API_KEY = "da3103f8e8f640379e68dd8e6803a35d.T2B1FjCgQuskn2sZ"  # 你的智谱API Key
# BASE_URL = "https://open.bigmodel.cn/api/paas/v4/"              # 智谱端点不变
# MODEL_NAME = "glm-4.7-flash"                                    # 从 glm-4-flash 升级

# ================= 配置区 =================
# API_KEY = "sk-150fa6c04a954701a91f7a95dfa01ebc"
# BASE_URL = "https://api.deepseek.com"
# MODEL_NAME = "deepseek-v4-flash"      # 推荐 Flash 版，性价比高
# ==========================================
# ================= 迭代配置 =================
N_ITERATIONS = 30
N_LOCAL_SEARCH = 300
PATIENCE = 50
GLOBAL_SUMMARY_INTERVAL = 10

# ================= 两阶段配置 =================
PHASE1_END = 15           # 前 50 轮：广度优先
PHASE1_MAX_VISITS = 2        # 阶段1：每个区域最多探索 2 次
PHASE2_TOP_K = 5             # 阶段2：只保留 Top5 区域深挖
PHASE2_MAX_VISITS = 1000     # 阶段2：允许深度探索
UCB_C = 3.0                  # UCB 平衡系数

# ================= 参数范围 =================
PARAM_RANGES = {
    "h_grad":       (0.0, 1.5),
    "v_grad":       (-0.5, 0.5),
    "curvature":    (0.0, 2.0),
    "offset":       (0.0, 4.0),
    "row_variation":(0.0, 0.5),
    "edge_boost":   (0.0, 1.0),
}
PARAM_NAMES = list(PARAM_RANGES.keys())

DEFAULT_PARAMS = {
    "h_grad": 0.5, "v_grad": 0.0, "curvature": 0.5,
    "offset": 0.0, "row_variation": 0.0, "edge_boost": 0.0,
}

# ================= 文件路径 =================
AGENT_RESULT_DIR = "agent_result"
RESULT_IMG_DIR = "结果图"


# ================= 环境初始化 =================
def init_env():
    np.random.seed(42)
    env = Env()
    env.Nx = 16
    env.Ny = 16
    env.M = env.Nx * env.Ny
    set_4_ris(env)
    cal_channel(env)

    _, _, _, _, dB_list_base = Align_New(env, times=50, flag_ris_num=2)
    base_gain = max(dB_list_base)

    return env, base_gain