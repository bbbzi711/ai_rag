import json
import asyncio
import os
from ast import literal_eval
from fastapi import APIRouter, UploadFile, Form
from fastapi.responses import StreamingResponse
from tools.code_interpreter import code_interpreter
from tools.tools_select import tools
from typing import List, AsyncIterable
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain.agents import create_react_agent, AgentExecutor
from langchain.prompts import SystemMessagePromptTemplate, HumanMessagePromptTemplate
from configs.prompt import PROMPT_TEMPLATES
from configs.setting import chat_model_name, api_key, base_url, TIME_OUT, TEMP_FILE_STORAGE_DIR
from utils.callback import CustomAsyncIteratorCallbackHandler
from db_server.base import session
from db_server.konwledge_base_repository import list_kb_from_db
from utils.load_docs import get_file_content

# 初始化 FastAPI 应用
chatbot_app =  APIRouter(prefix="/chat", tags=["chat management"])


# 先将传入的文件存储对应用户下的目录中
# 查找当前用户目录下的所有文件，读取内容并返回字符串，包括文档路径和内容
def files_rag(files, uuid):
    # 定义存储路径
    kb_file_storage_path = os.path.join(TEMP_FILE_STORAGE_DIR, uuid)
    result = []
    # 确保存储目录存在
    os.makedirs(kb_file_storage_path, exist_ok=True)
    if files:
        for file in files:
            # 保存文件到指定路径
            file_path = os.path.join(kb_file_storage_path, file.filename)
            with open(file_path, "wb") as f:
                f.write(file.file.read())

    # 遍历目录中的所有文件并读取内容
    for filename in os.listdir(kb_file_storage_path):
        file_path = os.path.join(kb_file_storage_path, filename)
        if os.path.isfile(file_path):
            file_content = get_file_content(file_path)
            # 直接将路径和内容拼接到结果字符串
            result.append(f"document:{file_path}\ncontent:{file_content}\n")

    return "".join(result)


@chatbot_app.post("/agent_chat")
async def agent_chat(
        files: List[UploadFile] = None,
        query: str = Form(..., description="用户输入"),
        sys_prompt: str = Form("You are a helpful assistant.", description="系统提示"),
        history_len: int = Form(-1, description="保留历史消息的数量"),
        history: List[str] = Form([], description="历史对话"),
        temperature: float = Form(0.5, description="LLM采样温度"),
        max_tokens: int = Form(1024, description="LLM最大token配置"),
        session_id: str = Form(None, description="会话标识"),
):
    documents = files_rag(files, session_id)
    # 将字符串形式的 Python 数据结构（如 "{'key': 'value'}" 或 '[1, 2, 3]' 或 '42'）安全地转换为实际的 Python 数据类型（例如字典、列表、整数等）
    history = [literal_eval(item) for item in history]
    # 控制历史记录长度，保留指定数量的消息
    if history_len > 0:
        history = history[-2 * history_len:]

    # 在消息列表中加入历史消息
    histories = ""
    for msg in history:
        role = msg.get('role')
        content = msg.get('content')
        histories += f"{role}:{content}\n\n"


    async def agent_chat_iterator() -> AsyncIterable[str]:
        # 使用自己定义的回调处理函数
        callback = CustomAsyncIteratorCallbackHandler()
        callbacks = [callback]

        # 定义聊天模型
        chat_model = ChatOpenAI(
            model=chat_model_name,
            api_key=api_key,
            base_url=base_url,
            temperature=temperature,
            max_tokens=max_tokens,
            streaming=True,
            callbacks=callbacks
        )

        # 定义系统提示，用于设置行为规则
        system_prompt = SystemMessagePromptTemplate.from_template(
            sys_prompt
        )

        # 定义人类提示，用于用户输入
        human_prompt = HumanMessagePromptTemplate.from_template(
            PROMPT_TEMPLATES["agent"]
        )

        # 组装完整的 ChatPromptTemplate
        chat_prompt = ChatPromptTemplate.from_messages([system_prompt, human_prompt])

        # 创建代理
        agent = create_react_agent(chat_model, tools, chat_prompt, stop_sequence=["\nObserv"])
        agent_executor = AgentExecutor.from_agent_and_tools(
            agent=agent,
            tools=tools,
            verbose=True,
        )

        # 列出所有的知识库
        knowledgebases = list_kb_from_db(session)
        # 整理成字符串
        kbs = "".join([f"{kb['kb_name']} - {kb['kb_info']} \n" for kb in knowledgebases])
        code_interpreter.get_output_files, code_interpreter.get_output_codes = "", ""
        # 开启异步任务执行agent
        task = asyncio.create_task(
            # 创建一个新的异步任务
            agent_executor.acall(
                # 让 acall() 方法在事件循环中异步执行，而不会阻塞主线程。
                inputs={"input": query, "history": histories, "knowledgebases": kbs, "documents": documents}
            )
        )

        # 流式输出
        async for token in callback.aiter():
            response_data = {
                "answer": token,
            }
            yield json.dumps(response_data).encode('utf-8')

        await asyncio.wait_for(task, TIME_OUT)
        
        output_files, output_codes = code_interpreter.get_outputs()

        if output_files:  # 如果生成输出文件，返回的数据中会包含一个图片链接；如果没有文件，只返回代码执行的输出内容。
            yield json.dumps({"answer": f"\n\n{output_codes}\n\n![](http://localhost:6605/output_files)"}).encode(
                'utf-8')
        else:
            yield json.dumps({"answer": f"\n\n{output_codes}"}).encode('utf-8')

    # 返回 StreamingResponse，以流的形式发送数据
    return StreamingResponse(agent_chat_iterator(), media_type="application/json")


# api_key = 'sk-ubqviylvnraumemziuxjrteggpboxzmnbednjsmiqiwntkxn'
# base_url = 'https://api.siliconflow.cn/v1'
# aclient = AsyncOpenAI(api_key=api_key, base_url=base_url)

# # 初始化历史对话列表
# messages = []
# 定义路由，实现接口对接
# Body从请求体中提取数据
# @chatbot_app.post("/chat")
# async def chat(
#         query: str = Body(..., description="用户输入"),  # ...必须输入
#         sys_prompt: str = Body("You are a helpful assistant.", description="系统提示"),
#         history_len: int = Body(-1, description="保留历史消息的数量"),
#         history: List = Body([], description="历史对话"),
#         temperature: float = Body(0.7, description="LLM采样温度"),
#         top_p: float = Body(0.7, description="LLM采样概率"),
#         max_tokens: int = Body(100, description="LLM最大token数配置"),
# ):
#     global messages

#     # 控制历史记录长度	1，保留指定数量的消息，有用户和助手两个，所以乘以-2
#     if history_len > 0:
#         history = history[-2 * history_len:]

#     # 在消息列表中加入系统提示
#     messages.clear()
#     messages.append({"role": "system", "content": sys_prompt})

#     # 在消息列表中加入历史消息
#     messages.extend(history)

#     # 在消息列表中加入用户输入
#     messages.append({"role": "user", "content": query})
#     print(messages)
    
#     # 发送请求
#     response = await aclient.chat.completions.create(
#         model='Qwen/Qwen2.5-7B-Instruct',  # 使用的模型
#         messages=messages,
#         max_tokens=max_tokens,  # 返回文本的最大长度
#         temperature=temperature,  # 控制生成文本的随机性
#         top_p=top_p,
#         stream=True,  # 启用流式响应 
#     )
#      # 生成异步生成器，用于流式输出助手响应
#     async def generate_response():

#         # 逐步获取助手的响应内容并流式返回
#         async for chunk in response:
#             chunk_message = chunk.choices[0].delta.content
#             if chunk_message:
#                 yield chunk_message

#     # 返回 StreamingResponse，以流的形式发送数据
#     return StreamingResponse(generate_response(), media_type="text/plain")



# # 程序主入口。如果不写入口函数，需要使用uvicorn命令执行
# # 定义主函数可以使用python运行
# if __name__ == "__main__":
#     # 导入unicorn服务器的包
#     import uvicorn

#     # 运行服务器
#     uvicorn.run("fastapi_bot:app", host="127.0.0.1", port=6606, log_level="info", reload=True)