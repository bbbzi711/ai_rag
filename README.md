# AI RAG 智能助手

  一个基于检索增强生成（RAG）的智能对话助手，支持知识库问答、联网搜索、代码执行等能力。

  ## 功能特性

  - **对话助手** - 基于 ReAct Agent 模式，智能调度各类工具
  - **知识库问答** - 支持上传文档构建专属知识库，采用 FAISS + BM25 混合检索
  - **联网搜索** - 实时获取网络最新信息
  - **天气查询** - 查询任意地点天气
  - **代码执行** - 在线运行 Python 代码并返回结果（含图表）
  - **流式输出** - 支持实时流式响应

  ## 技术栈

  | 层级 | 技术 |
  |------|------|
  | 前端 | Gradio |
  | 后端 | FastAPI + Uvicorn |
  | AI 框架 | LangChain (ReAct Agent) |
  | 向量数据库 | FAISS |
  | 全文检索 | BM25 + Jieba 分词 |
  | 大模型 | 硅基流动 API (Qwen2.5) |
  | 代码执行 | CodeBox |

  ## 快速开始

  ### 1. 安装依赖

  ```bash
  pip install -r requirements.txt

  2. 配置

  编辑 configs/setting.py 中的 API 配置：

  api_key = "your-api-key"
  base_url = "https://api.siliconflow.cn/v1"
  chat_model_name = "Qwen/Qwen2.5-7B-Instruct"

  3. 启动服务

  # 终端 1: 启动后端 API
  python app_server.py

  # 终端 2: 启动前端界面
  python webui.py

  访问 http://127.0.0.1:7860 即可使用。

  项目结构

  .
  ├── app_server.py          # FastAPI 后端入口
  ├── webui.py               # Gradio 前端入口
  ├── chat/                  # 对话路由
  ├── knowledgebase_server/  # 知识库管理
  ├── tools/                 # Agent 工具集
  ├── configs/               # 配置
  ├── db_server/             # 数据库
  └── knowledgebases/        # 向量数据库

  知识库检索原理

  采用 FAISS 向量检索 + BM25 关键词检索 混合模式，通过 EnsembleRetriever 按 50%/50%
  权重融合结果，兼顾语义相似度和关键词匹配。
