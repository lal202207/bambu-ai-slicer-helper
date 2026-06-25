"""Bambu Studio JSON 配置文件导出器。

将 Recommendation 转换为 Bambu Studio 兼容的 process JSON，
导出全部参数（与 Bambu Studio 完全对齐）。
"""

import json

from src.models import Recommendation
from src.presets import load_defaults


def _format_array(val) -> list:
    """格式化为双喷嘴数组。"""
    s = str(val)
    return [s, s]


def export_to_json(rec: Recommendation, filepath: str) -> str:
    """导出推荐结果为 Bambu Studio process JSON 文件。"""
    p = rec.params

    # 以 P2S 完整预设为基础
    defaults = load_defaults()

    data = {
        "type": "process",
        "name": f"AI Recommended @{rec.material}",
        "inherits": "fdm_process_single_0.20",
        "from": "user",
        "setting_id": f"AI_{rec.material}_{rec.target.value}",
        "instantiation": "true",
        "compatible_printers": [f"Bambu Lab P2S 0.4 nozzle"],
    }

    # 导入全部预设参数
    for k, v in defaults.items():
        if isinstance(v, list) and len(v) == 2:
            data[k] = v
        else:
            data[k] = _format_array(v)

    # 覆盖推荐的核心参数
    # 质量
    data["layer_height"] = _format_array(p.layer_height)
    data["line_width"] = _format_array(p.line_width)
    data["wall_loops"] = _format_array(p.wall_loops)
    data["top_shell_layers"] = _format_array(p.top_shell_layers)
    data["bottom_shell_layers"] = _format_array(p.bottom_shell_layers)
    data["sparse_infill_density"] = _format_array(f"{p.sparse_infill_density}%")
    data["sparse_infill_pattern"] = _format_array(p.sparse_infill_pattern)

    # 速度
    data["outer_wall_speed"] = _format_array(p.outer_wall_speed)
    data["inner_wall_speed"] = _format_array(p.inner_wall_speed)
    data["sparse_infill_speed"] = _format_array(p.sparse_infill_speed)
    data["top_surface_speed"] = _format_array(p.top_surface_speed)
    data["travel_speed"] = _format_array(p.travel_speed)
    data["initial_layer_speed"] = _format_array(p.initial_layer_speed)
    data["bridge_speed"] = _format_array(p.bridge_speed)
    data["default_acceleration"] = _format_array(p.default_acceleration)

    # 支撑
    data["enable_support"] = _format_array("true" if p.support_enabled else "false")
    if p.support_threshold_angle is not None:
        data["support_threshold_angle"] = _format_array(p.support_threshold_angle)
    data["support_type"] = _format_array(p.support_type)

    # 温度
    data["nozzle_temperature"] = _format_array(p.nozzle_temperature)
    data["bed_temperature"] = _format_array(p.bed_temperature)

    # 如果 .3mf 有 raw_settings，优先保留非覆盖参数
    if p.raw_settings:
        for k, v in p.raw_settings.items():
            if k not in data:
                if isinstance(v, list):
                    data[k] = v
                else:
                    data[k] = _format_array(v)

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    return filepath