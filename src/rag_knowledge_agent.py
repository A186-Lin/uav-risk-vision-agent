from pathlib import Path
from typing import List, Dict

PROJECT_ROOT = Path(__file__).resolve().parents[1]
KB_DIR = PROJECT_ROOT / "docs" / "knowledge_base"


def retrieve_knowledge(risk_sources: List[str], top_k: int = 3) -> List[Dict[str, str]]:
    docs = []
    for path in KB_DIR.glob("*.md"):
        text = path.read_text(encoding="utf-8")
        score = 0
        for item in risk_sources:
            for token in ["水域", "建筑", "城市", "道路", "交通", "植被", "边缘", "障碍", "迫降"]:
                if token in item and token in text:
                    score += 2
        if score > 0:
            docs.append({"name": path.name, "content": text, "score": score})
    docs.sort(key=lambda x: x["score"], reverse=True)
    return docs[:top_k]
