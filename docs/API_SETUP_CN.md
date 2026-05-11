# API 配置说明

本项目可以不配置 API 直接运行，此时使用本地视觉特征和规则评分。

如果你要启用多模态 API：

1. 复制 `.env.example`，改名为 `.env`
2. 在 `.env` 里面填写自己的 API Key
3. 设置：

```text
USE_OPENAI_VISION=1
```

4. 重启 Streamlit：

```bash
python -m streamlit run src/app.py --server.port 8502
```

注意：

- 不要把 API Key 发给别人。
- 不要把 `.env` 上传 GitHub。
- 调用 API 可能产生费用。
