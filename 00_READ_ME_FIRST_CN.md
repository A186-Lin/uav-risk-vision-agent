# 先读我：项目二高级版怎么用

这是项目二的高级版：无人机巡检环境风险识别与多模态 AI Agent。

## 用 PyCharm 打开

打开整个文件夹：

```text
D:\drone_projects\uav-risk-vision-agent
```

## 不配置 API 也能运行

项目默认先用本地视觉特征和规则评分运行，适合你先复现。

```bash
python -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
python src/generate_demo_images.py
python src/run_pipeline.py
python -m streamlit run src/app.py --server.port 8502
```

浏览器打开：

```text
http://localhost:8502
```

## 配置 API 后更高级

复制 `.env.example` 为 `.env`，填入自己的 `OPENAI_API_KEY`，并把：

```text
USE_OPENAI_VISION=1
```

然后重新运行网页。API Key 不能发给别人，也不要上传 GitHub。

## 项目定位

项目二是图像/多模态项目：

```text
无人机巡检图片 → 本地视觉特征 → 可选多模态 API 场景理解 → 风险评分 → RAG 建议 → 可视化报告
```
