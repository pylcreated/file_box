#模型交互
import json
import re
from openai import OpenAI

from config import API_KEY, BASE_URL, MODEL_NAME, PARAM_NAMES, PARAM_RANGES
from peak_finder import EXPLORE_PHASE

_client = OpenAI(api_key=API_KEY, base_url=BASE_URL)


def _extract_json_from_text(text):
    """从任意文本中提取 JSON 对象"""
    if not text:
        return None

    # 优先匹配嵌套 JSON
    json_match = re.search(r"\{[^{}]*\}", text, re.DOTALL)
    if json_match:
        try:
            return json.loads(json_match.group())
        except json.JSONDecodeError:
            pass

    # 尝试更宽松的匹配（允许内部有嵌套括号）
    json_match = re.search(r"\{.*\}", text, re.DOTALL)
    if json_match:
        try:
            return json.loads(json_match.group())
        except json.JSONDecodeError:
            pass

    return None


def request_all_params(ris_id, context, best_gain, best_params,
                       iteration, recommended_region=None):
    if iteration <= EXPLORE_PHASE:
        phase_hint = (
            "【当前阶段：粗网格探索（前50轮）】\n"
            "- 目标：快速覆盖所有大区域\n"
            "- 每个区域只探索 1~2 次\n"
            "- 优先跳到 UCB 排名 Top1 的区域"
        )
    else:
        phase_hint = (
            "【当前阶段：细网格精修（50轮后）】\n"
            "- 目标：在最优区域内精细搜索峰顶\n"
            "- 在 Top3 区域之间细调"
        )

    system_prompt = f"""你是一个超表面相位调控专家。
你会收到五层信息：全局规律 / 局部趋势 / 区域分析 / 精英存档 / UCB 探索推荐 / 数据表。

【关键策略 - UCB 分层探索】
{phase_hint}

参数定义与范围：
- h_grad (0.0~1.5):      水平梯度
- v_grad (-0.5~0.5):     垂直梯度
- curvature (0.0~2.0):   二次曲率
- offset (0.0~4.0):      全局偏移
- row_variation (0.0~0.5): 行间微扰
- edge_boost (0.0~1.0):  边缘增强

【输出格式 - 严格】
你必须在回答的最后，输出一行 JSON，包含 6 个参数。
格式：{{"h_grad": 数字, "v_grad": 数字, "curvature": 数字, "offset": 数字, "row_variation": 数字, "edge_boost": 数字}}

【最后强制要求】
- 回答必须以 JSON 结尾
- 不要加 markdown 代码块标记（如 ```json）
- 直接输出花括号开头的内容
- 6 个参数一个都不能少

示例输出格式：
分析：h_grad 影响最大，curvature 次之。当前区域(2,2)已收敛，跳到(4,3)。
{{"h_grad": 1.20, "v_grad": 0.1, "curvature": 0.9, "offset": 0.2, "row_variation": 0.1, "edge_boost": 0.3}}"""

    rec_text = ""
    if recommended_region:
        rec_text = f"\n【Python UCB 推荐 Top1】{recommended_region}"

    user_prompt = f"""【迭代轮次】{iteration}
【优化对象】RIS{ris_id}
【历史最佳增益】{best_gain:.2f} dB
【历史最佳参数】{json.dumps(best_params, ensure_ascii=False)}{rec_text}

{context}

请先输出【规律分析】，然后以 JSON 格式输出 6 个参数。"""

    # ================= API 调用 =================
    try:
        response = _client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.7,
            max_tokens=1500,
            timeout=30,
            stream=False,
        )
    except Exception as e:
        print(f"  ⚠️ API 调用失败: {e}")
        return "（API 失败）", dict(best_params)

    message = response.choices[0].message
    content = (message.content or "").strip()

    # ================= 调试输出 =================
    print(f"  [DEBUG] content 长度: {len(content)}")
    if len(content) > 0:
        print(f"  [DEBUG] 前 200 字符: {repr(content[:200])}")
    else:
        print(f"  [DEBUG] content 为空！")

    # 如果 content 为空，尝试 reasoning_content
    if not content:
        reasoning = getattr(message, "reasoning_content", None)
        if reasoning:
            print(f"  [DEBUG] 使用 reasoning_content（长度 {len(reasoning)}）")
            content = reasoning
        else:
            print(f"  ⚠️ content 和 reasoning_content 都为空，沿用历史最佳参数")
            return "（模型未返回内容）", dict(best_params)

    # ================= 提取分析部分 =================
    analysis = ""
    m = re.search(r"【规律分析】(.*?)(?:【参数】|\{)", content, re.DOTALL)
    if m:
        analysis = m.group(1).strip()
    else:
        # 如果没有【规律分析】标记，取 JSON 之前的文本作为分析
        json_pos = content.find("{")
        if json_pos > 0:
            analysis = content[:json_pos].strip()

    # ================= 提取 JSON 参数 =================
    params = _extract_json_from_text(content)

    # ★ 兜底1：如果没找到 JSON，尝试从 reasoning_content 里找
    if params is None:
        reasoning = getattr(message, "reasoning_content", None)
        if reasoning:
            params = _extract_json_from_text(reasoning)

    # ★ 兜底2：如果还是没找到，沿用历史最佳参数
    if params is None:
        print(f"  ⚠️ 未找到 JSON，沿用历史最佳参数")
        return analysis or "（未找到 JSON）", dict(best_params)

    # ================= 参数裁剪到合法范围 =================
    for key in PARAM_NAMES:
        if key not in params:
            params[key] = best_params.get(key, 0.0)
        lo, hi = PARAM_RANGES[key]
        try:
            params[key] = float(max(lo, min(hi, float(params[key]))))
        except (ValueError, TypeError):
            params[key] = best_params.get(key, 0.0)

    return analysis, params


def request_global_summary(full_history, current_best_gain):
    lines = ["h_grad | v_grad | curv  | offset | row_var | edge   | 增益(dB)",
             "-" * 76]
    for params, gain in full_history[-30:]:
        lines.append(
            f"{params['h_grad']:>6.2f} | "
            f"{params['v_grad']:>6.2f} | "
            f"{params['curvature']:>5.2f} | "
            f"{params['offset']:>6.2f} | "
            f"{params['row_variation']:>7.2f} | "
            f"{params['edge_boost']:>6.2f} | "
            f"{gain:>8.2f}"
        )
    history_text = "\n".join(lines)

    system_prompt = """你是一个超表面相位调控专家。
请基于历史参数-增益表，总结出稳定的规律，作为后续迭代的知识基础。

【输出格式】
直接输出 3~5 条编号的规律，每条一句话。"""

    user_prompt = f"""当前最佳增益：{current_best_gain:.2f} dB
完整历史（最近 30 条）：
{history_text}
请总结全局规律。"""

    try:
        response = _client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.4,
            max_tokens=500,
            timeout=30,
            stream=False,
        )
        content = response.choices[0].message.content or ""
        return content.strip() or "（全局规律为空）"
    except Exception as e:
        print(f"  ⚠️ 全局规律刷新失败: {e}")
        return "（全局规律刷新失败）"