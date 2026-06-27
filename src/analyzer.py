"""STL 模型分析模块。

使用 trimesh 加载 STL 文件，提取模型特征用于参数推荐，
支持自动摆正朝向。
"""

import numpy as np
import trimesh

from src.models import ModelFeatures


def _compute_complexity(mesh: trimesh.Trimesh) -> float:
    """计算模型复杂度评分 (0~1)。"""
    num_faces = len(mesh.faces)
    if num_faces < 10:
        return 0.0
    radius = ((3 * mesh.volume) / (4 * np.pi)) ** (1 / 3) if mesh.volume > 0 else 0.1
    sphere_area = 4 * np.pi * radius ** 2
    face_area_avg = mesh.area / num_faces if num_faces > 0 else 0.1
    sphere_faces = sphere_area / face_area_avg if face_area_avg > 0 else 100
    ratio = num_faces / max(sphere_faces, 1)
    return min(max((ratio - 0.5) / 5.0, 0.0), 1.0)


def _compute_max_overhang(mesh: trimesh.Trimesh) -> tuple[float, bool]:
    """计算最大悬垂角度和是否有悬垂。"""
    if len(mesh.faces) == 0:
        return 0.0, False
    face_normals = mesh.face_normals
    dot_products = -face_normals[:, 2]
    dot_products = np.clip(dot_products, -1.0, 1.0)
    angles = np.degrees(np.arccos(dot_products))
    downward = dot_products > 0
    if not np.any(downward):
        return 0.0, False
    max_angle = float(np.max(angles[downward]))
    return max_angle, max_angle > 30


def auto_orient(stl_path: str, output_path: str) -> dict:
    """将 STL 模型居中并贴到热床平面（保持原始朝向，不旋转）。

    用户通过浏览器中的 3D 预览手动旋转和摆放。

    Args:
        stl_path: 输入 STL 路径
        output_path: 输出摆正后的 STL 路径

    Returns:
        dict: {dimensions: [x,y,z], volume, surface_area}
    """
    mesh = trimesh.load_mesh(stl_path, process=False)
    if mesh is None or not isinstance(mesh, trimesh.Trimesh):
        raise ValueError(f"无法加载 STL 文件: {stl_path}")

    # 单位检测与缩放
    if mesh.extents.max() < 10:
        mesh.apply_scale(1000.0)

    # 居中 X,Y 并贴到热床 Z=0（不旋转，保持原始朝向）
    centroid = mesh.centroid
    z_min = float(mesh.vertices[:, 2].min())
    mesh.apply_translation([-centroid[0], -centroid[1], -z_min])

    # 导出
    mesh.export(output_path, file_type="stl")

    extents = mesh.extents
    return {
        "dimensions": [float(extents[0]), float(extents[1]), float(extents[2])],
        "volume": float(mesh.volume),
        "surface_area": float(mesh.area),
    }


def analyze(stl_path: str) -> ModelFeatures:
    """分析 STL 文件，提取模型特征。

    Args:
        stl_path: STL 文件路径

    Returns:
        ModelFeatures: 模型特征数据

    Raises:
        FileNotFoundError: 文件不存在
        ValueError: 文件不是有效的 STL 格式
    """
    try:
        mesh = trimesh.load_mesh(stl_path, process=False)
    except ValueError as e:
        raise FileNotFoundError(f"STL 文件不存在或无法读取: {stl_path}") from e
    if mesh is None or not isinstance(mesh, trimesh.Trimesh):
        raise ValueError(f"无法加载 STL 文件: {stl_path}")

    if len(mesh.vertices) == 0:
        raise ValueError(f"STL 文件没有顶点: {stl_path}")

    raw_extents = mesh.extents
    scale = 1.0
    if raw_extents.max() < 10:
        scale = 1000.0
    if scale != 1.0:
        mesh.apply_scale(scale)

    bbox = mesh.bounding_box_oriented
    extents = bbox.extents if bbox is not None else mesh.extents
    bbox_dims = (float(extents[0]), float(extents[1]), float(extents[2]))

    volume = float(mesh.volume) if mesh.volume > 0 else 0.0
    surface_area = float(mesh.area) if mesh.area > 0 else 0.0

    max_overhang, has_overhang = _compute_max_overhang(mesh)
    complexity = _compute_complexity(mesh)

    return ModelFeatures(
        bounding_box=bbox_dims,
        volume=volume,
        surface_area=surface_area,
        max_overhang_angle=max_overhang,
        has_overhang=has_overhang,
        complexity_score=complexity,
    )