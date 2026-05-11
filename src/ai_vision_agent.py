from __future__ import annotations

from pathlib import Path
from typing import Dict, Any, Union, BinaryIO
from io import BytesIO
import base64
import json
import os
import re

from PIL import Image

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass


def _read_image_bytes(source: Union[str, Path, bytes, BinaryIO]) -> bytes:
    if isinstance(source, (str, Path)):
        return Path(source).read_bytes()

    if isinstance(source, bytes):
        return source

    pos = source.tell() if hasattr(source, "tell") else None
    data = source.read()

    if pos is not None:
        source.seek(pos)

    return data


def _guess_mime_type(source: Union[str, Path, bytes, BinaryIO], data: bytes) -> str:
    if isinstance(source, (str, Path)):
        suffix = Path(source).suffix.lower()
        if suffix in [".jpg", ".jpeg"]:
            return "image/jpeg"
        if suffix == ".png":
            return "image/png"
        if suffix == ".webp":
            return "image/webp"

    if data.startswith(b"\xff\xd8"):
        return "image/jpeg"
    if data.startswith(b"\x89PNG"):
        return "image/png"
    if data.startswith(b"RIFF") and b"WEBP" in data[:20]:
        return "image/webp"

    return "image/jpeg"


def _image_to_data_url(source: Union[str, Path, bytes, BinaryIO]) -> str:
    """
    将图片转成 API 可读取的 data URL。
    API 调用前会自动压缩图片，减少复杂城市图、航拍大图导致的超时或响应不稳定。
    """
    data = _read_image_bytes(source)

    try:
        img = Image.open(BytesIO(data)).convert("RGB")
        img.thumbnail((1280, 1280))

        buffer = BytesIO()
        img.save(buffer, format="JPEG", quality=85, optimize=True)

        compressed_data = buffer.getvalue()
        image_b64 = base64.b64encode(compressed_data).decode("utf-8")
        return f"data:image/jpeg;base64,{image_b64}"

    except Exception:
        mime_type = _guess_mime_type(source, data)
        image_b64 = base64.b64encode(data).decode("utf-8")
        return f"data:{mime_type};base64,{image_b64}"


def _extract_json(text: str) -> Dict[str, Any]:
    text = text.strip()
    text = text.replace("```json", "").replace("```JSON", "").replace("```", "").strip()

    try:
        return json.loads(text)
    except Exception:
        pass

    match = re.search(r"\{.*\}", text, re.S)
    if match:
        return json.loads(match.group(0))

    raise ValueError(f"API response is not valid JSON: {text[:300]}")


def local_fallback_scene_analysis(features: Dict[str, Any]) -> Dict[str, Any]:
    factors = []

    if features.get("water_ratio", 0) > 0.18:
        factors.append("图像中存在较高比例的疑似水域颜色区域，需结合图像内容复核是否为真实河流、湖泊或水库")

    if features.get("road_building_ratio", 0) > 0.34:
        factors.append("道路/建筑占比较高，可能存在城市密集区、桥梁或交通干扰")

    if features.get("edge_density", 0) > 0.12:
        factors.append("边缘复杂度较高，可能存在建筑边界、山体纹理、树冠遮挡或线状障碍")

    if features.get("vegetation_ratio", 0) > 0.55 and features.get("emergency_landing_score", 0) < 0.10:
        factors.append("植被覆盖较高且开阔迫降空间不足，可能存在树冠遮挡和迫降困难")

    if features.get("emergency_landing_score", 0) < 0.08:
        factors.append("开阔迫降空间评分偏低，应急返航或迫降条件较差")

    if not factors:
        factors.append("未发现特别突出的环境风险因素")

    return {
        "api_used": False,
        "scene_type": "本地视觉特征分析",
        "scene_summary": "本结果由本地视觉特征和规则引擎生成，未调用外部多模态 API。",
        "water_present": None,
        "water_reason": "本地模式无法确认是否存在真实水域，water_ratio 仅表示疑似水域颜色区域。",
        "risk_factors": factors,
        "recommended_actions": [
            "结合实际风速、信号质量、飞行高度和任务航线进行复核",
            "优先选择开阔区域作为应急返航和迫降备选点",
            "高风险区域应降低飞行速度，并保持更大的障碍物安全距离",
            "临水、建筑密集或山地场景建议提前设置返航高度和失联保护策略",
        ],
        "confidence": 0.62,
    }


def analyze_scene_with_api(source: Union[str, Path, bytes, BinaryIO], features: Dict[str, Any]) -> Dict[str, Any]:
    use_api = os.getenv("USE_OPENAI_VISION", "0").strip() == "1"
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").strip()
    model = os.getenv("OPENAI_VISION_MODEL", "gpt-4o-mini").strip()

    if not use_api or not api_key:
        return local_fallback_scene_analysis(features)

    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key, base_url=base_url)
        image_data_url = _image_to_data_url(source)

        prompt = f"""
你是无人机巡检安全专家，请分析这张无人机巡检图像的环境风险。

你必须只返回 JSON，不要写 Markdown，不要写解释文字，不要用代码块包裹。

JSON 字段必须包含：
scene_type: 场景类型，简短中文，例如“城市密集区”“河道桥梁场景”“山地林区”“道路巡检场景”“农田空旷区”等
scene_summary: 50字以内中文总结
water_present: true 或 false，判断图中是否存在明确河流、湖泊、水库、海面等真实水域
water_reason: 简短说明为什么判断有或没有水域
risk_factors: 字符串数组，列出主要风险来源
recommended_actions: 字符串数组，列出巡检建议
confidence: 0到1之间的小数

判断重点：
1. 是否为城市密集区、河道水域、山地林区、道路桥梁、建筑工地、电力线路等巡检场景
2. 是否存在建筑密集、临水、道路交通、山体遮挡、植被遮挡、迫降空间不足等风险
3. 是否适合无人机低空巡检
4. 给出简洁、专业、可执行的巡检建议

重要注意：
本地视觉特征中的 water_ratio 只是颜色估计，可能把灰蓝色道路、楼顶、玻璃幕墙、阴影、沥青路面误判为水域。
你必须根据图像内容独立判断是否真的存在河流、湖泊、水库、海面等真实水域，不要盲目相信 water_ratio。
如果图中主要是道路、高架桥、建筑群，即使 water_ratio 较高，也不能直接判断为临水场景。
如果你判断没有明确水域，risk_factors 中不要写“水域占比高”“周边临水”等内容。

本地视觉特征供参考：
{json.dumps(features, ensure_ascii=False)}
"""

        completion = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": image_data_url}},
                    ],
                }
            ],
            temperature=0.2,
        )

        text = completion.choices[0].message.content or ""
        data = _extract_json(text)

        data["api_used"] = True
        data["api_model"] = model
        data["api_base_url"] = base_url

        data.setdefault("scene_type", "多模态图像分析")
        data.setdefault("scene_summary", "API 已完成图像场景理解，但未返回完整摘要。")
        data.setdefault("water_present", None)
        data.setdefault("water_reason", "API 未返回明确水域判断。")

        if "risk_factors" not in data or not isinstance(data["risk_factors"], list):
            data["risk_factors"] = ["API 未返回标准风险来源，建议结合本地特征复核。"]

        if "recommended_actions" not in data or not isinstance(data["recommended_actions"], list):
            data["recommended_actions"] = ["结合现场飞行高度、风速、信号质量和任务航线进行人工复核。"]

        data.setdefault("confidence", 0.75)

        return data

    except Exception as exc:
        fallback = local_fallback_scene_analysis(features)
        fallback["api_error"] = str(exc)
        fallback["scene_summary"] = "API 调用失败，当前结果已自动切换为本地视觉特征分析。"
        return fallback
