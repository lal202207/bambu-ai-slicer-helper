# 需求文档

## 项目定位

Bambu Studio 参数推荐助手 — 基于 STL 模型几何特征和耗材类型，智能推荐 3D 打印切片参数。
目标打印机：Bambu Lab P2S（0.4mm 喷嘴）。

## 已实现需求

### 1. STL 模型分析
- 自动加载 STL 文件（trimesh）
- 提取：尺寸、体积、表面积、悬垂角度、复杂度评分
- 自动单位检测（m→mm 缩放）

### 2. 双通道推荐

#### 规则引擎
- YAML 配置驱动（`config/plastics.yaml`）
- 覆盖材料：PLA（5 目标完整）、PETG（5 目标）、ABS（5 目标）
- 优化目标：quality、speed、strength、material、beginner
- 复杂度微调（±20%）

#### AI 推荐
- 调用 OpenAI 兼容接口（默认硅基流动）
- 5 套按目标定制的系统提示词
- 失败自动回退规则引擎
- 支持 .env 或 Web UI 内动态配置 API Key/BASE URL/Model

### 3. CLI 命令行
- `bambu-slicer-helper model.stl --target quality`
- 支持 `--ai`、`--export-config` 参数
- 输出 ASCII 表格，含推荐理由 + 调大/调小效果
- 结尾显示对齐总参数数

### 4. Web 界面
- FastAPI 服务（`web/app.py`）
- 两阶段工作流：预览摆盘 → 推荐参数
- 上传支持 `.stl` 和 `.3mf`
- Three.js 3D 预览（TransformControls 旋转/移动操控器）
- 模型 info 栏（尺寸、体积）
- 可折叠「查看当前提示词」面板
- 可折叠「参数说明」卡片（理由 + 调大/调小效果）
- 一键「在 Bambu Studio 中打开」

### 5. Bambu Studio 集成

#### 配置导出
- 导出 JSON process 配置文件
- 63 参数与 P2S 预设完全对齐
- 以 `load_defaults()`（P2S 系统预设）为基线，覆盖推荐参数
- 写入 Bambu Studio 配置目录（`%APPDATA%\BambuStudio\user\4038183907\process\`）

#### .3MF 桥接
- 解析 `.3mf`（ZIP 内含 XML 网格 + JSON 配置）
- trimesh 直接加载 `.3mf` 提取网格
- 保留用户原始全部参数（`raw_settings`）
- 注入推荐参数后写入修改后 `.3mf`
- 下载「修改后的 .3mf」或一键在 Bambu Studio 中打开

#### 桌面快捷方式
- `桌面/启动Bambu Slicer Helper.bat` — 启动 Web 服务
- `桌面/在BambuStudio中打开.bat` — 打开 Bambu Studio 加载模型+配置

## 工作流（用户确认）

```
① Bambu Studio 中摆盘 → Ctrl+S 保存为 .3mf
② 拖入网页 → 上传并预览
③ 选材料 + 优化目标 → 获取推荐
④ 下载修改后的 .3mf 或在 Bambu Studio 中打开
```

## 测试状态
- pytest: 12/12 通过（test_analyzer 4 + test_engine 7 + 1 配置）