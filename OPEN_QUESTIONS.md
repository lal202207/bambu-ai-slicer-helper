# 待确认问题（OPEN_QUESTIONS.md）

## 确认级标记
- ❓ = 待确认问题
- 🟡 = 推测（需验证）
- 🔴 = 风险

## 技术待确认

### ❓ Bambu Studio CLI 是否支持 `--load-settings`
- 现状：Windows 版 `bambu-studio.exe --help` 无输出
- 推测：GUI 构建可能不支持 CLI 参数，或仅支持有限参数
- 当前方案：绕过 CLI，直接写入进程配置目录 + 提供修改后 .3mf

### ❓ `compute_stable_poses()` 性能
- 现状：当前 `auto_orient()` 仅居中贴热床，不旋转
- 推测：trimesh 的 `compute_stable_poses()` 可找到稳定朝向，但对高面数模型可能慢
- 待测：用复杂模型测试性能

### ❓ Python 版本兼容性
- 现状：`requires-python = ">=3.11"`
- 待确认：用户电脑 Python 版本（当前检测到 `E:\Anaconda\python.exe`）

## 功能待确认

### ❓ PETG/ABS YAML 规则完整性
- 现状：YAML 中 PETG/ABS 已有全部 5 目标
- 待确认：规则值是否经过实际打印验证
- 推测：当前值来自公开参考资料 + 文档，未实测

### ❓ AI 推荐的实际效果
- 现状：AI 推荐已实现，但用户电脑可能无 API Key
- 待确认：AI 返回的参数质量是否优于规则引擎

### ❓ .3mf 项目设置文件缺失处理
- 现状：校准 .3mf（`flowrate-test-pass1.3mf`）无 `Metadata/project_settings.config`
- 处理：`inject_settings()` 自动创建新配置
- 待确认：实际 Bambu Studio 用户项目是否都包含配置段

## 用户体验待确认

### ❓ 3D 预览性能
- 现状：未压缩 STL 直接用 Three.js STLLoader 加载
- 推测：大型模型（>50MB）可能加载慢
- 待确认：是否需要客户端/服务端压缩

### ❓ 桌面快捷方式路径包含空格
- 现状：`.bat` 文件中 `start "" "E:\Bambu Studio\bambu-studio.exe"...` 已处理空格
- 待确认：`%APPDATA%\BambuStudio\` 路径在不同 Windows 系统是否一致

## 项目基础设施

### ❓ Git 仓库状态
- 现状：项目根目录未初始化 Git
- 推荐：初始化仓库，`.gitignore` 排除 `web/static/uploads/`、`.env`、`__pycache__`

### ❓ 项目分发
- 现状：使用 `python -m src.cli` 或 `pip install -e .`
- 待确认：是否要打包为可分发的 `.exe`（PyInstaller）