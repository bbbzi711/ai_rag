from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from chat.chat_routes import chatbot_app  # 从chatbot_fastapi文件模块中引入APIRouter对象chatbot_app
from knowledgebase_server.kb_routes import kbapp

app = FastAPI()
# 允许跨域请求
# 从grado服务中http://127.0.0.1:7860/ 访问fastapi服务http://127.0.0.1:6605/
app.add_middleware(  # 向FastAPI应用添加中间件
    CORSMiddleware,  # 指定添加的中间件是跨域资源共享中间件。
    allow_origins=["*"],  # 允许所有来源的客户端访问服务器。这里的"*"表示任何域名都可以访问该服务器。
    allow_credentials=True,  # 允许客户端发送凭证（如 cookies）
    allow_methods=["*"],  # 允许所有HTTP方法（如 GET、POST、PUT、DELETE 等）
    allow_headers=["*"],  # 允许所有自定义请求头
)

app.include_router(chatbot_app)
app.include_router(kbapp)
# 挂载静态文件目录。
# 第 "/media": 指定静态文件的挂载路径，客户端可以通过这个路径访问静态文件。例如，如果静态文件目录中有 image.jpg 文件，可以通过 http://<服务器地址>:<端口>/media/image.jpg 访问
# StaticFiles(directory=MEDIA_DIR): 创建一个静态文件处理实例，指定静态文件所在目录为 MEDIA_DIR 中存储的"/temp/medias"
# name="media": 给这个静态文件挂载点一个名称，方便在应用中引用。
# 创建static文件夹
# app.mount("/media", StaticFiles(directory=MEDIA_DIR), name="media")

# 程序主入口
if __name__ == "__main__":
    # 导入unicorn服务器的包
    import uvicorn

    # 运行服务器
    uvicorn.run("app_server:app", host="127.0.0.1", port=6605, log_level="info", reload=True)