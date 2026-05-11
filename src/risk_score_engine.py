from __future__ import annotations
from typing import Dict, Any, Tuple, List


def score_risk(features: Dict[str, Any], scene: Dict[str, Any]) -> Dict[str, Any]:
    vegetation = float(features.get("vegetation_ratio", 0))
    water = float(features.get("water_ratio", 0))
    road_building = float(features.get("road_building_ratio", 0))
    edge = float(features.get("edge_density", 0))
    obj = float(features.get("object_complexity_index", 0))
    landing = float(features.get("emergency_landing_score", 0))
    texture = float(features.get("texture_complexity", 0))

    score = 0.0
    score += min(water / 0.35, 1) * 22
    score += min(road_building / 0.45, 1) * 20
    score += min(edge / 0.18, 1) * 18
    score += min(obj / 0.75, 1) * 16
    score += min(vegetation / 0.65, 1) * 10
    score += max(0, 1 - min(landing / 0.18, 1)) * 10
    score += min(texture / 0.8, 1) * 4

    text = " ".join(scene.get("risk_factors", []))
    api_bonus = 0
    if "建筑" in text or "城市" in text or "高楼" in text:
        api_bonus += 4
    if "水域" in text or "河" in text or "湖" in text or "海" in text:
        api_bonus += 4
    if "交通" in text or "道路" in text or "车辆" in text:
        api_bonus += 3
    if "迫降" in text or "开阔" in text:
        api_bonus += 3
    score = max(0, min(100, score + api_bonus))

    if score >= 75:
        level = "高风险"
    elif score >= 40:
        level = "中风险"
    else:
        level = "低风险"

    risk_sources = []
    if water > 0.18:
        risk_sources.append("水域占比较高，迫降和返航风险上升")
    if road_building > 0.32:
        risk_sources.append("道路/建筑比例较高，可能存在城市密集区或交通干扰")
    if edge > 0.12:
        risk_sources.append("边缘复杂度较高，可能存在障碍物、纹理或线状干扰")
    if obj > 0.55:
        risk_sources.append("目标复杂度指数较高，环境动态或结构干扰较多")
    if landing < 0.08:
        risk_sources.append("开阔迫降空间评分偏低")
    if vegetation > 0.55 and landing < 0.10:
        risk_sources.append("植被覆盖较高且开阔迫降空间不足，可能存在树冠遮挡")
    if not risk_sources:
        risk_sources.append("环境较开阔，未发现显著高风险来源")

    return {
        "risk_score": round(score, 2),
        "risk_level": level,
        "risk_sources": risk_sources,
    }
