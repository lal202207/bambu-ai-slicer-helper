"""AI 推荐模块。

支持从 .env 或动态传入的 API 配置，
调用 OpenAI 兼容接口，解析返回的 JSON 为 TargetParams。
"""

import json
import os

import httpx
from dotenv import load_dotenv

from src.ai_prompt import build_user_prompt, get_system_prompt
from src.models import (
    ModelFeatures,
    OptimizationTarget,
    ParamDetail,
    TargetParams,
)

# 默认配置
_DEFAULT_BASE_URL = "https://api.siliconflow.cn/v1"
_DEFAULT_MODEL = "Qwen/Qwen2.5-72B-Instruct"


def _load_env_config() -> dict:
    """从 .env 加载 AI 配置（备用配置源）。"""
    load_dotenv()
    api_key = os.getenv("AI_API_KEY", "")
    return {
        "api_key": api_key if api_key else None,
        "base_url": os.getenv("AI_API_BASE_URL", _DEFAULT_BASE_URL).rstrip("/"),
        "model": os.getenv("AI_MODEL", _DEFAULT_MODEL),
    }


def recommend_via_ai(
    model: ModelFeatures,
    material: str,
    target: OptimizationTarget,
    api_config: dict | None = None,
) -> TargetParams | None:
    """通过 AI API 获取参数推荐。

    Args:
        model: 模型特征
        material: 材料名称
        target: 优化目标
        api_config: 可选，动态传入的 API 配置
            {"api_key": str, "base_url": str, "model": str}
            为 None 时从 .env 读取

    Returns:
        TargetParams: 推荐参数，或 None（失败时回退规则引擎）
    """
    # 确定 API 配置：优先用动态传入，其次 .env
    if api_config:
        config = {
            "api_key": api_config.get("api_key") or None,
            "base_url": (api_config.get("base_url") or _DEFAULT_BASE_URL).rstrip("/"),
            "model": api_config.get("model") or _DEFAULT_MODEL,
        }
    else:
        config = _load_env_config()

    if not config["api_key"]:
        return None

    # 按优化目标选择对应提示词
    system_prompt = get_system_prompt(target)
    user_msg = build_user_prompt(model, material, target)

    payload = {
        "model": config["model"],
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_msg},
        ],
        "temperature": 0.3,
        "max_tokens": 1024,
    }

    headers = {
        "Authorization": f"Bearer {config['api_key']}",
        "Content-Type": "application/json",
    }

    url = f"{config['base_url']}/chat/completions"

    try:
        with httpx.Client(timeout=30) as client:
            resp = client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
    except Exception:
        return None

    try:
        content = data["choices"][0]["message"]["content"]
        result = json.loads(content)
    except (KeyError, IndexError, json.JSONDecodeError):
        return None

    return _parse_response(result)


def _parse_response(data: dict) -> TargetParams | None:
    """解析 AI 返回的 JSON 为 TargetParams（含 explanations）。"""
    try:
        reasons = data.get("reasons", {})
        inc_dec = data.get("increase_decrease", {})

        # 构建 explanations
        explanations: dict[str, ParamDetail] = {}
        for param_key, detail in inc_dec.items():
            if isinstance(detail, dict):
                explanations[param_key] = ParamDetail(
                    reason=reasons.get(param_key, ""),
                    increase_effect=detail.get("increase", ""),
                    decrease_effect=detail.get("decrease", ""),
                )

        return TargetParams(
            layer_height=float(data["layer_height"]),
            line_width=float(data["line_width"]),
            wall_loops=int(data["wall_loops"]),
            sparse_infill_density=int(data["sparse_infill_density"]),
            support_enabled=bool(data["support_enabled"]),
            support_threshold_angle=float(data.get("support_threshold_angle", 50)),
            # 新参数（AI 可能返回也可能不返回，用 get 兜底）
            top_shell_layers=int(data.get("top_shell_layers", 3)),
            bottom_shell_layers=int(data.get("bottom_shell_layers", 3)),
            sparse_infill_pattern=data.get("sparse_infill_pattern", "grid"),
            outer_wall_speed=int(data.get("outer_wall_speed", 200)),
            inner_wall_speed=int(data.get("inner_wall_speed", 300)),
            sparse_infill_speed=int(data.get("sparse_infill_speed", 250)),
            top_surface_speed=int(data.get("top_surface_speed", 200)),
            travel_speed=int(data.get("travel_speed", 500)),
            initial_layer_speed=int(data.get("initial_layer_speed", 50)),
            bridge_speed=int(data.get("bridge_speed", 50)),
            default_acceleration=int(data.get("default_acceleration", 10000)),
            support_type=data.get("support_type", "normal"),
            nozzle_temperature=int(data.get("nozzle_temperature", 220)),
            bed_temperature=int(data.get("bed_temperature", 55)),
            # 理由
            layer_height_reason=reasons.get("layer_height", ""),
            line_width_reason=reasons.get("line_width", ""),
            wall_loops_reason=reasons.get("wall_loops", ""),
            infill_density_reason=reasons.get("sparse_infill_density", ""),
            support_reason=reasons.get("support", ""),
            explanations=explanations,
        )
    except (KeyError, TypeError, ValueError):
        return None