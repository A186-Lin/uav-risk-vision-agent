from typing import Dict, Any, List
from rag_knowledge_agent import retrieve_knowledge


def generate_single_report(image_name: str, features: Dict[str, Any], scene: Dict[str, Any], result: Dict[str, Any]) -> str:
    docs = retrieve_knowledge(result.get("risk_sources", []))
    lines = []
    lines.append("# 无人机巡检图像环境风险报告")
    lines.append("")
    lines.append(f"- 图片名称：{image_name}")
    lines.append(f"- 风险等级：{result['risk_level']}")
    lines.append(f"- 综合风险分数：{result['risk_score']}")
    lines.append(f"- API 是否启用：{'是' if scene.get('api_used') else '否，本地特征模式'}")
    lines.append("")
    lines.append("## 一、场景理解")
    lines.append(scene.get("scene_summary", "暂无场景总结。"))
    lines.append("")
    lines.append("## 二、主要风险来源")
    for item in result.get("risk_sources", []):
        lines.append(f"- {item}")
    lines.append("")
    lines.append("## 三、巡检建议")
    for item in scene.get("recommended_actions", []):
        lines.append(f"- {item}")
    lines.append("")
    lines.append("## 四、知识库依据")
    if docs:
        for doc in docs:
            title = doc["content"].splitlines()[0].replace("#", "").strip()
            excerpt = " ".join(doc["content"].splitlines()[1:4]).strip()
            lines.append(f"### {title}")
            lines.append(excerpt)
            lines.append("")
    else:
        lines.append("未检索到显著相关知识条目。")
    return "\n".join(lines)
