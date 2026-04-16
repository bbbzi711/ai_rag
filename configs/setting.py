
# 1. 知识库信息数据库的路径
SQLALCHEMY_DATABASE_URI = "./db_server/data/"


# 2. 知识库信息数据库的URI
SQLALCHEMY_DATABASE_URI = "sqlite:///./db_server/data/info.db"

# 3. 存储向量数据库的路径
KB_DIR = "./knowledgebases"

# 4. 存储的是上传知识库的文档
FILE_STORAGE_DIR = "./data"

# 5. 向量模型路径
embedding_model_path = "BAAI/bge-large-zh-v1.5"
# 大模型聊天相关配置
# 6. 大模型聊天中上传文件存储的路径
TEMP_FILE_STORAGE_DIR = "./temp/data"

# 7. 访问ChatOpenAI中使用
chat_model_name = "Qwen/Qwen2.5-7B-Instruct"
api_key = "your api key"
base_url = "https://api.siliconflow.cn/v1"

TIME_OUT = 60

MEDIA_DIR = "./temp/medias"