# UAV Risk Vision Agent

无人机巡检环境风险识别与多模态 AI Agent。

本项目面向低空巡检场景中的环境风险评估问题，支持上传无人机巡检图像，系统会提取植被、水域、道路/建筑、边缘复杂度、目标复杂度、应急迫降空间等特征，并可选调用多模态大模型 API 进行场景理解，最终输出低/中/高风险等级、风险来源解释和巡检建议。

## 项目亮点

- 支持单图风险识别和批量图片评估
- 本地 OpenCV/Pillow 视觉特征提取，无 API 也能跑
- 可选接入多模态大模型 API，生成更强的场景理解
- 风险评分引擎 + RAG 知识库巡检建议
- 风险雷达图、特征柱状图、等级分布图和批量结果表
- 适合 GitHub 展示和简历项目

## 技术栈

Python / Streamlit / OpenCV / Pillow / NumPy / Pandas / Plotly / OpenAI API / RAG

## 快速运行

```bash
python -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
python src/generate_demo_images.py
python src/run_pipeline.py
python -m streamlit run src/app.py --server.port 8502
```

打开：

```text
http://localhost:8502
```

## API 配置

复制 `.env.example` 为 `.env`：

```text
OPENAI_API_KEY=你的_API_Key
OPENAI_VISION_MODEL=gpt-4o-mini
USE_OPENAI_VISION=1
```

注意：`.env` 已加入 `.gitignore`，不要上传 API Key。

## 核心流程

```text
无人机巡检图片
  ↓
本地视觉特征提取：植被/水域/道路建筑/边缘复杂度/目标复杂度/迫降空间
  ↓
可选多模态 API 场景理解：建筑密集、交通干扰、临水风险、障碍物遮挡
  ↓
风险评分引擎：输出风险分数和低/中/高等级
  ↓
RAG 知识库：生成巡检建议
  ↓
Streamlit 看板：单图分析、批量分析、报告下载
```

## 简历表述参考

基于 Streamlit、OpenCV 与多模态大模型 API 开发无人机巡检环境风险识别 Agent。系统支持图像上传、视觉特征提取、API 场景理解、风险评分、RAG 巡检建议和批量评估，可识别建筑密集、临水、道路交通干扰、边缘复杂度高、迫降空间不足等环境风险。
