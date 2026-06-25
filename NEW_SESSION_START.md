# 新会话启动提示词（NEW_SESSION_START.md）

将此提示词发给新 AI 助手以恢复上下文：

---

你接手一个 Bambu AI Slicer Helper 项目，位于 `E:\bambu-ai-slicer-helper\`。

## 快速启动

```bash
cd /e/bambu-ai-slicer-helper
eval $(python -m venv venv && source venv/bin/activate)
pip install -r requirements.txt
/e/Anaconda/python.exe -m pytest tests/ -v   # 期望 12/12 通过
```

Web 启动：`uvicorn web.app:app --port 9000`
CLI 测试：`/e/Anaconda/python.exe -m src.cli tests/sample_cube.stl --target quality`

## 环境

- Python 3.11+（Anaconda: `/e/Anaconda/python.exe`）
- Bambu Studio: `E:\Bambu Studio\bambu-studio.exe`
- 用户 ID: `4038183907`
- Bambu Studio 配置目录: `%APPDATA%\BambuStudio\user\4038183907\process\`
- 桌面快捷方式: `%USERPROFILE%\Desktop\`
- Web 端口: 9000

## 项目核心逻辑

1. **输入**：用户上传 `.stl` 或 `.3mf`
2. **分析**：`src/analyzer.py` → 尺寸/体积/悬垂/复杂度 + 自动摆正
3. **推荐**：`src/recommender.py` → 规则引擎或 AI（硅基流动 API）
4. **注入**：`.3mf` 时读取原始 63+ 参数，覆盖推荐参数，保持其余不变
5. **输出**：CLI 表格 / Web 结果 / 修改后 .3mf / JSON 配置

## 关键文件

| 文件 | 用途 |
|------|------|
| `src/models.py` | TargetParams（含 explanations + raw_settings） |
| `src/engine.py` | 规则引擎 + `_PARAM_EFFECTS` + `_build_explanations()` |
| `src/analyzer.py` | STL 分析 + `auto_orient()` |
| `src/presets.py` | `load_defaults()` 加载 P2S 63 参数基线 |
| `src/three_mf_handler.py` | .3mf 解析/注入 |
| `src/config_exporter.py` | 导出完整 JSON 配置 |
| `src/ai_prompt.py` | AI 系统提示词模板 |
| `src/ai_advisor.py` | AI API 调用 + 响应解析 |
| `web/app.py` | FastAPI 三端点（preview/recommend/open-in-bambu） |
| `web/templates/index.html` | Three.js UI（TransformControls） |
| `config/plastics.yaml` | PLA/PETG/ABS × 5 目标规则 |

## 参考文档（全部在项目根目录）

- `REQUIREMENTS.md` — 完整需求
- `DECISIONS.md` — 已做决定（含否决方案的理由）
- `OPEN_QUESTIONS.md` — 待确认问题
- `TASK_QUEUE.md` — 任务队列 + 验收标准
- `AGENTS.md` — 开发边界

## 用户偏好

- 语言：中文
- 交互模式：用户提需求 → AI 出方案 → 用户选/改 → 拆小步执行 → 每步验证 → 自动继续到完成
- 不要在做之前先请示，做完了再汇报
- 每次写入不超过 150 行
- 每个改动后验证（pytest / curl 端到端）
- 如果 `Stream stalled mid tool-call`，把该步分更小重试

## 下一步

见 `TASK_QUEUE.md`。优先处理标 🔶 的任务。