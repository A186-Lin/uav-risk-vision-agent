from pathlib import Path
from typing import Dict, Any, List

import pandas as pd

from image_features import extract_features
from ai_vision_agent import analyze_scene_with_api
from risk_score_engine import score_risk


def _remove_water_risk_when_api_says_no_water(result: Dict[str, Any], scene: Dict[str, Any]) -> Dict[str, Any]:
    """
    如果 API 明确判断没有真实水域，就从主要风险来源里移除水域相关表述。
    这样可以避免本地 water_ratio 颜色误判导致“周边临水”等错误解释。
    """
    if scene.get("water_present") is not False:
        return result

    water_keywords = ["水域", "临水", "河流", "湖泊", "水库", "海面", "涉水"]

    new_result = dict(result)
    risk_sources = new_result.get("risk_sources", [])

    if isinstance(risk_sources, list):
        new_result["risk_sources"] = [
            item for item in risk_sources
            if not any(keyword in str(item) for keyword in water_keywords)
        ]

    return new_result


def analyze_image(source, image_name: str = "uploaded_image.jpg") -> Dict[str, Any]:
    features = extract_features(source)
    scene = analyze_scene_with_api(source, features)
    result = score_risk(features, scene)
    result = _remove_water_risk_when_api_says_no_water(result, scene)

    row = {"image_name": image_name, **features, **result}
    row["scene_summary"] = scene.get("scene_summary", "")
    row["api_used"] = bool(scene.get("api_used", False))
    row["api_model"] = scene.get("api_model", "")
    row["api_error"] = scene.get("api_error", "")
    row["water_present"] = scene.get("water_present", None)
    row["water_reason"] = scene.get("water_reason", "")
    row["risk_factors_text"] = "；".join(scene.get("risk_factors", []))
    row["recommendations_text"] = "；".join(scene.get("recommended_actions", []))

    return {"features": features, "scene": scene, "result": result, "row": row}


def analyze_folder(folder: Path) -> pd.DataFrame:
    rows: List[Dict[str, Any]] = []

    for path in sorted(folder.glob("*.jpg")) + sorted(folder.glob("*.png")) + sorted(folder.glob("*.jpeg")):
        item = analyze_image(path, path.name)
        rows.append(item["row"])

    return pd.DataFrame(rows)
