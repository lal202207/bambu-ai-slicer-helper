"""测试 STL 分析模块。"""

import os
import pytest
from src.analyzer import analyze, _compute_complexity, _compute_max_overhang

_TEST_DIR = os.path.join(os.path.dirname(__file__))
_CUBE_PATH = os.path.join(_TEST_DIR, "sample_cube.stl")
_COMPLEX_PATH = os.path.join(_TEST_DIR, "sample_complex.stl")


def test_simple_cube():
    """方块模型：应正确识别尺寸、无悬垂、低复杂度"""
    feat = analyze(_CUBE_PATH)
    x, y, z = feat.bounding_box
    assert abs(x - 20) < 0.1
    assert abs(y - 30) < 0.1
    assert abs(z - 40) < 0.1
    assert feat.volume > 23000
    assert feat.has_overhang is False
    assert feat.complexity_score < 0.3


def test_complex_model():
    """复杂模型：应检测到悬垂、更高的复杂度"""
    feat = analyze(_COMPLEX_PATH)
    assert feat.has_overhang is True
    assert feat.max_overhang_angle > 45
    assert feat.complexity_score > 0.1


def test_complexity_returns_float():
    """复杂度评分应在合理范围内"""
    feat = analyze(_CUBE_PATH)
    assert 0.0 <= feat.complexity_score <= 1.0


def test_nonexistent_file():
    """不存在的文件应抛出 FileNotFoundError"""
    with pytest.raises(FileNotFoundError):
        analyze("nonexistent.stl")