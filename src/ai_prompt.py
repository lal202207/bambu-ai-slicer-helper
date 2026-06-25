"""AI Prompt 模板定义。

每个优化目标对应不同的系统提示词，让 AI 更精准地推荐参数。
"""

from src.models import ModelFeatures, OptimizationTarget

# 优化目标中文标签
_TARGET_LABELS = {
    OptimizationTarget.QUALITY: "打印质量优先（表面光滑、细节清晰）",
    OptimizationTarget.SPEED: "打印速度优先（最快出件）",
    OptimizationTarget.STRENGTH: "强度优先（承重/结构件）",
    OptimizationTarget.MATERIAL: "省料优先（最低耗材）",
    OptimizationTarget.BEGINNER: "新手友好（不容易失败）",
}

# 公共输出格式要求（所有目标共用）
_OUTPUT_FORMAT = """
JSON 格式（严格遵循，不要多余文字）：
{
  "layer_height": 0.20,
  "line_width": 0.42,
  "wall_loops": 3,
  "top_shell_layers": 3,
  "bottom_shell_layers": 3,
  "sparse_infill_density": 15,
  "sparse_infill_pattern": "grid",
  "outer_wall_speed": 200,
  "inner_wall_speed": 300,
  "sparse_infill_speed": 250,
  "top_surface_speed": 200,
  "travel_speed": 500,
  "initial_layer_speed": 50,
  "bridge_speed": 50,
  "default_acceleration": 10000,
  "support_enabled": true,
  "support_threshold_angle": 50,
  "support_type": "normal",
  "nozzle_temperature": 220,
  "bed_temperature": 55,
  "reasons": {
    "layer_height": "简短理由",
    "line_width": "简短理由",
    "wall_loops": "简短理由",
    "sparse_infill_density": "简短理由",
    "support": "简短理由",
    "top_shell_layers": "简短理由",
    "bottom_shell_layers": "简短理由",
    "outer_wall_speed": "简短理由",
    "inner_wall_speed": "简短理由",
    "sparse_infill_speed": "简短理由",
    "top_surface_speed": "简短理由",
    "travel_speed": "简短理由",
    "initial_layer_speed": "简短理由",
    "bridge_speed": "简短理由",
    "default_acceleration": "简短理由",
    "nozzle_temperature": "简短理由",
    "bed_temperature": "简短理由"
  },
  "increase_decrease": {
    "layer_height": {"increase": "..., decrease": "..."},
    "line_width": {"increase": "..., decrease": "..."},
    "wall_loops": {"increase": "..., decrease": "..."},
    "sparse_infill_density": {"increase": "..., decrease": "..."},
    "support": {"increase": "..., decrease": "..."},
    "top_shell_layers": {"increase": "..., decrease": "..."},
    "bottom_shell_layers": {"increase": "..., decrease": "..."},
    "outer_wall_speed": {"increase": "..., decrease": "..."},
    "inner_wall_speed": {"increase": "..., decrease": "..."},
    "sparse_infill_speed": {"increase": "..., decrease": "..."},
    "top_surface_speed": {"increase": "..., decrease": "..."},
    "travel_speed": {"increase": "..., decrease": "..."},
    "initial_layer_speed": {"increase": "..., decrease": "..."},
    "bridge_speed": {"increase": "..., decrease": "..."},
    "default_acceleration": {"increase": "..., decrease": "..."},
    "nozzle_temperature": {"increase": "..., decrease": "..."},
    "bed_temperature": {"increase": "..., decrease": "..."}
  }
}

参数合理范围：
- layer_height: 0.08 ~ 0.32 mm
- line_width: 0.36 ~ 0.56 mm
- wall_loops: 2 ~ 6 层
- top_shell_layers: 2 ~ 6 层
- bottom_shell_layers: 2 ~ 6 层
- sparse_infill_density: 5 ~ 40 %
- sparse_infill_pattern: "grid" / "gyroid" / "honeycomb"
- outer_wall_speed: 50 ~ 350 mm/s
- inner_wall_speed: 100 ~ 500 mm/s
- sparse_infill_speed: 100 ~ 450 mm/s
- top_surface_speed: 50 ~ 300 mm/s
- travel_speed: 200 ~ 700 mm/s
- initial_layer_speed: 20 ~ 60 mm/s
- bridge_speed: 20 ~ 80 mm/s
- default_acceleration: 3000 ~ 30000 mm/s²
- support_enabled: true / false
- support_threshold_angle: 30 ~ 70 度
- support_type: "normal" / "tree"
- nozzle_temperature: 190 ~ 270 °C
- bed_temperature: 45 ~ 110 °C
"""

# 按优化目标定制的系统提示词
_TARGET_PROMPTS = {
    OptimizationTarget.QUALITY: (
        "你是一个 3D 打印切片参数专家。\n"
        "打印机: Bambu Lab P2S, 喷嘴 0.4mm\n"
        "目标：打印质量优先\n"
        "策略：优先保证表面光滑和细节清晰。\n"
        "  - 层高偏低（接近 0.08~0.16mm）\n"
        "  - 线宽适中（0.40~0.44mm）\n"
        "  - 墙层数 3~4 层保证外壳质量\n"
        "  - 填充密度适中（15~25%）\n"
        "  - 悬垂超过 45° 开启支撑\n"
        "  - 可以接受打印时间更长\n"
        + _OUTPUT_FORMAT
    ),
    OptimizationTarget.SPEED: (
        "你是一个 3D 打印切片参数专家。\n"
        "打印机: Bambu Lab P2S, 喷嘴 0.4mm\n"
        "目标：打印速度优先\n"
        "策略：最快出件，牺牲一定表面质量。\n"
        "  - 层高偏高（0.24~0.32mm）\n"
        "  - 线宽偏宽（0.46~0.52mm）\n"
        "  - 墙层数最少（2 层）\n"
        "  - 填充密度最低（5~10%）\n"
        "  - 悬垂支撑阈值放宽（>60° 才加支撑）\n"
        + _OUTPUT_FORMAT
    ),
    OptimizationTarget.STRENGTH: (
        "你是一个 3D 打印切片参数专家。\n"
        "打印机: Bambu Lab P2S, 喷嘴 0.4mm\n"
        "目标：强度优先（承重/结构件）\n"
        "策略：结构强度是最高优先级。\n"
        "  - 层高适中（0.12~0.20mm）\n"
        "  - 线宽偏宽（0.44~0.50mm）增强层间结合\n"
        "  - 墙层数多（4~6 层）\n"
        "  - 填充密度高（25~40%）\n"
        "  - 悬垂支撑阈值保守（>40° 加支撑）\n"
        + _OUTPUT_FORMAT
    ),
    OptimizationTarget.MATERIAL: (
        "你是一个 3D 打印切片参数专家。\n"
        "打印机: Bambu Lab P2S, 喷嘴 0.4mm\n"
        "目标：省料优先\n"
        "策略：最低耗材，仅保证结构不塌。\n"
        "  - 层高偏高（0.24~0.28mm）\n"
        "  - 线宽偏宽（0.46~0.52mm）\n"
        "  - 墙层数最少（2 层）\n"
        "  - 填充密度极低（5~10%）\n"
        "  - 悬垂支撑阈值严格（>65° 才加支撑）\n"
        + _OUTPUT_FORMAT
    ),
    OptimizationTarget.BEGINNER: (
        "你是一个 3D 打印切片参数专家。\n"
        "打印机: Bambu Lab P2S, 喷嘴 0.4mm\n"
        "目标：新手友好（不容易失败）\n"
        "策略：容错率高，打印成功第一。\n"
        "  - 层高适中（0.18~0.24mm）\n"
        "  - 线宽适中（0.40~0.46mm）减少堵头\n"
        "  - 墙层数 3 层，容错好\n"
        "  - 填充密度适中（12~20%）\n"
        "  - 悬垂支撑中性（>50° 加支撑）\n"
        "  - 所有参数偏向保守，降低失败概率\n"
        + _OUTPUT_FORMAT
    ),
}


def get_system_prompt(target: OptimizationTarget) -> str:
    """根据优化目标返回对应的系统提示词。"""
    return _TARGET_PROMPTS.get(target, _TARGET_PROMPTS[OptimizationTarget.BEGINNER])


def build_user_prompt(
    model: ModelFeatures,
    material: str,
    target: OptimizationTarget,
) -> str:
    """根据模型特征、材料和目标，构建用户消息。"""
    bbox = model.bounding_box
    target_label = _TARGET_LABELS.get(target, target.value)

    lines = [
        "请根据以下模型特征和打印需求，推荐 Bambu Studio 切片参数。",
        "",
        f"材料: {material}",
        f"优化目标: {target_label}",
        "",
        "模型特征:",
        f"- 尺寸: {bbox[0]:.0f} × {bbox[1]:.0f} × {bbox[2]:.0f} mm",
        f"- 体积: {model.volume:.0f} mm³",
        f"- 表面积: {model.surface_area:.0f} mm²",
    ]

    if model.has_overhang:
        lines.append(f"- 最大悬垂角度: {model.max_overhang_angle:.0f}°（需支撑）")
    else:
        lines.append("- 无悬垂结构")

    lines.append(f"- 复杂度评分: {model.complexity_score:.2f}")
    lines.append("")
    lines.append("请推荐参数：层高、线宽、墙层数、稀疏填充密度、支撑设置。")

    return "\n".join(lines)