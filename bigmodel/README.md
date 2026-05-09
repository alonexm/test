# Multi-LLM RAG Template

基于SiliconFlow API的多模型RAG问答系统。

## 功能特点

- 🤖 支持多个免费大模型（Qwen、DeepSeek、GLM等）
- 📄 文档处理（PDF、Word、TXT、Markdown）
- 🔍 向量检索（FAISS本地存储）
- 💬 Streamlit聊天界面
- ⚙️ 配置驱动设计

## 快速开始

```bash
# 安装依赖
uv sync

# 运行聊天界面
uv run python visual/app.py

# 测试功能
uv run python test_llm.py
```

## 配置

所有配置已内置到代码中，无需外部配置文件。如需修改API密钥或其他配置，请编辑 `tools/config_manager.py` 文件。
