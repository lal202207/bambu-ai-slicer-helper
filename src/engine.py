"""规则引擎模块。

加载 YAML 规则配置，根据材料和优化目标匹配推荐参数。
"""

import os
from typing import Any

import yaml

from src.models import (
    ModelFeatures,
    OptimizationTarget,
    ParamDetail,
    TargetParams,
)

_CONFIG_PATH = os.path.join(os.path.dirname(__file__), "..", "config", "plastics.yaml")

# 调大/调小效果知识库
# 格式: {参数名: (调大效果, 调小效果)}
_PARAM_EFFECTS: dict[str, tuple[str, str]] = {
    "layer_height": (
        "层纹更明显，表面粗糙度增加，但打印时间减少",
        "表面更光滑细腻，细节还原度提高，但打印时间明显增加",
    ),
    "line_width": (
        "层间粘合更强，模型更结实，但表面精度下降",
        "细节更精细、外壁更平滑，但整体强度降低",
    ),
    "wall_loops": (
        "外壳更强固，耐冲击性显著提高，但耗材和打印时间增加",
        "外壳变薄，结构强度降低，但省料省时",
    ),
    "sparse_infill_density": (
        "内部更结实，抗压承载力显著提高，但耗材和时间大幅增加",
        "省料省时，但模型强度显著降低，顶面可能下沉",
    ),
    "top_shell_layers": (
        "顶面更光滑，不会露出内部填充，但打印时间增加",
        "顶面可能看到填充纹路，强度降低，但效率提高",
    ),
    "bottom_shell_layers": (
        "底面更密实，减少底部拉丝风险",
        "底面可能不够密实，影响首层附着",
    ),
    "outer_wall_speed": (
        "打印速度更快，但外壁质量下降，表面可能出现抖动纹",
        "外壁更光滑、精度更高，但打印时间增加",
    ),
    "inner_wall_speed": (
        "打印速度更快，但可能影响内外壁粘合",
        "内外壁粘合更好，强度略增，但时间增加",
    ),
    "sparse_infill_speed": (
        "填充打印更快，整体时间减少",
        "填充更密实，但时间增加明显",
    ),
    "top_surface_speed": (
        "顶面打印更快，但表面质量下降",
        "顶面更光滑，有效消除层纹",
    ),
    "travel_speed": (
        "空移更快，整体时间减少，但可能增加震动",
        "打印头移动更稳，减少拉丝风险",
    ),
    "initial_layer_speed": (
        "首层更快，但附着风险增加，可能导致翘边或脱落",
        "首层粘附更牢固，降低打印失败率",
    ),
    "bridge_speed": (
        "桥接更快，但悬垂部分易下垂变形",
        "桥接效果更好，减少悬垂部分塌陷风险",
    ),
    "default_acceleration": (
        "打印头加减速更快，时间减少，但可能增加震动和拉丝",
        "打印更平稳、质量更高，但时间显著增加",
    ),
    "nozzle_temperature": (
        "流动性更好、层间粘合更强，但可能产生拉丝和溢出",
        "减少拉丝和溢出，细节更好，但层间粘合减弱、可能堵头",
    ),
    "bed_temperature": (
        "首层附着更强，降低翘边风险，但可能造成底面过度熔化",
        "底面更平整，但附着减弱、增加翘边和脱落风险",
    ),
}


# 全局参数名→中文标签映射
_PARAM_LABELS: dict[str, str] = {
    "layer_height": "层高",
    "line_width": "线宽",
    "wall_loops": "墙体层数",
    "sparse_infill_density": "稀疏填充密度",
    "top_shell_layers": "顶层壳层数",
    "bottom_shell_layers": "底层壳层数",
    "sparse_infill_pattern": "填充图案",
    "outer_wall_speed": "外壁速度",
    "inner_wall_speed": "内壁速度",
    "sparse_infill_speed": "填充速度",
    "top_surface_speed": "顶面速度",
    "travel_speed": "空移速度",
    "initial_layer_speed": "首层速度",
    "bridge_speed": "桥接速度",
    "default_acceleration": "默认加速度",
    "nozzle_temperature": "喷嘴温度",
    "bed_temperature": "热床温度",
}


_LOADED_RULES: dict[str, Any] | None = None


def _load_rules() -> dict[str, Any]:
    """加载并缓存 YAML 规则配置文件。"""
    global _LOADED_RULES
    if _LOADED_RULES is not None:
        return _LOADED_RULES
    path = os.path.abspath(_CONFIG_PATH)
    if not os.path.exists(path):
        raise FileNotFoundError(f"规则配置文件不存在: {path}")
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    _LOADED_RULES = data.get("plastics", {})
    return _LOADED_RULES


def _adjust_by_complexity(base_val: float, complexity: float, target: OptimizationTarget) -> float:
    """根据模型复杂度微调参数值。

    复杂模型适当放宽参数，简单模型可以更激进。
    调整幅度不超过基础值的 ±20%。
    """
    if target == OptimizationTarget.QUALITY:
        factor = 1.0 + (complexity - 0.5) * 0.15
    elif target == OptimizationTarget.SPEED:
        factor = 1.0 - (complexity - 0.5) * 0.2
    elif target == OptimizationTarget.STRENGTH:
        factor = 1.0 + (complexity - 0.5) * 0.1
    elif target == OptimizationTarget.MATERIAL:
        factor = 1.0 - (complexity - 0.5) * 0.1
    else:  # BEGINNER
        factor = 1.0 + (complexity - 0.5) * 0.2

    return round(base_val * max(0.8, min(1.2, factor)), 2)


def _build_explanations(
    params_data: dict[str, Any], target: OptimizationTarget
) -> dict[str, ParamDetail]:
    """构建每条参数的推荐理由 + 调大/调小效果。

    Args:
        params_data: YAML 中的 params 段
        target: 优化目标

    Returns:
        参数名 → ParamDetail 的映射
    """
    target_label = target.value
    explanations: dict[str, ParamDetail] = {}

    for param_key in params_data:
        label = _PARAM_LABELS.get(param_key, param_key)
        note = params_data[param_key].get("note", "")
        effects = _PARAM_EFFECTS.get(param_key, ("", ""))

        explanations[param_key] = ParamDetail(
            reason=note,
            increase_effect=effects[0],
            decrease_effect=effects[1],
        )

    return explanations


def recommend(
    material: str,
    model: ModelFeatures,
    target: OptimizationTarget,
) -> TargetParams:
    """根据材料、模型特征和优化目标，推荐切片参数。

    Args:
        material: 材料名称 (如 "PLA", "PETG", "ABS")
        model: 模型特征数据
        target: 优化目标

    Returns:
        TargetParams: 推荐参数（含 explanations）
    """
    rules = _load_rules()

    material = material.upper()
    if material not in rules:
        raise ValueError(f"不支持的材料: {material}，可选: {list(rules.keys())}")

    target_key = target.value
    if target_key not in rules[material]:
        raise ValueError(f"材料 {material} 不支持优化目标: {target_key}")

    params_data = rules[material][target_key]["params"]

    # 基础值
    layer_height = params_data["layer_height"]["base"]
    line_width = params_data["line_width"]["base"]
    wall_loops = params_data["wall_loops"]["base"]
    infill_density = params_data["sparse_infill_density"]["base"]
    support_enabled = params_data["support"]["enabled"]
    support_angle = params_data["support"]["threshold_angle"]

    top_shell_layers = params_data.get("top_shell_layers", {}).get("base", 3)
    bottom_shell_layers = params_data.get("bottom_shell_layers", {}).get("base", 3)
    sparse_infill_pattern = params_data.get("sparse_infill_pattern", {}).get("base", "grid")
    outer_wall_speed = params_data.get("outer_wall_speed", {}).get("base", 200)
    inner_wall_speed = params_data.get("inner_wall_speed", {}).get("base", 300)
    sparse_infill_speed = params_data.get("sparse_infill_speed", {}).get("base", 250)
    top_surface_speed = params_data.get("top_surface_speed", {}).get("base", 200)
    travel_speed = params_data.get("travel_speed", {}).get("base", 500)
    initial_layer_speed = params_data.get("initial_layer_speed", {}).get("base", 50)
    bridge_speed = params_data.get("bridge_speed", {}).get("base", 50)
    default_acceleration = params_data.get("default_acceleration", {}).get("base", 10000)
    support_type = params_data.get("support_type", {}).get("base", "normal")
    nozzle_temperature = params_data.get("nozzle_temperature", {}).get("base", 220)
    bed_temperature = params_data.get("bed_temperature", {}).get("base", 55)

    layer_height = _adjust_by_complexity(layer_height, model.complexity_score, target)

    params = TargetParams(
        layer_height=layer_height,
        line_width=line_width,
        wall_loops=wall_loops,
        sparse_infill_density=infill_density,
        support_enabled=support_enabled == "auto",
        support_threshold_angle=support_angle,
        top_shell_layers=top_shell_layers,
        bottom_shell_layers=bottom_shell_layers,
        sparse_infill_pattern=sparse_infill_pattern,
        outer_wall_speed=outer_wall_speed,
        inner_wall_speed=inner_wall_speed,
        sparse_infill_speed=sparse_infill_speed,
        top_surface_speed=top_surface_speed,
        travel_speed=travel_speed,
        initial_layer_speed=initial_layer_speed,
        bridge_speed=bridge_speed,
        default_acceleration=default_acceleration,
        support_type=support_type,
        nozzle_temperature=nozzle_temperature,
        bed_temperature=bed_temperature,
        # 理由（旧字段兼容）
        layer_height_reason=params_data["layer_height"]["note"],
        line_width_reason=params_data["line_width"]["note"],
        wall_loops_reason=params_data["wall_loops"]["note"],
        infill_density_reason=params_data["sparse_infill_density"]["note"],
        support_reason=params_data["support"]["note"],
        # 新版：每条参数的理由 + 调大/调小效果
        explanations=_build_explanations(params_data, target),
    )
    return params


def clear_cache():
    """清除规则缓存（仅用于测试）。"""
    global _LOADED_RULES
    _LOADED_RULES = None