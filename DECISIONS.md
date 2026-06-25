# 已做决定（DECISIONS.md）

> 标记说明：[D] = 已确认的决定，[A] = 替代方案被否决的原因

## 架构决策

### [D] 两阶段工作流
- **决策**：上传→预览摆盘（Phase 1），参数选择→推荐（Phase 2），分开两阶段
- **理由**：贴近 Bambu Studio 的「先摆盘再切片」流程
- **否决**：单阶段（上传即推荐）— 用户无法先预览摆盘

### [D] Three.js TransformControls 操控器
- **决策**：使用 Three.js 的 TransformControls 实现旋转/移动操作（类似 Bambu Studio 的拖拽环/箭头）
- **否决**：按钮式旋转（↺左旋/↻右旋）— 操控不直观，已移除

### [D] .3mf 桥接为推荐方案
- **决策**：Bambu Studio 导出 .3mf → 上传到本工具 → 注入推荐参数 → 下载修改后的 .3mf
- **理由**：不动 Bambu Studio 本身，无插件/CLI 依赖，.3mf 含完整模型+参数
- **否决**：
  - A. Bambu Studio 插件（API 不公开，版本升级风险）
  - B. Bambu Studio CLI（Windows 版 CLI 无输出，`--load-settings` 不保证生效）
  - C. 文件监听（需常驻后台进程，调试复杂）

### [D] 63 参数与 P2S 完全对齐
- **决策**：以 Bambu Studio 的 P2S 系统预设（0.20mm Standard）为基线，覆盖推荐参数，保留全部未修改参数
- **理由**：输出 JSON 和 .3mf 包含全部 63+ 参数，Bambu Studio 打开即可用
- **否决**：仅导出推荐参数（20 个）— 导入后其他参数丢失，用户需手动补

### [D] raw_settings 兜底
- **决策**：TargetParams 增加 `raw_settings: dict` 字段，存储用户原始 .3mf 全部参数
- **理由**：注入时以 raw_settings 为基础，仅覆盖推荐参数，其余保留

## 参数规则

### [D] PLA 优先覆盖
- **决策**：PLA 材料优先开发全 5 目标规则，PETG/ABS 跟随
- **原因**：PLA 最常用，快速验证后可扩展

### [A] 不直接用 Bambu Studio CLI
- **否决原因**：Windows 版 `bambu-studio.exe --help` 无输出，无法可靠使用 CLI 参数注入

## Web 界面

### [D] 上传支持 .stl 和 .3mf
- accept 属性包含 `.stl,.3mf`

### [D] 桌面快捷 .bat 启动服务
- 双击 `启动Bambu Slicer Helper.bat` 即启动 `uvicorn web.app:app --host 127.0.0.1 --port 9000`

## 用户交互流程

### [D] 交互模式
- 用户提需求 → 开发者出 2-3 方案 → 用户选/改 → 拆小步执行 → 每步验证 → 直到完成