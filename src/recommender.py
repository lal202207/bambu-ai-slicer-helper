"""推荐结果组装模块。

串联 analyzer 和 engine/AI，生成完整的 Recommendation。
支持规则引擎和 AI 推荐两种模式。
"""

from src.ai_advisor import recommend_via_ai
from src.analyzer import analyze
from src.engine import recommend as rule_recommend
from src.models import (
    ModelFeatures,
    OptimizationTarget,
    Recommendation,
    TargetParams,
)


def generate(
    stl_path: str,
    material: str = "PLA",
    target: OptimizationTarget = OptimizationTarget.BEGINNER,
    use_ai: bool = False,
    api_config: dict | None = None,
) -> Recommendation:
    """完整推荐流程：分析 STL → 规则匹配或AI推荐 → 组装结果。

    Args:
        stl_path: STL 文件路径
        material: 材料名称（默认 PLA）
        target: 优化目标（默认 BEGINNER）
        use_ai: 是否使用 AI 推荐（默认 False，使用规则引擎）
        api_config: 可选，AI API 配置（api_key/base_url/model）

    Returns:
        Recommendation: 完整推荐结果
    """
    model = analyze(stl_path)

    if use_ai:
        params = recommend_via_ai(model, material, target, api_config=api_config)
        if params is None:
            # AI 失败时回退规则引擎
            params = rule_recommend(material, model, target)
    else:
        params = rule_recommend(material, model, target)

    return Recommendation(
        material=material,
        target=target,
        model=model,
        params=params,
    )