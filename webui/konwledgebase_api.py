import json
import os

import requests
import gradio as gr

base_url = "http://127.0.0.1:6605"

def create_kb(kb_name, kb_info):
    # 定义API的URL
    url = base_url + "/kb/create"
    # 定义请求数据
    data = {
        "kb_name": kb_name,
        "kb_info": kb_info
    }
    # 发送POST请求
    try:
        response = requests.post(url, json=data)
        print("==========================create kb response:", response)
        print("原始响应内容:", response.text)  # 新增调试代码
        # 检查响应状态码
        if response.status_code == 200:
           
            return gr.update(value="知识库创建成功！", visible=True), gr.update(value=""), gr.update(value="")
        else:
            return gr.update(value=f"知识库创建失败：{response.json().get('detail', '')}", visible=True), gr.update(value=""), gr.update(
                value="")
    except Exception as e:
        return gr.update(value=f"请求失败：{e}", visible=True), gr.update(value=""), gr.update(value="")




def delete_kb(kb_name):
    # 定义API的URL
    url = base_url + "/kb/delete"
    # 发送POST请求
    try:
        response = requests.delete(url, params={"kb_name": kb_name})
        print("==========================delete kb response:", response)
        print("==========================delete kb response.json:", response.json())
        # 检查响应状态码
        if response.status_code == 200:
            return gr.update(value="知识库删除成功！", visible=True), gr.update(value="")
        else:
            return gr.update(value=f"删除失败：{response.json().get('detail', '')}", visible=True), gr.update(value="")
    except Exception as e:
        return gr.update(value=f"请求失败：{e}", visible=True), gr.update(value="")


def list_kbs():
    # 定义API的URL
    list_kbs_url = base_url + "/kb/list"  # 请确保端口和路径正确
    # 发送GET请求
    response = requests.get(list_kbs_url)
    # 检查响应状态码并打印结果
    if response.status_code == 200:
        print("========================== list kbs response:", response)
        kb_list = response.json()  # 解析JSON格式的知识库列表        
        print("========================", response)
        print("========================", kb_list)
        return gr.update(choices=kb_list, value=kb_list[0] if kb_list else None )
    else:
        return gr.update(choices=[])


# select_files = []
# def update(file):
#     if file:
#         for f in file:
#             if f not in select_files:
#                 select_files.append(f)
#     return gr.update(value=select_files, visible=True), gr.update(value=[])
# 全局文件列表
select_files = []
def update(file):
    if file:
        # 将新选中的文件添加到列表中
        for f in file:
            if f not in select_files:
                select_files.append(f)
        return gr.update(value=select_files, visible=True), gr.update(value=[])


def update_docs(kb_name, file_upload, chunk_size, chunk_overlap):
    update_docs_url = base_url + "/kb/upload_docs"
    files = [('files', open(file_path, 'rb')) for file_path in file_upload if os.path.getsize(file_path) > 0]
    if not files:
        return gr.update(value="上传文件内容为空", visible=True), gr.update(value=[], visible=False)
    
    data = {
        'kb_name': kb_name,
        'chunk_size': chunk_size,
        'chunk_overlap':chunk_overlap
    }

    global select_files
    select_files = []

    try:
        response = requests.post(update_docs_url, files=files, data=data)

        if response.status_code == 200:
            return gr.update(value="文件上传成功", visible=True), gr.update(value=[], visible=False)
        else:
            return gr.update(value=f"文件上传失败，状态码：{response.status_code}，错误信息：{response.json().get('detail', '')}", 
                             visible=True), gr.update(value=[], visible=False)
    
    except Exception as e:
        return gr.update(value=f"请求失败，{e}", visible=True), gr.update(value=[], visible=False)
