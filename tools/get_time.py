from datetime import datetime
from pydantic import Field

class GetTime:
    # def __init__(self):
    #     pass
    def run(self, input: str):
        
        now = datetime.now()
        current_time = now.strftime("%Y/%m/%d %H:%M:%S")
        return f"当前时间：{current_time}"

get_time = GetTime()