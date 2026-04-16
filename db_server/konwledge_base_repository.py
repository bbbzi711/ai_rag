from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from db_server.base import KB

def add_kb_to_db(session: Session, kb_name: str, kb_info: str):
    try:
        # 查询是否存在相同名称的知识库，ilike代表不区分大小写的模糊匹配
        kb = session.query(KB).filter(KB.kb_name.ilike(kb_name)).first()

        if not kb:
            # 如果不存在，创建新的知识库实例
            kb = KB(kb_name=kb_name, kb_info=kb_info)
            session.add(kb)
            session.commit()
            result = f"KB '{kb_name}' created successfully."
        else:
            result = f"KB '{kb_name}' already exist."
    except IntegrityError as e:
        session.rollback()
        result = f"IntegrityError: {e}"
    except Exception as e:
        session.rollback()
        result = f"An error occurred: {e}"


def del_kb_from_db(session: Session, kb_name: str):
    try:
        # 查询是否存在指定名称的知识库
        kb_to_delete = session.query(KB).filter_by(kb_name=kb_name).first()

        if kb_to_delete:
            # 如果存在，删除知识库
            session.delete(kb_to_delete)
            session.commit()
            result = f"KB '{kb_name}' deleted successfully."
        else:
            result = f"KB '{kb_name}' does not exist."
    except IntegrityError as e:
        session.rollback()
        result = f"IntegrityError: {e}"
    except Exception as e:
        session.rollback()
        result = f"An error occurred: {e}"

def list_kb_from_db(session: Session):
    all_kbs = session.query(KB).all()
    # 将结果转换为列表
    kbs_list = [
        {
            "id": kb.id,
            "kb_name": kb.kb_name,
            "kb_info": kb.kb_info,
        }
        for kb in all_kbs
    ]
    return kbs_list
