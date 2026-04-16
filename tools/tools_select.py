from langchain.agents import Tool

from tools.web_search import web_search
from tools.weather_check import weather_check
from tools.get_time import get_time
from tools.knowledge_search import knowledge_search
from tools.code_interpreter import code_interpreter

tools = [
    Tool(
        name="web_search",
        func=web_search.run,
        description="用于联网搜索实时信息、最新新闻、百科知识、公开数据等"
    ),
    Tool(
        name="weather_check",
        func=weather_check.run,
        description="检查指定地点的天气情况"
    ),
    Tool(
        name="get_time",
        func=get_time.run,
        description="用于获取当前系统时间、日期、星期等时间信息，无需输入参数，直接调用"
    ),
    Tool(
        name="knowledge_search",
        func=knowledge_search.run,
        description="搜索本地知识库，获取与特定主题相关的内容。此工具的输入应是一个由 ',' 分隔的两个字符串，第一个字符串表示想要查询的知识库，'+' 第二个字符串表示想要查询查询的问题。例如，您想要在 '人工智能' 知识库查询关于 '人工智能学习方法'，输入应为：人工智能,人工智能学习方法。"
    ),
    Tool(
        name="code_interpreter",
        func=code_interpreter.run,
        description="一个Python shell。使用它来执行python代码。输入应该是一个有效的python代码字符串。在与开头引号相同的行开始编写代码。不要以换行开始你的代码。"
    )
]