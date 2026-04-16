import os
import shutil
from typing import List
import jieba

from fastapi import HTTPException, APIRouter, Body, UploadFile, File, Form, FastAPI
from langchain.retrievers import EnsembleRetriever
from langchain_community.retrievers import BM25Retriever
from langchain.embeddings.base import Embeddings
from langchain_openai import OpenAIEmbeddings
from langchain_core.documents import Document
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter

from configs.setting import FILE_STORAGE_DIR, KB_DIR, api_key, base_url, embedding_model_path
from db_server.base import session
from db_server.konwledge_base_repository import add_kb_to_db, del_kb_from_db, list_kb_from_db
from knowledgebase_server.loader.loader import data_loader


kbapp = APIRouter(prefix="/kb",  tags=["kb mankb_informent"])

if not os.path.exists(KB_DIR):
    os.makedirs(KB_DIR)

class CustomEmbeddingModel(Embeddings):
    def __init__(self, model, model_name):
        self.model = model
        self.model_name = model_name
    
    def embed_documents(self, texts):
        return [self.model.client.create(model=self.model_name, input=text).data[0].embedding for text in texts]
    
    def embed_query(self, text):
        return self.model.client.create(model=self.model_name, input=text).data[0].embedding

embedding = OpenAIEmbeddings(
    api_key = api_key,
    base_url = base_url
)

embedding_model = CustomEmbeddingModel(embedding, embedding_model_path)


@kbapp.post("/create")
async def create_kb(
        kb_name: str = Body(..., description="知识库名"),  # Body是FastAPI 中的一个函数，用于从请求体中获取数据。... 表示这个参数是必需的
        kb_info: str = Body("", description="描述"),  # 函数的默认值是空字符串 ""，kb_info: 提供参数的描述信息，用于生成 API 文档。
):
    kb_path = os.path.join(KB_DIR, f"{kb_name}.faiss")

    if os.path.exists(kb_path):
        raise HTTPException(status_code=400, detail="知识库已经存在")
    
    doc = Document(page_content="csg is gay", metadata={})

    vector_store = FAISS.from_documents([doc], embedding_model, normalize_L2=True)
    ids = list(vector_store.docstore._dict.keys())
    vector_store.delete(ids)

    vector_store.save_local(kb_path)

    add_kb_to_db(session, kb_name, kb_info)

    return {"message": f"知识库'{kb_name}'创建成功！"}


@kbapp.delete("/delete")
async def delete_kb(kb_name: str):
    kb_path = os.path.join(KB_DIR, f"{kb_name}.faiss")
    kb_files_path = os.path.join(FILE_STORAGE_DIR, kb_name)
    if not os.path.exists(kb_path):
        raise HTTPException(status_code=400, detail="Database not found")
    shutil.rmtree(kb_path)

    if os.path.exists(kb_files_path):
        shutil.rmtree(kb_files_path)

    del_kb_from_db(session, kb_name)
    return {"message": f"Database '{kb_name}' deleted successfully"}


# 列出所有知识库的API
@kbapp.get("/list")
async def list_kbs():
    kb_list = list_kb_from_db(session)
    result = [kb['kb_name'] for kb in kb_list]
    return result


@kbapp.post("/upload_docs")
async def upload_docs(
    files: List[UploadFile] = File(...),
    kb_name: str = Form(..., description="知识库名称"),
    chunk_size: int = Form(128, description="知识库中单段文本最大长度"),
    chunk_overlap: int = Form(20, description="知识库中相邻文本重合长度"),
):
    kb_path = os.path.join(KB_DIR, f"{kb_name}.faiss") # KB_DIR = "./knowledgebases"
    kb_file_storage_path = os.path.join(FILE_STORAGE_DIR, kb_name) # FILE_STORAGE_DIR = "./data"

    if not os.path.exists(kb_path):
        raise HTTPException(status_code=404, detail="Database not found")

    # 检查知识库对应的文件存储文件夹是否存在，不存在则创建
    os.makedirs(kb_file_storage_path, exist_ok=True)
    updated_file = []
    for file in files:
        # 将文件保存到对应知识库的文件夹中
        file_path = os.path.join(kb_file_storage_path, file.filename)
        file_content = file.file.read()

        with open(file_path, "wb") as f:
            f.write(file_content)

        # 解析文本文件内容并分割成小块
        loader = data_loader().get_loader(file_path)
        # 将文档加载为一个文档对象列表
        docs = loader.load()
    

        text_splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap, separators=[
            "\n\n",
            "\n",
            " ",
            ".",
            ",",
            "?",
            "!",
            "。",
        ], )
        # 将文档分割为多个块
        chunks = text_splitter.split_documents(docs)

        vectorstore = FAISS.load_local(kb_path, embedding_model, allow_dangerous_deserialization=True)
        vectorstore.add_documents(chunks)

        vectorstore.save_local(kb_path)

        updated_file.append(file.filename)

    return {"message": f"File '{updated_file}' added to database '{kb_name}' successfully"}

@kbapp.post("/search_kb")
async def search_kb(
    kb_name: str = Body(..., description="知识库名称"), 
    query: str = Body(..., description="问题")
):
    kb_path = os.path.join(KB_DIR, f"{kb_name}.faiss")
    
    if not os.path.exists(kb_path):
        raise HTTPException(status_code=400, detail="知识库未找到存在")

    vector_store = FAISS.load_local(kb_path, embedding_model,
                                    allow_dangerous_deserialization=True)

    # 基于加载的向量存储库创建一个FAISS检索器。检索时返回的最近邻数量为 2
    faiss_retriever = vector_store.as_retriever(search_kwargs={"k": 2})

    docs = list(vector_store.docstore._dict.values())

    # 基于文档创建一个bm25检索器
    bm25_retriever = BM25Retriever.from_documents(
        docs,
        preprocess_func=jieba.lcut_for_search,  # 使用结巴分词的lcut_for_search 方法进行预处理，适合中文文本。
    )

    bm25_retriever.k = 2  # 设置BM25 检索器返回的文档数量
    # 创建一个集成检索器，结合BM25和FAISS检索器的结果。
    ensemble_retriever = EnsembleRetriever(
        retrievers=[bm25_retriever, faiss_retriever], weights=[0.5, 0.5]
    )

    # 使用集成检索器执行查询，获取相关的上下文。
    contexts = ensemble_retriever.invoke(query)

    # 将检索到的上下文格式化为一个字典，包含每个上下文的来源和内容。
    contexts = {
        "results": [{"source": context.metadata.get("source", ""), "page_contents": context.page_content} for context
                    in contexts]
    }

    return contexts
