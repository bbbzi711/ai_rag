import json
import requests


agent_url = "http://127.0.0.1:6605/chat/agent_chat"

def chat_with_agent(prompt, history, sys_prompt, history_len, temperature, top_p, max_tokens, stream, session_id):

    files = [['files', (open(file_path, 'rb'))] for file_path in prompt["files"]]
    if prompt["files"] != []:
        # 提取文件路径并拼接到 query 中
        query = f"{prompt['text']}\n" + "".join(prompt["files"][0])
    else:
        query = f"{prompt['text']}\n"
    # 构建请求数据
    data = {
        "query": query,
        "sys_prompt": sys_prompt,
        "history_len": history_len,
        "history": [str(h) for h in history],
        "temperature": temperature,
        "top_p": top_p,
        "max_tokens": max_tokens,
        "session_id": session_id,
    }

    # 发送请求到FastAPI 后端
    try:
        response = requests.post(agent_url, files=files, data=data, stream=True)
        if response.status_code == 200:
            chunks = ""
            if stream:
                # chunk_size=None 表示一次性读取完整块，decode_unicode=True 表示对内容进行unicode解码
                for chunk in response.iter_content(chunk_size=None, decode_unicode=True):
                    if chunk:
                        data = json.loads(chunk) # 将内容块解析为 JSON 格式的数据。
                        chunks += data.get('answer', '')
                        yield chunks
            else:
                for chunk in response.iter_content(chunk_size=None, decode_unicode=True):
                    data = json.loads(chunk)
                    chunks += data.get('answer', '')
                    yield chunks
        else:
            yield "请求失败，请检查后台服务器是否正常运行。"
    except Exception as e:
        yield f"发生错误: {e}"


# backend_url = "http://127.0.0.1:6605/chatbot/chat"
# def chat_with_backend(prompt, history, sys_prompt, history_len, temperature, top_p, max_tokens, stream):
#     # 更严谨地处理 history 元素
#     # history_no_metadata = []
#     # for h in history:
#     #     role = h.get("role")
#     #     if role:
#     #         content = h.get("content")
#     #         if content:
#     #             history_no_metadata.append({"role": role, "content": content})
#     # 正常history:["role": "kb", "content": "xxx"]
#     # gradio的history:["role": "kb", "metadata": {'title': None}, "content": "xxx"]
#     # print(history)  # 可以查看。需要去掉metadata的属性值
#     # history_no_metadata = [{"role": h.get("role"), "content": h.get("content")} for h in history]
#     # print(history_no_metadata)
#     # 构建请求的数据:
#     data = {
#         "query": prompt,
#         "sys_prompt": sys_prompt,
#         "history_len": history_len,
#         "history": history,
#         "temperature": temperature,
#         "top_p": top_p,
#         "max_tokens": max_tokens        
#     }
#     # 发送请求到 FastAPI 后端
#     response = requests.post(backend_url, json=data, stream=True)
#     if response.status_code == 200:
#         # 接收所有chunks的内容
#         chunks = ""
#         if stream:
#             for chunk in response.iter_content(chunk_size=None, decode_unicode=True):
#                 chunks += chunk
#                 yield chunks
#         else:
#             for chunk in response.iter_content(chunk_size=None, decode_unicode=True):
#                 chunks += chunk
#             yield chunks
