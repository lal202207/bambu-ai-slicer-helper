"""命令行入口模块。

使用 argparse 解析用户输入，调用推荐流程并输出结果。
"""

import argparse
import os
import re
import sys

from src.models import OptimizationTarget
from src.recommender import generate
from src.formatter import format_recommendation


def _normalize_path(path: str) -> str:
    """将 bash MSYS 路径 (/c/xxx) 转为 Windows 路径 (C:/xxx)。"""
    if re.match(r"^/[a-zA-Z]/", path):
        drive = path[1].upper()
        rest = path[3:]
        return f"{drive}:{rest}"
    return path


def _parse_target(value: str) -> OptimizationTarget:
    """将字符串转换为 OptimizationTarget 枚举。"""
    target_map = {t.value: t for t in OptimizationTarget}
    if value not in target_map:
        valid = ", ".join(target_map.keys())
        raise argparse.ArgumentTypeError(f"无效的目标 '{value}'，可选: {valid}")
    return target_map[value]


def build_parser() -> argparse.ArgumentParser:
    """构建参数解析器。"""
    parser = argparse.ArgumentParser(
        prog="bambu-slicer-helper",
        description="Bambu Studio 参数推荐助手 — 基于 STL 模型分析和材料类型推荐切片参数",
    )
    parser.add_argument(
        "stl",
        type=str,
        help="STL 模型文件路径",
    )
    parser.add_argument(
        "--material", "-m",
        type=str,
        default="PLA",
        help="材料类型 (默认: PLA)",
    )
    parser.add_argument(
        "--target", "-t",
        type=_parse_target,
        default=OptimizationTarget.BEGINNER,
        help="优化目标: quality / speed / strength / material / beginner (默认: beginner)",
    )
    parser.add_argument(
        "--ai",
        action="store_true",
        help="使用 AI 推荐（默认使用规则引擎）",
    )
    parser.add_argument(
        "--export-config",
        type=str,
        metavar="FILENAME",
        help="将推荐结果导出为 Bambu Studio 可加载的 JSON 配置文件",
    )
    return parser


def main() -> None:
    """CLI 主入口。"""
    parser = build_parser()
    args = parser.parse_args()
    stl_path = _normalize_path(os.path.abspath(args.stl))

    try:
        rec = generate(stl_path, args.material, args.target, use_ai=args.ai)
        if args.export_config:
            from src.config_exporter import export_to_json
            path = export_to_json(rec, args.export_config)
            print(f"✅ 配置文件已导出: {path}")
            print(f"   在 Bambu Studio 中加载: bambu-studio --load-settings '\"machine.json;{path}\"' --slice 0 模型.stl")
        else:
            print(format_recommendation(rec))
    except FileNotFoundError as e:
        print(f"❌ 文件错误: {e}", file=sys.stderr)
        sys.exit(1)
    except ValueError as e:
        print(f"❌ 参数错误: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"❌ 未知错误: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()