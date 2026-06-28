# Bambu AI Slicer Helper

Bambu Studio 参数推荐助手 — 基于 STL 模型几何特征和耗材类型，智能推荐 3D 打印切片参数。

## 快速开始

### 方式一：一键启动（推荐）

1. 解压 `Bambu_AI_Slicer_Helper.zip`
2. 双击 **`start.bat`**（自动创建虚拟环境 → 安装依赖 → 启动 Web 服务 → 打开浏览器）
3. 或者双击 **`Bambu Slicer Helper.lnk`**

### 方式二：手动启动

```bash
# 进入项目目录
cd bambu-ai-slicer-helper

# 安装依赖
pip install -r requirements.txt

# 启动 Web 服务
python -m uvicorn web.app:app --host 127.0.0.1 --port 9000

# 打开浏览器访问 http://localhost:9000
```

### 方式三：CLI 命令行

```bash
# 基础推荐
python -m bambu_slicer_helper tests/sample_cube.stl --target beginner

# AI 推荐 + 导出 Bambu Studio 配置
python -m bambu_slicer_helper tests/sample_cube.stl --target strength --ai --export-config my_config.json
```

## 功能

### 双通道推荐
- **规则引擎**：YAML 配置驱动，覆盖 PLA/PETG/ABS/TPU/PC × 5 优化目标，20+ 参数
- **AI 推荐**：可选硅基流动 API（Qwen2.5-72B），5 套按目标定制的系统提示词，失败自动回退规则引擎

### 核心能力
- **STL/.3MF 自动分析**：提取尺寸、体积、表面积、悬垂角度、复杂度评分
- **参数说明卡片**：每条参数显示推荐理由 + 调大/调小效果
- **Bambu Studio 配置导出**：一键注入 .3mf 工艺配置 + 导出 JSON
- **中/英文界面切换**：右上角 English/中文 按钮

### 支持材料

| 材料 | 适用场景 | 优化目标 |
|------|---------|---------|
| PLA | 通用打印、新手 | quality / speed / strength / material / beginner |
| PETG | 耐热件、户外件 | 同上 |
| ABS | 结构件、功能原型 | 同上 |
| TPU | 柔性件、减震/密封 | 同上 |
| PC | 高强度工程件、耐高温 | 同上 |

## 项目结构

```
bambu-ai-slicer-helper/
├── start.bat              # 一键启动脚本（自动安装依赖）
├── Bambu Slicer Helper.lnk # 桌面快捷方式
├── .env                   # AI API 配置（自行填写）
├── config/
│   └── plastics.yaml      # 材料×优化目标 规则库（5 材料 × 5 目标）
├── src/                   # 核心逻辑
│   ├── cli.py             # 命令行入口
│   ├── analyzer.py        # STL 分析（trimesh）
│   ├── engine.py          # 规则引擎
│   ├── recommender.py     # 推荐器（规则 + AI 双模式）
│   ├── ai_advisor.py      # AI 调用（硅基流动 API）
│   └── three_mf_handler.py# .3mf 读写
├── web/                   # Web 界面
│   ├── app.py             # FastAPI 路由
│   ├── static/            # CSS / i18n / 上传目录
│   └── templates/         # index.html
└── tests/                 # 14 个测试用例
```

## AI 推荐配置

在项目根目录创建 `.env` 文件：

```env
AI_API_BASE_URL=https://api.siliconflow.cn/v1
AI_MODEL=Qwen/Qwen2.5-72B-Instruct
AI_API_KEY=你的API密钥
```

不配置 AI 也能使用（自动回退规则引擎）。

## 环境要求

- Python 3.10+
- Windows / macOS / Linux