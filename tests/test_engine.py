"""测试规则引擎模块。"""

import pytest
from src.engine import recommend, _load_rules, _adjust_by_complexity
from src.models import ModelFeatures, OptimizationTarget


def _make_cube_features() -> ModelFeatures:
    """创建一个简单方块的特征数据"""
    return ModelFeatures(
        bounding_box=(20, 30, 40),
        volume=24000.0,
        surface_area=5200.0,
        max_overhang_angle=0.0,
        has_overhang=False,
        complexity_score=0.16,
    )


class TestLoadRules:
    def test_load_returns_dict(self):
        rules = _load_rules()
        assert isinstance(rules, dict)
        assert "PLA" in rules
        assert "PETG" in rules
        assert "ABS" in rules

    def test_each_material_has_at_least_one_target(self):
        rules = _load_rules()
        for mat_name, mat_data in rules.items():
            assert len(mat_data) >= 1, f"{mat_name} 没有定义任何优化目标"


class TestRecommend:
    def test_pla_quality(self):
        feat = _make_cube_features()
        params = recommend("PLA", feat, OptimizationTarget.QUALITY)
        assert params.layer_height < params.line_width
        assert params.wall_loops >= 2
        assert params.sparse_infill_density >= 5

    def test_speed_vs_quality(self):
        """速度目标的层高应高于质量目标"""
        feat = _make_cube_features()
        quality = recommend("PLA", feat, OptimizationTarget.QUALITY)
        speed = recommend("PLA", feat, OptimizationTarget.SPEED)
        assert speed.layer_height > quality.layer_height

    def test_strength_has_most_walls(self):
        """强度目标的墙层数应最多"""
        feat = _make_cube_features()
        strength = recommend("PLA", feat, OptimizationTarget.STRENGTH)
        speed = recommend("PLA", feat, OptimizationTarget.SPEED)
        assert strength.wall_loops >= speed.wall_loops

    def test_invalid_material(self):
        feat = _make_cube_features()
        with pytest.raises(ValueError, match="不支持的材料"):
            recommend("NYLON", feat, OptimizationTarget.QUALITY)

    def test_material_case_insensitive(self):
        """材料名大小写不敏感"""
        feat = _make_cube_features()
        params_upper = recommend("PLA", feat, OptimizationTarget.BEGINNER)
        params_lower = recommend("pla", feat, OptimizationTarget.BEGINNER)
        assert params_upper.layer_height == params_lower.layer_height


class TestAdjustByComplexity:
    def test_simple_model_small_adjustment(self):
        """低复杂度模型调整幅度应小"""
        result = _adjust_by_complexity(0.2, 0.1, OptimizationTarget.QUALITY)
        assert 0.16 <= result <= 0.24