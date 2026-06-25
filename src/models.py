"""数据模型定义。

ModelFeatures: STL 分析结果
TargetParams: 推荐参数集合
ParamDetail: 单条参数的理由和调节说明
Recommendation: 完整推荐结果
OptimizationTarget: 优化目标枚举
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class OptimizationTarget(Enum):
    """优化目标"""
    QUALITY = "quality"
    SPEED = "speed"
    STRENGTH = "strength"
    MATERIAL = "material"
    BEGINNER = "beginner"


@dataclass
class ModelFeatures:
    """从 STL 分析提取的模型特征"""
    bounding_box: tuple[float, float, float]
    volume: float
    surface_area: float
    max_overhang_angle: float
    has_overhang: bool
    complexity_score: float


@dataclass
class ParamDetail:
    """单条参数的推荐理由和调节效果说明。

    reason:         为什么推荐这个值
    increase_effect: 调大该参数会产生什么影响
    decrease_effect: 调小该参数会产生什么影响
    """
    reason: str = ""
    increase_effect: str = ""
    decrease_effect: str = ""


@dataclass
class TargetParams:
    """一组推荐切片参数 — 与 Bambu Studio 完全对齐"""
    # 必需字段（无默认值）
    layer_height: float                    # 层高 (mm)
    line_width: float                      # 线宽 (mm)
    wall_loops: int                        # 墙体层数
    sparse_infill_density: int             # 稀疏填充密度 (%)
    support_enabled: bool                  # 是否开启支撑

    # ── 质量 (Quality) 可选 ──
    top_shell_layers: int = 3              # 顶层壳层数
    bottom_shell_layers: int = 3           # 底层壳层数
    sparse_infill_pattern: str = "grid"    # 稀疏填充图案
    initial_layer_line_width: float = 100  # 首层线宽 (%)

    # ── 速度 (Speed) ──
    outer_wall_speed: int = 200            # 外壁速度 (mm/s)
    inner_wall_speed: int = 300            # 内壁速度 (mm/s)
    sparse_infill_speed: int = 250         # 填充速度 (mm/s)
    top_surface_speed: int = 200           # 顶面速度 (mm/s)
    travel_speed: int = 500                # 空移速度 (mm/s)
    initial_layer_speed: int = 50          # 首层速度 (mm/s)
    bridge_speed: int = 50                 # 桥接速度 (mm/s)
    default_acceleration: int = 10000      # 默认加速度 (mm/s²)

    # ── 支撑 (Support) ──
    support_threshold_angle: Optional[float] = None  # 支撑角度阈值 (度)
    support_type: str = "normal"           # 支撑类型 (normal/tree)

    # ── 耗材 (Filament) ──
    nozzle_temperature: int = 220          # 喷嘴温度 (°C)
    bed_temperature: int = 55              # 热床温度 (°C)

    # ── 推荐理由（旧字段，保留兼容） ──
    layer_height_reason: str = ""
    line_width_reason: str = ""
    wall_loops_reason: str = ""
    infill_density_reason: str = ""
    support_reason: str = ""

    # ── 新版：每条参数的理由 + 调大/调小效果 ──
    explanations: dict[str, ParamDetail] = field(default_factory=dict)
    raw_settings: dict = field(default_factory=dict)


@dataclass
class Recommendation:
    """完整推荐结果"""
    material: str
    target: OptimizationTarget
    model: ModelFeatures
    params: TargetParams