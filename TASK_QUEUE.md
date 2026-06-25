# 任务队列（TASK_QUEUE.md）

## 状态标记
- 🔴 阻塞 / 🔶 待做 / 🟢 已完成

## 近期已完成

| 任务 | 验收标准 | 状态 |
|------|----------|------|
| 3D 预览 TransformControls 操控 | 浏览器内拖拽旋转环/移动箭头 | 🟢 |
| .3mf 上传解析 | 上传 .3mf 提取网格 + 参数 | 🟢 |
| 63 参数与 P2S 对齐 | CLI 显示 63 参数，.3mf 注入 63+ 参数 | 🟢 |
| 桌面快捷启动 .bat | 双击启动 uvicorn 服务器 | 🟢 |
| 查看当前提示词 UI | 推荐结果上方折叠面板显示 prompt | 🟢 |
| 参数说明卡片 | 每条参数显示理由 + 调大/调小效果 | 🟢 |
| 一键在 Bambu Studio 中打开 | 生成 .bat 打开模型 + 配置注入 | 🟢 |
| 项目交接文档 | 5 个 .md 文件生成 | 🟢 |

## 下一步待做

### 🔶 1. Git 初始化 + .gitignore
- **验收**：`git init` 成功，`git status` 显示正确忽略文件
- **文件**：项目根目录 `.gitignore`
- **依赖**：无

### 🔶 2. 桌面快捷图标更换
- **验收**：`启动Bambu Slicer Helper.bat` 使用 Bambu Studio 风格的图标
- **文件**：桌面 .bat 文件
- **依赖**：无

### 🔶 3. AI 推荐模式端到端测试
- **验收**：有 API Key 时 AI 推荐返回合理参数，无 API Key 时自动回退规则引擎
- **文件**：`web/app.py`、`src/recommender.py`
- **依赖**：API Key

### 🔶 4. 添加更多材料规则
- **验收**：`config/plastics.yaml` 中新增材料（如 TPU、PC）的 5 目标规则
- **文件**：`config/plastics.yaml`、`src/engine.py`

### 🔶 5. 大型 STL 文件上传性能优化
- **验收**：>50MB STL 文件在 5 秒内完成上传+分析
- **文件**：`web/app.py`、`src/analyzer.py`

### 🔶 6. Web UI 国际化
- **验收**：支持中/英文切换
- **文件**：`web/templates/index.html`

## 未来可能

| 任务 | 优先级 |
|------|--------|
| 更多打印机预设（A1 mini、X1C） | 中 |
| 历史推荐记录保存 | 低 |
| 批量 STL 分析 | 低 |
| 参数对比功能（规则 vs AI） | 中 |

## 已知 Bug

- 无已知 Bug（当前 12/12 测试通过）
- ⚠ 校准 .3mf（无 `project_settings.config`）的 `modified_3mf_url` 不会返回（因 `has_3mf` 为 False）— 已处理，用 .3mf 上传的原始文件会创建新配置段