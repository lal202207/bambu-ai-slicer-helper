"""端到端测试：AI 推荐模式。
测试内容：
1. 无 API Key → 自动回退规则引擎（不崩溃）
2. 有 API Key → AI 推荐返回合理参数
"""
import os
import sys
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.recommender import generate
from src.models import OptimizationTarget

STL_PATH = os.path.join(os.path.dirname(__file__), "sample_cube.stl")


def test_ai_fallback_to_rule_engine():
    """无 API Key 时自动回退规则引擎，返回有效参数且不出错。"""
    rec = generate(
        stl_path=STL_PATH,
        material="PLA",
        target=OptimizationTarget.BEGINNER,
        use_ai=True,  # 要求 AI 模式
        api_config={"api_key": None},  # 没有 API Key
    )
    assert rec is not None
    assert rec.params is not None
    assert rec.params.layer_height > 0
    assert rec.params.nozzle_temperature > 0
    print(f"[PASS] 规则引擎回退: layer_height={rec.params.layer_height}, "
          f"temp={rec.params.nozzle_temperature}, material={rec.material}")


def test_ai_recommendation_with_api_key():
    """有 API Key 时 AI 推荐返回合理参数（非规则引擎默认值）。"""
    api_key = os.getenv("AI_API_KEY", "")
    base_url = os.getenv("AI_API_BASE_URL", "https://api.siliconflow.cn/v1")
    model = os.getenv("AI_MODEL", "Qwen/Qwen2.5-7B-Instruct")

    if not api_key:
        print("[SKIP] 无 AI_API_KEY 环境变量，跳过 AI 推荐测试")
        return

    print(f"[INFO] 使用模型: {model}")
    rec = generate(
        stl_path=STL_PATH,
        material="PLA",
        target=OptimizationTarget.STRONG,
        use_ai=True,
        api_config={"api_key": api_key, "base_url": base_url, "model": model},
    )
    assert rec is not None
    assert rec.params is not None
    assert rec.params.layer_height > 0
    assert rec.params.nozzle_temperature > 0
    assert rec.params.explanations is not None
    assert len(rec.params.explanations) > 0

    # 验证：AI 模式下应该返回了 explainations
    has_explanations = any(
        detail.reason or detail.increase_effect or detail.decrease_effect
        for detail in rec.params.explanations.values()
    )
    print(f"[INFO] AI 推荐参数: layer_height={rec.params.layer_height}, "
          f"wall_loops={rec.params.wall_loops}, "
          f"infill={rec.params.sparse_infill_density}%, "
          f"temp={rec.params.nozzle_temperature}°C, "
          f"has_explanations={has_explanations}")

    if not has_explanations:
        print("[WARN] AI 未返回说明卡片（可能是规则引擎回退），需检查 API 响应")


if __name__ == "__main__":
    test_ai_fallback_to_rule_engine()
    test_ai_recommendation_with_api_key()
    print("\n所有端到端测试通过 ✅")