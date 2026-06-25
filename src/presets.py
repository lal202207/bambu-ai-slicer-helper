"""Bambu Studio 系统预设加载。

读取 P2S 打印机系统预设的全部默认参数，
确保输出与 Bambu Studio 完全对齐。
"""

import json
import os

_P2S_PRESET_PATH = os.path.join(
    os.environ.get("APPDATA", ""),
    "BambuStudio", "system", "BBL", "process",
    "0.20mm Standard @BBL P2S.json",
)


# 内置兜底默认值（Bambu Studio 不在时使用）
_FALLBACK_DEFAULTS: dict = {
    "bridge_speed": ["50", "50"],
    "default_acceleration": ["10000", "10000"],
    "enable_height_slowdown": ["0", "0"],
    "enable_overhang_speed": ["1", "1"],
    "gap_infill_speed": ["250", "250"],
    "initial_layer_acceleration": ["500", "500"],
    "initial_layer_infill_speed": ["105", "105"],
    "initial_layer_speed": ["50", "50"],
    "initial_layer_travel_acceleration": ["6000", "6000"],
    "inner_wall_acceleration": ["0", "0"],
    "inner_wall_speed": ["300", "600"],
    "internal_solid_infill_speed": ["250", "600"],
    "monotonic_travel_into_wall": 45.0,
    "outer_wall_acceleration": ["6000", "6000"],
    "outer_wall_speed": ["200", "500"],
    "overhang_1_4_speed": ["0", "0"],
    "overhang_2_4_speed": ["50", "50"],
    "overhang_3_4_speed": ["30", "30"],
    "overhang_4_4_speed": ["10", "10"],
    "overhang_totally_speed": ["10", "10"],
    "prime_tower_flat_ironing": 1,
    "slowdown_end_acc": ["100000", "100000"],
    "slowdown_end_height": ["400", "400"],
    "slowdown_end_speed": ["1000", "1000"],
    "slowdown_start_acc": ["100000", "100000"],
    "slowdown_start_height": ["0", "0"],
    "slowdown_start_speed": ["1000", "1000"],
    "small_perimeter_speed": ["50%", "50%"],
    "small_perimeter_threshold": ["0", "0"],
    "smooth_coefficient": 4,
    "sparse_infill_acceleration": ["100%", "100%"],
    "sparse_infill_speed": ["270", "600"],
    "support_interface_speed": ["80", "80"],
    "support_speed": ["150", "150"],
    "top_solid_infill_flow_ratio": ["1", "1"],
    "top_surface_acceleration": ["2000", "2000"],
    "top_surface_speed": ["200", "200"],
    "travel_acceleration": ["10000", "10000"],
    "travel_short_distance_acceleration": ["250", "250"],
    "travel_speed": ["600", "600"],
    "travel_speed_z": ["0", "0"],
    "vertical_shell_speed": ["80%", "80%"],
}

# 质量参数（不在 P2S process 预设中，来自 .3mf 或用户配置）
_QUALITY_DEFAULTS: dict = {
    "layer_height": "0.20",
    "initial_layer_height": "0.20",
    "line_width": "0.42",
    "initial_layer_line_width": "0.42",
    "outer_wall_line_width": "0.42",
    "inner_wall_line_width": "0.42",
    "top_surface_line_width": "0.42",
    "sparse_infill_line_width": "0.42",
    "internal_solid_infill_line_width": "0.42",
    "support_line_width": "0.36",
    "wall_loops": "3",
    "top_shell_layers": "3",
    "bottom_shell_layers": "3",
    "sparse_infill_density": "15%",
    "sparse_infill_pattern": "grid",
    "seam_position": "aligned",
    "enable_support": "0",
    "support_type": "normal",
    "support_threshold_angle": "30",
    "nozzle_temperature": "220",
    "bed_temperature": "55",
}


def load_defaults() -> dict:
    """加载 Bambu Studio P2S 系统预设，失败时用内置兜底。"""
    result = dict(_FALLBACK_DEFAULTS)
    result.update(_QUALITY_DEFAULTS)
    try:
        if os.path.exists(_P2S_PRESET_PATH):
            with open(_P2S_PRESET_PATH, encoding="utf-8") as f:
                data = json.load(f)
            for k, v in data.items():
                if k not in ("name", "from", "setting_id", "inherits",
                             "instantiation", "type", "description",
                             "compatible_printers", "print_extruder_id",
                             "print_extruder_variant", "version"):
                    result[k] = v
    except Exception:
        pass  # 使用内置兜底
    return result