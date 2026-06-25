# 项目交接文档（PROJECT_HANDOFF.md）

## 项目概览

**名称**：Bambu AI Slicer Helper
**路径**：`E:\bambu-ai-slicer-helper\`
**定位**：Bambu Studio P2S（0.4mm 喷嘴）的 AI 参数推荐助手
**语言**：Python 3.11+
**Web 框架**：FastAPI + uvicorn
**3D 引擎**：trimesh + Three.js

## 文件清单

### 核心模块

| 文件 | 行数 | 用途 |
|------|------|------|
| `src/__main__.py` | 5 | `python -m` 入口 |
| `src/cli.py` | ~100 | argparse CLI，支持 --ai/--export-config |
| `src/models.py` | ~100 | ModelFeatures, TargetParams, ParamDetail, Recommendation |
| `src/analyzer.py` | ~130 | STL 分析（尺寸/体积/悬垂/复杂度）+ auto_orient() |
| `src/engine.py` | ~250 | YAML 规则引擎 + 复杂度微调 + _PARAM_EFFECTS 知识库 |
| `src/recommender.py` | ~70 | 编排器：分析→推荐（规则/AI 双模式+自动回退） |
| `src/formatter.py` | ~150 | ASCII 表格输出（含理由+调大/调小效果） |
| `src/ai_advisor.py` | ~130 | AI 推荐（httpx 调用硅基流动） |
| `src/ai_prompt.py` | ~170 | 5 套按目标定制的系统提示词 |
| `src/config_exporter.py` | ~100 | 导出 63+ 参数 JSON 配置 |
| `src/three_mf_handler.py` | ~150 | .3mf 解析/注入（ZIP+XML+JSON） |
| `src/presets.py` | ~80 | 加载 P2S 系统预设 63 参数基线 |

### Web 模块

| 文件 | 行数 | 用途 |
|------|------|------|
| `web/app.py` | ~220 | FastAPI 服务：/preview, /recommend, /open-in-bambu |
| `web/templates/index.html` | ~290 | 两阶段 UI（上传→预览→推荐）含 TransformControls |
| `web/static/style.css` | ~230 | 样式 |

### 配置与数据

| 文件 | 用途 |
|------|------|
| `config/plastics.yaml` | PLA/PETG/ABS × 5 目标规则库 |
| `requirements.txt` | 9 个依赖 |
| `pyproject.toml` | 打包配置，CLI 入口 |
| `.env.example` | AI API 配置模板（硅基流动） |
| `AGENTS.md` | 开发边界与规则 |

### 测试

| 文件 | 用例数 |
|------|--------|
| `tests/test_analyzer.py` | 4 |
| `tests/test_engine.py` | 7 |
| `tests/` | sample_cube.stl + sample_complex.stl |

### 交接文档

| 文件 | 内容 |
|------|------|
| `PROJECT_HANDOFF.md` | 本文件 |
| `REQUIREMENTS.md` | 完整需求列表 |
| `DECISIONS.md` | 已做决定及理由 |
| `OPEN_QUESTIONS.md` | 待确认问题 |
| `TASK_QUEUE.md` | 任务队列 + 验收标准 |

## 架构概览

```
用户输入（STL/.3mf）
       ↓
  src/analyzer.py    ← 加载+分析+摆正
       ↓
  src/recommender.py ← 编排器
       ├── src/engine.py      ← 规则引擎（YAML + 复杂度）
       └── src/ai_advisor.py  ← AI 推荐（API）
       ↓
  src/three_mf_handler.py ← .3mf 注入
  src/config_exporter.py  ← JSON 导出
  src/formatter.py        ← CLI 表格输出
       ↓
  web/app.py ← FastAPI 服务
  web/templates/index.html ← Three.js UI
```

## 关键数据结构

### TargetParams
- 必填：layer_height, line_width, wall_loops, sparse_infill_density, support_enabled
- 可选：top/bottom_shell_layers, infill_pattern, 各种速度/加速度/温度
- 理由字段：layer_height_reason 等（旧版兼容）
- explanations: dict[str, ParamDetail]（新版：理由+调大/调小效果）
- raw_settings: dict（.3mf 原始完整参数）

### ParamDetail
- reason: str — 推荐理由
- increase_effect: str — 调大效果
- decrease_effect: str — 调小效果

### Recommendation
- material, target, model (ModelFeatures), params (TargetParams)

## 工作流

### CLI 模式
```bash
python -m src.cli model.stl --target quality
python -m src.cli model.stl --target speed --ai --export-config out.json
```

### Web 模式
```bash
# 启动
uvicorn web.app:app --port 9000
# 或双击桌面 启动Bambu Slicer Helper.bat
```

浏览器访问 http://localhost:9000 →
1. 上传 .stl 或 .3mf
2. 3D 预览（TransformControls 旋转/移动）
3. 选材料 + 目标 → 获取推荐
4. 结果：参数表 + 修改后 .3mf + 配置下载

### .3mf 注入流程
```
用户 .3mf → 解析 project_settings.config（JSON）
         → extract_settings() 读取原始参数
         → load_defaults() 加载 P2S 基线（63 参数）
         → params_to_3mf_settings() 覆盖推荐参数
         → inject_settings() 写回 .3mf
```

## 测试

```bash
cd /e/bambu-ai-slicer-helper
/e/Anaconda/python.exe -m pytest tests/ -v
# 期望：12/12 通过
```

## 桌面文件

| 文件 | 路径 |
|------|------|
| 启动Bambu Slicer Helper.bat | `%USERPROFILE%\Desktop\` |
| 在BambuStudio中打开.bat | 动态生成到桌面 |

## Bambu Studio 配置目录
```
%APPDATA%\BambuStudio\user\4038183907\process\
  AI Recommended @PLA.json
  AI Recommended @PLA.info
```

## 依赖
```
trimesh>=4.0  numpy>=1.24  pyyaml>=6.0
python-dotenv>=1.0  httpx>=0.27
fastapi>=0.110  uvicorn>=0.29  jinja2>=3.1  python-multipart>=0.0.9
```