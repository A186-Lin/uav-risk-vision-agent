from __future__ import annotations
from pathlib import Path
from typing import Union, BinaryIO, Dict, Any
import numpy as np
from PIL import Image, ImageStat

try:
    import cv2
except Exception:
    cv2 = None


def load_image_rgb(source: Union[str, Path, BinaryIO, bytes]) -> Image.Image:
    if isinstance(source, (str, Path)):
        img = Image.open(str(source)).convert("RGB")
    elif isinstance(source, bytes):
        import io
        img = Image.open(io.BytesIO(source)).convert("RGB")
    else:
        img = Image.open(source).convert("RGB")
    return img


def _normalize01(x: float, lo: float, hi: float) -> float:
    return float(np.clip((x - lo) / (hi - lo + 1e-9), 0, 1))


def extract_features(source: Union[str, Path, BinaryIO, bytes]) -> Dict[str, Any]:
    img = load_image_rgb(source)
    img.thumbnail((960, 960))
    arr = np.asarray(img).astype(np.uint8)
    h, w = arr.shape[:2]
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    # Simple semantic color proxies. They are not industrial object detection.
    vegetation_mask = (g > r * 1.08) & (g > b * 1.05) & (g > 65)
    water_mask = (b > r * 1.08) & (b > g * 1.03) & (b > 70)
    road_building_mask = (np.abs(r.astype(int) - g.astype(int)) < 25) & (np.abs(g.astype(int) - b.astype(int)) < 28) & (r > 70) & (r < 235)
    bright_open_mask = (r > 175) & (g > 175) & (b > 155)

    vegetation_ratio = vegetation_mask.mean()
    water_ratio = water_mask.mean()
    road_building_ratio = road_building_mask.mean()
    emergency_landing_score = bright_open_mask.mean()

    gray = np.asarray(img.convert("L"))
    if cv2 is not None:
        edges = cv2.Canny(gray, 80, 160)
        edge_density = (edges > 0).mean()
        # connected components on edges, capped and normalized as complexity proxy
        num_labels, labels, stats, _ = cv2.connectedComponentsWithStats((edges > 0).astype(np.uint8), 8)
        areas = stats[1:, cv2.CC_STAT_AREA] if len(stats) > 1 else []
        meaningful = [a for a in areas if 8 <= a <= 3000]
        object_complexity_index = min(len(meaningful), 120) / 120
    else:
        gy, gx = np.gradient(gray.astype(float))
        grad = np.sqrt(gx ** 2 + gy ** 2)
        edge_density = (grad > np.percentile(grad, 84)).mean()
        object_complexity_index = _normalize01(float(np.std(grad)), 15, 65)

    texture_complexity = _normalize01(float(np.std(gray)), 25, 75)
    brightness = float(np.mean(gray) / 255)
    color_diversity = float(np.mean(np.std(arr.astype(float), axis=2)) / 100)

    features = {
        "image_width": w,
        "image_height": h,
        "vegetation_ratio": round(float(vegetation_ratio), 4),
        "water_ratio": round(float(water_ratio), 4),
        "road_building_ratio": round(float(road_building_ratio), 4),
        "edge_density": round(float(edge_density), 4),
        "object_complexity_index": round(float(object_complexity_index), 4),
        "emergency_landing_score": round(float(emergency_landing_score), 4),
        "texture_complexity": round(float(texture_complexity), 4),
        "brightness": round(float(brightness), 4),
        "color_diversity": round(float(color_diversity), 4),
    }
    return features
