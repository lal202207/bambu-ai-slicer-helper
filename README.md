# Bambu AI Slicer Helper

Bambu Studio 参数推荐助手 — 基于 STL 模型几何特征和耗材类型，智能推荐 3D 打印切片参数。

## 已实现功能

### 双通道推荐
- **CLI 命令行**：`bambu-slicer-helper model.stl --target quality`
- **Web 界面**：FastAPI + Three.js 3D 预览（上传 STL → 分析 → 推荐 → 下载配置）

### 推荐模式
- **规则引擎**：YAML 配置驱动，覆盖 PLA/PETG/ABS × 5 优化目标（quality / speed / strength / material / beginner），20+ 参数
- **AI 推荐**：可选硅基流动 API（Qwen2.5-72B），5 套按目标定制的系统提示词，失败自动回退规则引擎

### 核心能力
- **STL 自动分析**：trimesh 提取尺寸、体积、表面积、悬垂角度、复杂度评分
- **Bambu Studio 配置导出**：输出兼容的 JSON 配置，`--load-settings` 一键加载
- **3D 模型预览**：Web 界面内 Three.js 渲染（旋转/缩放/平移）

## 不做的事

- ❌ 不直接操控 Bambu Studio 或发送 G-code
- ❌ 不引入 ML 模型训练或推理
- ❌ 不做切片或 G-code 生成
- ❌ 不支持第三方切片软件

## 环境要求

- Python 3.11+
- pip

## 快速开始

```bash
# 进入项目目录
cd bambu-ai-slicer-helper

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# 安装依赖
pip install -r requirements.txt
```

### CLI 模式

```bash
# 基础推荐
python -m bambu_slicer_helper tests/sample_cube.stl --target beginner

# AI 推荐 + 导出 Bambu Studio 配置
python -m bambu_slicer_helper tests/sample_cube.stl --target strength --ai --export-config my_config.json
```

### Web 模式

```bash
python -m uvicorn web.app:app --port 9000
# 打开 http://localhost:9000
```

可选：在 `.env` 中配置 AI API Key，或在 Web UI 的「⚙️ API 设置」中填写（自动保存到浏览器）。

## 项目结构

```
bambu-ai-slicer-helper/
├── AGENTS.md              # AI 开发边界
├── README.md              # 本文件
├── requirements.txt       # Python 依赖（9 个）
├── pyproject.toml         # 打包配置，CLI 入口点
├── .env.example           # AI API 配置模板
├── config/
│   └── plastics.yaml      # 材料×优化目标 规则库（PLA/PETG/ABS × 5 目标）
├── src/
│   ├── __init__.py
│   ├── __main__.py        # python -m 入口
│   ├── cli.py             # argparse 命令行
│   ├── models.py          # 数据模型（20+ 参数字段）
│   ├── analyzer.py        # trimesh STL 几何分析
│   ├── engine.py          # YAML 规则推荐引擎
│   ├── recommender.py     # 编排器（规则/AI 双模式 + 自动回退）
│   ├── formatter.py       # ASCII 表格输出
│   ├── ai_advisor.py      # AI 推荐（httpx 调用 API）
│   ├── ai_prompt.py       # 按优化目标定制系统提示词
│   └── config_exporter.py # 导出 Bambu Studio JSON 配置
├── web/
│   ├── app.py             # FastAPI Web 服务
│   ├── templates/
│   │   └── index.html     # Web UI（Three.js 3D 预览 + 参数选择）
│   └── static/
│       └── style.css      # Web 样式
└── tests/
    ├── __init__.py
    ├── sample_cube.stl    # 测试方块（20×30×40mm）
    ├── sample_complex.stl # 测试复杂模型（带悬垂）
    ├── test_analyzer.py   # STL 分析测试（4 用例）
    └── test_engine.py     # 规则引擎测试（7 用例）
```

## 许可

MIT