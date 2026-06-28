"""Bambu AI Slicer Helper — Web 界面。

两阶段工作流:
1. /preview → 上传 STL/.3MF, 摆正, 返回 3D 预览
2. /recommend → AI/规则引擎推荐参数
3. /open-in-bambu → 导入 Bambu Studio
"""

import json
import os
import shutil
import uuid
from pathlib import Path

from fastapi import FastAPI, Form, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from src.analyzer import auto_orient
from src.models import OptimizationTarget
from src.recommender import generate
from src.formatter import format_recommendation
from src.config_exporter import export_to_json
from src.ai_prompt import build_user_prompt, get_system_prompt
from src.three_mf_handler import (
    extract_mesh,
    extract_settings,
    params_to_3mf_settings,
    get_model_name,
    inject_settings,
)

BAMBU_STUDIO_PATH = r"E:\Bambu Studio\bambu-studio.exe"

BASE_DIR = Path(__file__).parent
STATIC_DIR = BASE_DIR / "static"
TEMPLATES_DIR = BASE_DIR / "templates"
UPLOADS_DIR = STATIC_DIR / "uploads"

app = FastAPI(title="Bambu AI Slicer Helper")

UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/", response_class=HTMLResponse)
async def index():
    html_path = TEMPLATES_DIR / "index.html"
    return HTMLResponse(html_path.read_text(encoding="utf-8"))


@app.post("/preview")
async def preview(stl: UploadFile):
    """上传 STL 或 .3MF → 摆正 → 返回预览信息。"""
    fname = (stl.filename or "").lower()
    if not (fname.endswith(".stl") or fname.endswith(".3mf")):
        return JSONResponse({"error": "请上传 .stl 或 .3mf 文件"}, status_code=400)

    stl_id = uuid.uuid4().hex
    raw_filename = f"raw_{stl_id}.stl"
    oriented_filename = f"{stl_id}.stl"
    raw_path = os.path.join(str(UPLOADS_DIR), raw_filename)
    oriented_path = os.path.join(str(UPLOADS_DIR), oriented_filename)
    is_3mf = fname.endswith(".3mf")

    # 分块写入，避免大文件占满内存
    if is_3mf:
        raw_3mf = os.path.join(str(UPLOADS_DIR), f"raw_{stl_id}.3mf")
        with open(raw_3mf, "wb") as f:
            while chunk := await stl.read(2 * 1024 * 1024):
                f.write(chunk)
        mesh = extract_mesh(raw_3mf)
        mesh.export(raw_path, file_type="stl")
    else:
        with open(raw_path, "wb") as f:
            while chunk := await stl.read(2 * 1024 * 1024):
                f.write(chunk)

    try:
        info = auto_orient(raw_path, oriented_path)
        model_name = get_model_name(raw_3mf) if is_3mf else (stl.filename or "").removesuffix(".stl").removesuffix(".STL")
        return JSONResponse({
            "stl_id": stl_id,
            "stl_url": f"/static/uploads/{oriented_filename}",
            "dimensions": info["dimensions"],
            "volume": info["volume"],
            "surface_area": info["surface_area"],
            "is_3mf": is_3mf,
            "model_name": model_name,
        })
    except Exception as e:
        return JSONResponse({"error": f"处理失败: {e}"}, status_code=400)


@app.post("/recommend")
async def recommend(
    stl_id: str = Form(...),
    material: str = Form("PLA"),
    target: str = Form("beginner"),
    use_ai: bool = Form(False),
    api_key: str = Form(""),
    api_base_url: str = Form(""),
    api_model: str = Form(""),
):
    """分析已摆正的模型并推荐参数。"""
    oriented_path = os.path.join(str(UPLOADS_DIR), f"{stl_id}.stl")
    raw_3mf = os.path.join(str(UPLOADS_DIR), f"raw_{stl_id}.3mf")
    has_3mf = os.path.exists(raw_3mf)

    if not os.path.exists(oriented_path):
        return JSONResponse({"error": "模型未找到，请重新上传"}, status_code=400)

    api_config = None
    if use_ai and api_key:
        api_config = {"api_key": api_key, "base_url": api_base_url or None, "model": api_model or None}

    try:
        target_enum = OptimizationTarget(target)
        rec = generate(oriented_path, material, target_enum, use_ai=use_ai, api_config=api_config)

        config_filename = f"{stl_id}_config.json"
        config_path = os.path.join(str(UPLOADS_DIR), config_filename)
        export_to_json(rec, config_path)

        html_output = format_recommendation(rec)
        stl_url = f"/static/uploads/{stl_id}.stl"
        config_url = f"/static/uploads/{config_filename}"

        raw_settings = {}
        modified_3mf_url = None
        if has_3mf:
            raw_settings = extract_settings(raw_3mf)
            rec.params.raw_settings = raw_settings
        new_settings = params_to_3mf_settings(rec.params)
        if has_3mf:
            modified_3mf = os.path.join(str(UPLOADS_DIR), f"{stl_id}_recommended.3mf")
            inject_settings(raw_3mf, new_settings, modified_3mf)
            modified_3mf_url = f"/static/uploads/{stl_id}_recommended.3mf"

        if use_ai:
            sys_prompt = get_system_prompt(target_enum)
            user_prompt = build_user_prompt(rec.model, rec.material, target_enum)
            prompt_text = sys_prompt + "\n\n---\n\n" + user_prompt
        else:
            prompt_text = "（使用规则引擎，未调用 AI）"

        explanations_ser = {}
        for key, detail in rec.params.explanations.items():
            explanations_ser[key] = {"reason": detail.reason, "increase_effect": detail.increase_effect, "decrease_effect": detail.decrease_effect}

        return JSONResponse({
            "stl_url": stl_url,
            "config_url": config_url,
            "modified_3mf_url": modified_3mf_url,
            "html": html_output,
            "prompt": prompt_text,
            "explanations": explanations_ser,
        })
    except Exception as e:
        return JSONResponse({"error": f"处理失败: {e}"}, status_code=400)


@app.post("/open-in-bambu")
async def open_in_bambu(
    stl_id: str = Form(...),
    stl_filename: str = Form(""),
):
    """将推荐配置导入 Bambu Studio 并打开模型。"""
    oriented_path = os.path.join(str(UPLOADS_DIR), f"{stl_id}.stl")
    config_abs = os.path.join(str(UPLOADS_DIR), f"{stl_id}_config.json")
    modified_3mf = os.path.join(str(UPLOADS_DIR), f"{stl_id}_recommended.3mf")
    has_3mf = os.path.exists(modified_3mf)
    if has_3mf:
        open_path = modified_3mf
        display_type = ".3mf（含 AI 推荐参数）"
    else:
        open_path = oriented_path
        display_type = "STL"
    if not os.path.exists(open_path):
        return JSONResponse({"error": "文件不存在"}, status_code=400)
    if os.path.exists(config_abs):
        with open(config_abs, encoding="utf-8") as f:
            export_data = json.load(f)
        profile_name = export_data.get("name", "AI Recommended")
        setting_id = export_data.get("setting_id", "AI_RECOMMENDED")
        bs_config = {"from": "User", "name": profile_name}
        for key, val in export_data.items():
            if key in ("type", "name", "setting_id", "from", "instantiation", "compatible_printers"):
                continue
            bs_config[key] = str(val[0]) if isinstance(val, list) and len(val) > 0 else str(val)
        bs_config["print_settings_id"] = setting_id
        bs_user_id = "4038183907"
        bs_process_dir = os.path.join(os.environ.get("APPDATA", ""), "BambuStudio", "user", bs_user_id, "process")
        os.makedirs(bs_process_dir, exist_ok=True)
        with open(os.path.join(bs_process_dir, f"{profile_name}.json"), "w", encoding="utf-8") as f:
            json.dump(bs_config, f, indent=2, ensure_ascii=False)
        with open(os.path.join(bs_process_dir, f"{profile_name}.info"), "w", encoding="utf-8") as f:
            f.write(f"sync_info = \r\nuser_id = {bs_user_id}\r\nsetting_id = {setting_id}\r\nbase_id = AI_BASE\r\nupdated_time = 0\r\n")
    else:
        profile_name = "AI Recommended"
    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    display_name = stl_filename or "模型"
    bat_content = (
        f"@echo off\r\n"
        f"echo 正在 Bambu Studio 中打开: {display_name}\r\n"
        f"echo 已导入配置: {profile_name}\r\n"
        f"echo • 如果是 .3mf 文件，参数已嵌入，直接切片即可\r\n"
        f"echo • 在右侧「工艺」下拉菜单也可选择该配置\r\n"
        f'start "" "{BAMBU_STUDIO_PATH}" "{open_path}"\r\n'
        f"echo 完成\r\n"
        f"pause\r\n"
    )
    bat_path = os.path.join(desktop, "在BambuStudio中打开.bat")
    with open(bat_path, "w", encoding="utf-8") as f:
        f.write(bat_content)
    return JSONResponse({
        "bat_path": bat_path,
        "message": f"已就绪！{display_type}\n"
                   f"配置「{profile_name}」已导入 Bambu Studio\n"
                   f"打开后直接切片即可使用推荐参数",
    })


# i18n API
I18N_DIR = BASE_DIR / "static" / "i18n"


@app.get("/i18n/{lang}.json")
async def i18n(lang: str = "zh"):
    """返回指定语言的翻译 JSON。"""
    path = I18N_DIR / f"{lang}.json"
    if not path.exists():
        path = I18N_DIR / "zh.json"
    return JSONResponse(json.loads(path.read_text(encoding="utf-8")))