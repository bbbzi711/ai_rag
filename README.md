# ai_rag · 中文知识库问答

> **项目已结项 · 2026-12-15**  
> 本仓库保留源码和复现说明，供学习参考。后续不再主动开发或跟进依赖更新。

这个项目用 FastAPI 和 Gradio 演示检索增强生成（RAG）。上传一份中文文档后，可以单独查看检索命中的原文，也可以通过聊天界面让 ReAct Agent 调用知识库工具回答问题。

## 从文档到答案

1. **导入文档**　[加载器](knowledgebase_server/loader/loader.py)支持 TXT、PDF、Markdown 和 CSV。上传接口默认按 128 个字符切分，相邻片段重叠 20 个字符。
2. **建立索引**　[知识库服务](knowledgebase_server/kb_routes.py)调用嵌入模型生成向量，保存到 FAISS。SQLite 单独保存知识库名称和说明。
3. **混合检索**　FAISS 按语义召回，BM25 用结巴分词匹配关键词。两路各取 2 个候选，按相同权重融合排名，返回来源和原文片段。
4. **生成回答**　[对话服务](chat/chat_routes.py)将知识库检索与其他工具交给 Agent 调用，并向前端流式返回结果。

## 本地复现

仓库没有保留原始环境的完整依赖清单和版本锁。以下是复现线索，具体版本需要按源码使用的接口搭配，尤其是 LangChain 的 `AgentExecutor`、`create_react_agent` 和 `EnsembleRetriever`。

- **界面与服务**　Gradio、FastAPI、Uvicorn、python-multipart、Requests、SQLAlchemy。
- **检索与模型**　LangChain、langchain-community、langchain-openai、langchain-text-splitters、faiss-cpu、rank-bm25、jieba。
- **文档与工具**　按格式准备 pypdf、unstructured、PyMuPDF 和 python-docx。对话模块还会导入 codeboxapi。

在独立的本地副本中配置 [模型地址、密钥和模型名称](configs/setting.py)，不要把真实凭据提交到版本库。联网搜索另从环境变量 `SERPAPI_API_KEY` 读取密钥。天气查询有独立的服务配置。

从仓库根目录启动后端。首次运行前先建立 SQLite 数据目录。

```bash
python -c "from pathlib import Path; Path('db_server/data').mkdir(parents=True, exist_ok=True)"
python app_server.py
```

在另一个终端进入同一目录和 Python 环境，启动界面。

```bash
python webui.py
```

后端默认监听 `127.0.0.1:6605`。按 Gradio 打印的本地地址打开界面，创建知识库，上传一份测试文档，再询问文档中的具体事实。

## 单独验证检索

打开 [本地 API 文档](http://127.0.0.1:6605/docs)，调用 `POST /kb/search_kb`。例如，向名为 `demo` 的知识库上传包含「青石镇的集市每周三开放」的文本后，提交以下请求。

```json
{
  "kb_name": "demo",
  "query": "青石镇什么时候赶集？"
}
```

检查 `results` 中的 `source` 和 `page_contents` 是否指向上传的文件和对应原文。这样可以把检索效果与模型生成的回答分开检查。

## 使用边界

- 当前实现每次查询都会从文档重建 BM25 检索器，适合小规模实验。
- 文档片段和问题可能发送到外部模型服务。请使用非敏感测试资料。
- 项目包含本地代码执行工具。仅在隔离环境中处理可信输入，勿对公网开放，也不要加载来源不明的索引。
