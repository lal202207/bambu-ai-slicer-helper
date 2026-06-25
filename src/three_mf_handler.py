"""3MF 文件处理模块。

解析 Bambu Studio 导出的 .3mf 文件，提取模型几何和切片参数，
并支持注入 AI 推荐的参数后写回。
"""

import json
import os
import shutil
import tempfile
import zipfile

import trimesh

from src.presets import load_defaults


def extract_mesh(path: str) -> trimesh.Trimesh:
    """从 .3mf 文件中提取所有模型的合并网格。"""
    scene = trimesh.load(path)
    if isinstance(scene, trimesh.Trimesh):
        return scene
    if hasattr(scene, "geometry"):
        meshes = [g for g in scene.geometry.values() if isinstance(g, trimesh.Trimesh)]
        if not meshes:
            raise ValueError(".3mf 文件中未找到有效网格")
        if len(meshes) == 1:
            return meshes[0]
        return trimesh.util.concatenate(meshes)
    raise ValueError(f"无法从 .3mf 加载模型: {type(scene)}")


def extract_settings(path: str) -> dict:
    """从 .3mf 文件中提取当前切片参数。"""
    with zipfile.ZipFile(path, "r") as z:
        cfg_path = "Metadata/project_settings.config"
        if cfg_path not in z.namelist():
            return {}
        raw = z.read(cfg_path).decode("utf-8")
        return json.loads(raw)


def params_to_3mf_settings(params) -> dict:
    """将 TargetParams 转换为 .3mf project_settings.config 格式。

    以 raw_settings（用户原来的完整参数）为基础，
    覆盖推荐的核心参数。
    """
    # 以原始设置为基础
    settings = dict(params.raw_settings) if params.raw_settings else dict(load_defaults())
    field_map = {
        "layer_height": "layer_height",
        "initial_layer_height": "initial_layer_height",
        "line_width": "line_width",
        "initial_layer_line_width": "initial_layer_line_width",
        "outer_wall_line_width": "outer_wall_line_width",
        "inner_wall_line_width": "inner_wall_line_width",
        "top_surface_line_width": "top_surface_line_width",
        "sparse_infill_line_width": "sparse_infill_line_width",
        "internal_solid_infill_line_width": "internal_solid_infill_line_width",
        "support_line_width": "support_line_width",
        "wall_loops": "wall_loops",
        "top_shell_layers": "top_shell_layers",
        "bottom_shell_layers": "bottom_shell_layers",
        "sparse_infill_density": "sparse_infill_density",
        "sparse_infill_pattern": "sparse_infill_pattern",
        "seam_position": "seam_position",
        "outer_wall_speed": "outer_wall_speed",
        "inner_wall_speed": "inner_wall_speed",
        "sparse_infill_speed": "sparse_infill_speed",
        "top_surface_speed": "top_surface_speed",
        "travel_speed": "travel_speed",
        "initial_layer_speed": "initial_layer_speed",
        "bridge_speed": "bridge_speed",
        "default_acceleration": "default_acceleration",
        "nozzle_temperature": "nozzle_temperature",
        "bed_temperature": "bed_temperature",
        "support_enabled": "enable_support",
        "support_threshold_angle": "support_threshold_angle",
        "support_type": "support_type",
    }
    for py_key, cfg_key in field_map.items():
        val = getattr(params, py_key, None)
        if val is None:
            continue
        # 数组参数使用双喷嘴格式
        if cfg_key in ("bridge_speed", "nozzle_temperature", "bed_temperature"):
            settings[cfg_key] = [str(val), str(val)]
        else:
            settings[cfg_key] = str(val)

    # 支撑参数
    settings["enable_support"] = "1" if params.support_enabled else "0"
    if params.support_threshold_angle is not None:
        settings["support_threshold_angle"] = str(params.support_threshold_angle)
    settings["support_type"] = params.support_type

    # 填充密度带 %
    settings["sparse_infill_density"] = f"{params.sparse_infill_density}%"

    return settings


def inject_settings(
    path: str,
    settings: dict,
    output_path: str,
) -> str:
    """将推荐的切片参数注入 .3mf 文件并保存。

    Args:
        path: 原始 .3mf 文件路径
        settings: 要写入的参数字典
        output_path: 输出文件路径

    Returns:
        写入的文件路径
    """
    with zipfile.ZipFile(path, "r") as zin:
        with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zout:
            has_config = False
            for item in zin.infolist():
                raw = zin.read(item.filename)
                if item.filename == "Metadata/project_settings.config":
                    has_config = True
                    existing = json.loads(raw.decode("utf-8"))
                    existing.update(settings)
                    raw = json.dumps(existing, indent=2, ensure_ascii=False).encode("utf-8")
                    item.compress_type = zipfile.ZIP_DEFLATED
                zout.writestr(item, raw)
            if not has_config:
                zout.writestr(
                    "Metadata/project_settings.config",
                    json.dumps(settings, indent=2, ensure_ascii=False),
                )

    return output_path


def get_model_name(path: str) -> str:
    """从 .3mf 文件中获取原始模型文件名。"""
    try:
        with zipfile.ZipFile(path, "r") as z:
            ms_path = "Metadata/model_settings.config"
            if ms_path in z.namelist():
                raw = z.read(ms_path).decode("utf-8")
                import xml.etree.ElementTree as ET
                root = ET.fromstring(raw)
                for obj in root.findall("object"):
                    for meta in obj.findall("metadata"):
                        if meta.get("key") == "name" and meta.get("value"):
                            return meta.get("value", "").removesuffix(".STL").removesuffix(".stl")
    except Exception:
        pass
    return "model"