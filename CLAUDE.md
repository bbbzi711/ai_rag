# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

这是一个基于 RAG (Retrieval-Augmented Generation) 的 AI 聊天机器人项目，使用 LangChain 实现 ReAct Agent 模式，支持知识库检索、联网搜索、代码执行等功能。

## 架构

```
┌─────────────────┐     ┌─────────────────┐
│   Gradio UI     │────▶│   FastAPI       │
│   (webui.py)    │     │  (app_server)   │
│   Port: 7860    │     │   Port: 6605    │
└─────────────────┘     └────────┬────────┘
                                 │
                    ┌────────────┼────────────┐
                    │            │            │
              ┌─────▼─────┐ ┌────▼────┐ ┌─────▼─────┐
              │  Tools    │ │Knowledge │ │  Chat     │
              │ (LangChain│ │  Base    │ │  Agent    │
              │  Agent)   │ │(FAISS+BM)│ │           │
              └───────────┘ └──────────┘ └───────────┘
```

## 常用命令

### 启动后端服务
```bash
python app_server.py
```
后端服务运行在 http://127.0.0.1:6605

### 启动前端界面
```bash
python webui.py
```
前端界面运行在 http://127.0.0.1:7860

## 核心模块

### API 路由
- `chat/chat_routes.py` - `/chat/agent_chat` 聊天接口，ReAct Agent 驱动
- `knowledgebase_server/kb_routes.py` - `/kb/*` 知识库管理接口（创建、删除、上传、搜索）

### 工具集 (`tools/`)
- `knowledge_search.py` - 知识库检索工具，输入格式：`知识库名,查询问题`
- `web_search.py` - 联网搜索工具
- `weather_check.py` - 天气查询工具
- `get_time.py` - 获取当前时间
- `code_interpreter.py` - Python 代码执行器（基于 CodeBox）

### 知识库
- 存储路径: `./knowledgebases/` (FAISS 向量数据库)
- 文件存储: `./data/` (原始文档)
- 元数据: `./db_server/data/info.db` (SQLite)

### 配置
- `configs/setting.py` - LLM 模型配置（默认硅基流动 API）、向量模型路径、存储目录
- `configs/prompt.py` - ReAct Agent 提示词模板

## 知识库检索流程

知识库使用 FAISS + BM25 混合检索：
1. 用户上传文档 → `kb_routes.py:upload_docs`
2. 文档分割 → `RecursiveCharacterTextSplitter`
3. 向量化存储 → FAISS
4. 查询时 → EnsembleRetriever 结合 BM25 和 FAISS 结果

## 依赖

项目主要依赖：fastapi, uvicorn, gradio, langchain, langchain-openai, langchain-community, faiss, jieba, codeboxapi
