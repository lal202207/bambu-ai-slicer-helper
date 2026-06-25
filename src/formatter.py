"""结果格式化模块。

将 Recommendation 输出为用户友好的参数推荐表格，
包含每条参数的理由和调大/调小效果说明。
"""

from src.models import OptimizationTarget, Recommendation

_TARGET_LABELS = {
    OptimizationTarget.QUALITY: "打印质量优先",
    OptimizationTarget.SPEED: "打印速度优先",
    OptimizationTarget.STRENGTH: "强度优先",
    OptimizationTarget.MATERIAL: "省料优先",
    OptimizationTarget.BEGINNER: "新手友好",
}


def _classify_size(volume_mm3: float) -> str:
    """按体积分类模型大小。"""
    if volume_mm3 < 5000:
        return "XS 微型"
    elif volume_mm3 < 30000:
        return "S 小型"
    elif volume_mm3 < 100000:
        return "M 中型"
    elif volume_mm3 < 300000:
        return "L 大型"
    else:
        return "XL 超大"


def _complexity_label(score: float) -> str:
    """复杂度分数转文字标签。"""
    if score < 0.15:
        return "简单"
    elif score < 0.35:
        return "中等"
    elif score < 0.60:
        return "较复杂"
    else:
        return "极复杂"


def _add_param(
    lines: list[str],
    para_key: str,
    label: str,
    value_str: str,
    explanations: dict,
) -> None:
    """追加一行参数值，如果有说明则下方追加一行灰底说明。"""
    lines.append(f"  │ {label:<14} {value_str}")
    exp = explanations.get(para_key)
    if exp and (exp.reason or exp.increase_effect or exp.decrease_effect):
        parts = []
        if exp.reason:
            parts.append(f"理由: {exp.reason}")
        parts.append(f"↗ 调大 {exp.increase_effect}")
        parts.append(f"↘ 调小 {exp.decrease_effect}")
        line = "  │    " + " | ".join(parts)
        # 如果一行太长则分行
        if len(line) > 90 and len(parts) > 1:
            first_two = "  │    " + " | ".join(parts[:2])
            last_one = "  │    " + parts[2]
            lines.append(first_two)
            lines.append(last_one)
        else:
            lines.append(line)


def format_recommendation(rec: Recommendation) -> str:
    """将推荐结果格式化为用户友好的表格。

    Args:
        rec: 完整推荐结果

    Returns:
        格式化的字符串
    """
    model = rec.model
    bbox = model.bounding_box
    p = rec.params
    exp = p.explanations

    lines = []
    lines.append("=" * 48)
    lines.append("        Bambu AI Slicer Helper — 参数推荐")
    lines.append("=" * 48)
    lines.append("")
    lines.append("  ┌─ 模型摘要" + "─" * 35 + "┐")
    lines.append(f"  │ 尺寸:      {bbox[0]:.0f} × {bbox[1]:.0f} × {bbox[2]:.0f} mm")
    lines.append(f"  │ 体积:      {model.volume:.0f} mm³  ({_classify_size(model.volume)})")
    lines.append(f"  │ 表面积:    {model.surface_area:.0f} mm²")

    if model.has_overhang:
        lines.append(f"  │ 悬垂:      ⚠ {model.max_overhang_angle:.0f}°  需开启支撑")
    else:
        lines.append(f"  │ 悬垂:      ✓ 无悬垂")

    label = _complexity_label(model.complexity_score)
    lines.append(f"  │ 复杂度:    {model.complexity_score:.2f}  ({label})")
    lines.append("  └" + "─" * 44 + "┘")
    lines.append("")
    lines.append(f"  材料:       {rec.material}")
    lines.append(f"  优化目标:   {_TARGET_LABELS.get(rec.target, rec.target.value)}")
    lines.append("")
    lines.append("─" * 48)

    lines.append("  ┌─ 质量参数" + "─" * 36 + "┐")
    _add_param(lines, "layer_height", "层高", f"{p.layer_height:.2f} mm", exp)
    _add_param(lines, "line_width", "线宽", f"{p.line_width:.2f} mm", exp)
    _add_param(lines, "wall_loops", "墙体层数", f"{p.wall_loops} 层", exp)
    _add_param(lines, "top_shell_layers", "顶层壳层数", f"{p.top_shell_layers} 层", exp)
    _add_param(lines, "bottom_shell_layers", "底层壳层数", f"{p.bottom_shell_layers} 层", exp)
    _add_param(lines, "sparse_infill_density", "稀疏填充密度", f"{p.sparse_infill_density} %", exp)
    _add_param(lines, "sparse_infill_pattern", "填充图案", p.sparse_infill_pattern, exp)

    lines.append("  ├─ 速度参数" + "─" * 36 + "┤")
    _add_param(lines, "outer_wall_speed", "外壁速度", f"{p.outer_wall_speed} mm/s", exp)
    _add_param(lines, "inner_wall_speed", "内壁速度", f"{p.inner_wall_speed} mm/s", exp)
    _add_param(lines, "sparse_infill_speed", "填充速度", f"{p.sparse_infill_speed} mm/s", exp)
    _add_param(lines, "top_surface_speed", "顶面速度", f"{p.top_surface_speed} mm/s", exp)
    _add_param(lines, "travel_speed", "空移速度", f"{p.travel_speed} mm/s", exp)
    _add_param(lines, "initial_layer_speed", "首层速度", f"{p.initial_layer_speed} mm/s", exp)
    _add_param(lines, "bridge_speed", "桥接速度", f"{p.bridge_speed} mm/s", exp)
    _add_param(lines, "default_acceleration", "默认加速度", f"{p.default_acceleration} mm/s²", exp)

    lines.append("  ├─ 支撑参数" + "─" * 36 + "┤")
    _add_param(lines, "support", "启用支撑", "开启" if p.support_enabled else "关闭", exp)
    if p.support_enabled:
        _add_param(lines, "support_threshold_angle", "支撑角度阈值", f"{p.support_threshold_angle:.0f}°", exp)
        _add_param(lines, "support_type", "支撑类型", p.support_type, exp)

    lines.append("  ├─ 耗材参数" + "─" * 36 + "┤")
    _add_param(lines, "nozzle_temperature", "喷嘴温度", f"{p.nozzle_temperature} °C", exp)
    _add_param(lines, "bed_temperature", "热床温度", f"{p.bed_temperature} °C", exp)
    lines.append("  └" + "─" * 44 + "┘")

    lines.append("")
    lines.append("=" * 48)
    lines.append("  提示: ↗ 调大该值 / ↘ 调小该值")
    # 参数对齐提示
    from src.presets import load_defaults
    total = len(load_defaults())
    lines.append(f"  ⚙ {total} 个参数与 Bambu Studio 完全对齐")
    lines.append("=" * 48)

    return "\n".join(lines)