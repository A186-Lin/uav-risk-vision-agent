from pathlib import Path
import os

import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

from generate_demo_images import main as generate_demo_images
from batch_analyzer import analyze_image, analyze_folder
from report_generator import generate_single_report

PROJECT_ROOT = Path(__file__).resolve().parents[1]
IMG_DIR = PROJECT_ROOT / "data" / "sample_images"
OUTPUT_DIR = PROJECT_ROOT / "outputs"
BATCH_FILE = OUTPUT_DIR / "risk_batch_results.csv"

st.set_page_config(page_title="UAV Risk Vision Agent", page_icon="🛩️", layout="wide")

st.markdown("""
<style>
.block-container {
    padding-top: 1.3rem;
    padding-bottom: 2.4rem;
    max-width: 1480px;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #f8fafc 0%, #eef2ff 100%);
}
.hero-card {
    border: 1px solid #dbeafe;
    border-radius: 24px;
    padding: 28px 32px;
    background: radial-gradient(circle at 5% 0%, rgba(59,130,246,0.18), transparent 32%),
                linear-gradient(135deg, #ffffff 0%, #f8fbff 46%, #eef6ff 100%);
    box-shadow: 0 14px 42px rgba(15, 23, 42, 0.08);
    margin-bottom: 22px;
}
.hero-title {
    font-size: 2.45rem;
    font-weight: 850;
    letter-spacing: -0.045em;
    color: #111827;
    margin-bottom: 8px;
}
.hero-subtitle {
    font-size: 1.02rem;
    color: #475569;
    line-height: 1.8;
    max-width: 1020px;
}
.mode-pill {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    border-radius: 999px;
    padding: 8px 14px;
    font-size: 0.88rem;
    font-weight: 700;
    background: #eef2ff;
    color: #3730a3;
    border: 1px solid #c7d2fe;
    margin-top: 14px;
}
.metric-card {
    border: 1px solid #e5e7eb;
    border-radius: 20px;
    padding: 18px 18px;
    background: #ffffff;
    box-shadow: 0 8px 22px rgba(15, 23, 42, 0.055);
    height: 100%;
    min-height: 138px;
}
.metric-label {
    font-size: 0.86rem;
    color: #64748b;
    font-weight: 700;
    margin-bottom: 6px;
}
.metric-value {
    font-size: 1.75rem;
    font-weight: 850;
    color: #111827;
    letter-spacing: -0.03em;
}
.metric-help {
    font-size: 0.78rem;
    color: #94a3b8;
    margin-top: 4px;
    line-height: 1.7;
}
.risk-badge {
    border-radius: 999px;
    padding: 9px 18px;
    font-size: 1rem;
    font-weight: 850;
    display: inline-block;
    margin: 8px 0 12px 0;
}
.risk-high { background: #fee2e2; color: #991b1b; border: 1px solid #fecaca; }
.risk-mid { background: #fef3c7; color: #92400e; border: 1px solid #fde68a; }
.risk-low { background: #dcfce7; color: #166534; border: 1px solid #bbf7d0; }
.section-title {
    font-size: 1.28rem;
    font-weight: 850;
    color: #111827;
    letter-spacing: -0.02em;
    margin-bottom: 10px;
}
.muted {
    color: #64748b;
    font-size: 0.92rem;
    line-height: 1.8;
}
.source-item {
    border-left: 4px solid #ef4444;
    background: #fff7ed;
    padding: 10px 12px;
    border-radius: 12px;
    margin-bottom: 8px;
    color: #7c2d12;
}
.action-item {
    border-left: 4px solid #2563eb;
    background: #eff6ff;
    padding: 10px 12px;
    border-radius: 12px;
    margin-bottom: 8px;
    color: #1e3a8a;
}
.water-check {
    border-left: 4px solid #0ea5e9;
    background: #f0f9ff;
    padding: 11px 13px;
    border-radius: 12px;
    margin-top: 10px;
    color: #075985;
    line-height: 1.7;
}
.small-code {
    background: #f1f5f9;
    border: 1px solid #e2e8f0;
    color: #334155;
    padding: 10px 12px;
    border-radius: 12px;
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 0.9rem;
}
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    border-bottom: 1px solid #e5e7eb;
}
.stTabs [data-baseweb="tab"] {
    height: 46px;
    border-radius: 12px 12px 0 0;
    padding: 8px 15px;
    font-weight: 700;
}
.stTabs [aria-selected="true"] {
    color: #2563eb !important;
    background: #eff6ff !important;
}
img { border-radius: 18px; }
</style>
""", unsafe_allow_html=True)


def ensure_demo_images():
    if not any(IMG_DIR.glob("*.jpg")):
        generate_demo_images()


def get_api_enabled() -> bool:
    return os.getenv("USE_OPENAI_VISION", "0") == "1" and bool(os.getenv("OPENAI_API_KEY", "").strip())


def risk_badge_html(level: str) -> str:
    if level == "高风险":
        cls = "risk-badge risk-high"
    elif level == "中风险":
        cls = "risk-badge risk-mid"
    else:
        cls = "risk-badge risk-low"
    return f'<span class="{cls}">{level}</span>'


def metric_card(label: str, value: str, help_text: str = ""):
    st.markdown(f"""
<div class="metric-card">
  <div class="metric-label">{label}</div>
  <div class="metric-value">{value}</div>
  <div class="metric-help">{help_text}</div>
</div>
""", unsafe_allow_html=True)


def feature_bar(features: dict):
    labels = {
        "vegetation_ratio": "植被占比",
        "water_ratio": "疑似水域占比",
        "road_building_ratio": "道路/建筑占比",
        "edge_density": "边缘复杂度",
        "object_complexity_index": "目标复杂度指数",
        "emergency_landing_score": "迫降空间评分",
    }
    df = pd.DataFrame({
        "特征": [labels[k] for k in labels],
        "数值": [features.get(k, 0) for k in labels],
    })
    fig = px.bar(df, x="特征", y="数值", text="数值", title="图像风险特征贡献")
    fig.update_traces(texttemplate="%{text:.3f}", textposition="outside")
    fig.update_yaxes(range=[0, max(1, df["数值"].max() * 1.2)], title="标准化数值")
    fig.update_xaxes(title="")
    fig.update_layout(height=430, margin=dict(l=20, r=20, t=60, b=40), showlegend=False)
    st.plotly_chart(fig, use_container_width=True)


def radar(features: dict):
    names = ["植被占比", "疑似水域", "道路建筑", "边缘复杂", "目标复杂", "迫降空间不足"]
    vals = [
        features.get("vegetation_ratio", 0),
        features.get("water_ratio", 0),
        features.get("road_building_ratio", 0),
        min(features.get("edge_density", 0) / 0.2, 1),
        features.get("object_complexity_index", 0),
        1 - min(features.get("emergency_landing_score", 0), 1),
    ]
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(r=vals + [vals[0]], theta=names + [names[0]], fill="toself", name="风险画像"))
    fig.update_layout(
        title="单图风险画像雷达图",
        polar=dict(radialaxis=dict(visible=True, range=[0, 1])),
        showlegend=False,
        height=430,
        margin=dict(l=20, r=20, t=60, b=40),
    )
    st.plotly_chart(fig, use_container_width=True)


def render_hero(api_enabled: bool):
    mode_text = "已启用多模态 API" if api_enabled else "本地视觉特征模式"
    mode_icon = "🧠" if api_enabled else "🧩"
    st.markdown(f"""
<div class="hero-card">
  <div class="hero-title">无人机巡检环境风险识别与多模态 AI Agent</div>
  <div class="hero-subtitle">
    面向低空巡检、城市治理、河道/道路/山地区域监测场景，系统对无人机巡检图像进行视觉特征提取、
    风险评分、场景理解和巡检建议生成。支持本地可复现模式，也支持接入多模态 API 形成更强的 AI 场景分析能力。
  </div>
  <div class="mode-pill">{mode_icon} 当前运行模式：{mode_text}</div>
</div>
""", unsafe_allow_html=True)


def render_sidebar(api_enabled: bool):
    st.sidebar.markdown("## 🛩️ UAV Risk Agent")
    st.sidebar.markdown('<div class="muted">真实航拍图更适合展示；示例图用于 GitHub 复现。</div>', unsafe_allow_html=True)
    st.sidebar.divider()
    st.sidebar.markdown("### 运行状态")
    if api_enabled:
        st.sidebar.success("多模态 API：已启用")
    else:
        st.sidebar.info("多模态 API：未启用，本地模式运行")
    st.sidebar.markdown("### 项目能力")
    st.sidebar.markdown("- 单图风险识别\n- 批量巡检评估\n- 风险特征可视化\n- RAG 巡检建议\n- Markdown 报告下载")
    st.sidebar.markdown("### 本地端口")
    st.sidebar.code("http://localhost:8502")


def render_water_judgement(scene: dict):
    water_present = scene.get("water_present", None)
    water_reason = scene.get("water_reason", "")
    if water_present is True:
        st.markdown(
            f'<div class="water-check">💧 API 水域复核：检测到明确水域。{water_reason}</div>',
            unsafe_allow_html=True,
        )
    elif water_present is False:
        st.markdown(
            f'<div class="water-check">✅ API 水域复核：未检测到明确水域。{water_reason} 本地“疑似水域占比”不直接计入水域风险。</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<div class="water-check">ℹ️ API 未返回明确水域判断。本地“疑似水域占比”仅代表颜色特征估计，需要结合图像内容复核。</div>',
            unsafe_allow_html=True,
        )


def render_single_image_page():
    st.markdown('<div class="section-title">单图 AI 风险识别</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="muted">上传真实无人机巡检图，或选择项目示例图。系统会输出风险等级、风险分数、风险来源与巡检建议。</div>',
        unsafe_allow_html=True,
    )

    left_control, right_hint = st.columns([1.2, 1])
    with left_control:
        input_mode = st.radio("选择输入方式", ["使用项目示例图片", "上传自己的图片"], horizontal=True)
    with right_hint:
        st.info("真实航拍图更适合展示；示例图用于 GitHub 复现。", icon="ℹ️")

    source = None
    image_name = ""

    if input_mode == "上传自己的图片":
        uploaded = st.file_uploader("上传无人机巡检图片", type=["jpg", "jpeg", "png"])
        if uploaded is not None:
            source = uploaded.getvalue()
            image_name = uploaded.name
    else:
        samples = sorted(list(IMG_DIR.glob("*.jpg")) + list(IMG_DIR.glob("*.png")))
        selected = st.selectbox("选择示例图片", samples, format_func=lambda p: p.name)
        if selected:
            source = selected
            image_name = selected.name

    if source is None:
        st.warning("请选择示例图片或上传一张图片。")
        return

    with st.spinner("正在分析图片，请稍等..."):
        item = analyze_image(source, image_name)

    features = item["features"]
    scene = item["scene"]
    result = item["result"]

    img_col, result_col = st.columns([1.02, 1.38], gap="large")

    with img_col:
        st.image(source, caption=f"当前图片：{image_name}", use_container_width=True)

    with result_col:
        st.markdown("### 识别结果")
        st.markdown(risk_badge_html(result["risk_level"]), unsafe_allow_html=True)

        row1 = st.columns(3)
        with row1[0]:
            metric_card("综合风险分数", f"{result['risk_score']}", "0-100，越高风险越大")
        with row1[1]:
            metric_card("疑似水域占比", f"{features['water_ratio'] * 100:.2f}%", "由颜色特征估计，需结合 API 场景理解复核")
        with row1[2]:
            metric_card("道路/建筑占比", f"{features['road_building_ratio'] * 100:.2f}%", "道路、桥梁、建筑密集度")

        row2 = st.columns(3)
        with row2[0]:
            metric_card("边缘复杂度", f"{features['edge_density']:.3f}", "边界、纹理和遮挡复杂度")
        with row2[1]:
            metric_card("目标复杂度指数", f"{features['object_complexity_index']:.3f}", "小目标与纹理干扰强弱")
        with row2[2]:
            metric_card("迫降空间评分", f"{features['emergency_landing_score']:.3f}", "越低代表迫降条件越差")

        st.markdown("### 场景理解")
        st.markdown(f'<div class="muted">{scene.get("scene_summary", "暂无总结")}</div>', unsafe_allow_html=True)
        render_water_judgement(scene)

        if scene.get("api_used"):
            st.success(f"API 调用成功：{scene.get('api_model', '未知模型')}")
        elif scene.get("api_error"):
            st.error(f"API 调用失败：{scene.get('api_error')}")
        else:
            st.caption("本地特征模式：结果由视觉特征和风险评分规则生成，未调用外部 API。")

    chart_col, radar_col = st.columns(2, gap="large")
    with chart_col:
        feature_bar(features)
    with radar_col:
        radar(features)

    advice_col, report_col = st.columns([1.1, 0.9], gap="large")
    with advice_col:
        st.markdown("### 主要风险来源")
        for item_text in result.get("risk_sources", []):
            st.markdown(f'<div class="source-item">• {item_text}</div>', unsafe_allow_html=True)

        st.markdown("### Agent 巡检建议")
        for action in scene.get("recommended_actions", []):
            st.markdown(f'<div class="action-item">• {action}</div>', unsafe_allow_html=True)

    with report_col:
        st.markdown("### 报告导出")
        st.markdown(
            '<div class="muted">系统会把当前图片、视觉特征、风险等级、风险来源和巡检建议整理成 Markdown 报告。</div>',
            unsafe_allow_html=True,
        )
        report = generate_single_report(image_name, features, scene, result)
        st.download_button(
            "下载本图风险报告 Markdown",
            report,
            file_name=f"{Path(image_name).stem}_risk_report.md",
            mime="text/markdown",
            use_container_width=True,
        )


def render_batch_page():
    st.markdown('<div class="section-title">批量巡检评估</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="muted">对 sample_images 文件夹内的巡检图像进行批量评估，生成风险分数、风险等级和关键特征表。</div>',
        unsafe_allow_html=True,
    )

    col_a, col_b = st.columns([0.65, 0.35])
    with col_a:
        if st.button("开始分析 sample_images 文件夹", use_container_width=True):
            df = analyze_folder(IMG_DIR)
            df.to_csv(BATCH_FILE, index=False, encoding="utf-8-sig")
            st.success("批量分析完成。")
    with col_b:
        if BATCH_FILE.exists():
            csv_data = pd.read_csv(BATCH_FILE).to_csv(index=False, encoding="utf-8-sig")
        else:
            csv_data = ""
        st.download_button("下载结果 CSV", csv_data, "risk_batch_results.csv", "text/csv", use_container_width=True)

    if BATCH_FILE.exists():
        df = pd.read_csv(BATCH_FILE)
    else:
        df = analyze_folder(IMG_DIR)
        df.to_csv(BATCH_FILE, index=False, encoding="utf-8-sig")

    st.dataframe(df, use_container_width=True, height=420)


def render_dashboard_page():
    st.markdown('<div class="section-title">风险数据看板</div>', unsafe_allow_html=True)

    if BATCH_FILE.exists():
        df = pd.read_csv(BATCH_FILE)
    else:
        df = analyze_folder(IMG_DIR)
        df.to_csv(BATCH_FILE, index=False, encoding="utf-8-sig")

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("图片数量", len(df))
    k2.metric("平均风险分", f"{df['risk_score'].mean():.1f}")
    k3.metric("高风险数量", int((df["risk_level"] == "高风险").sum()))
    k4.metric("API 记录数", int(df.get("api_used", pd.Series([False] * len(df))).sum()))

    left, right = st.columns(2, gap="large")
    with left:
        counts = df["risk_level"].value_counts().reset_index()
        counts.columns = ["风险等级", "数量"]
        fig_pie = px.pie(counts, names="风险等级", values="数量", title="风险等级分布", hole=0.45)
        fig_pie.update_layout(height=430, margin=dict(l=20, r=20, t=60, b=20))
        st.plotly_chart(fig_pie, use_container_width=True)

    with right:
        fig_rank = px.bar(
            df.sort_values("risk_score", ascending=False),
            x="image_name",
            y="risk_score",
            color="risk_level",
            title="图片风险分数排行",
        )
        fig_rank.update_layout(height=430, margin=dict(l=20, r=20, t=60, b=40))
        st.plotly_chart(fig_rank, use_container_width=True)

    numeric_cols = [
        "vegetation_ratio",
        "water_ratio",
        "road_building_ratio",
        "edge_density",
        "object_complexity_index",
        "emergency_landing_score",
        "risk_score",
    ]

    corr = df[numeric_cols].corr(numeric_only=True)
    fig_corr = px.imshow(corr, text_auto=True, title="特征相关性热力图")
    fig_corr.update_layout(height=520, margin=dict(l=20, r=20, t=60, b=40))
    st.plotly_chart(fig_corr, use_container_width=True)


def render_api_page():
    st.markdown('<div class="section-title">模型与 API 说明</div>', unsafe_allow_html=True)

    st.markdown("""
### 系统运行模式

本项目支持本地视觉特征模式和多模态 API 模式。

**本地视觉特征模式** 使用 OpenCV/Pillow 提取植被、疑似水域、道路/建筑、边缘复杂度、目标复杂度和迫降空间等特征，再由风险评分引擎输出风险等级。

**多模态 API 模式** 会调用视觉大模型进行场景理解，再与本地特征融合。例如，当道路、高架桥、楼顶和阴影被误判为疑似水域时，API 会二次判断图中是否真的存在明确水域。

### 启用 API 的配置方式

在项目根目录创建 `.env` 文件，写入：

```env
USE_OPENAI_VISION=1
OPENAI_API_KEY=你的_API_KEY
OPENAI_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
OPENAI_VISION_MODEL=qwen3-vl-235b-a22b-thinking
```

注意：`.env` 不要上传到 GitHub。
""")


api_enabled = get_api_enabled()
ensure_demo_images()
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

render_sidebar(api_enabled)
render_hero(api_enabled)

tab1, tab2, tab3, tab4 = st.tabs(["单图 AI 风险识别", "批量巡检评估", "风险数据看板", "模型与 API 说明"])

with tab1:
    render_single_image_page()

with tab2:
    render_batch_page()

with tab3:
    render_dashboard_page()

with tab4:
    render_api_page()
