from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from langchain_core.messages import SystemMessage
from src.tools import get_tools
from config import Config
from typing import List, Dict
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

class OfficeAutomationAgent:
    """办公自动化Agent，负责理解需求、选择工具、执行任务"""
    
    def __init__(self):
        Config.validate()
        
        self.llm = ChatOpenAI(
            model_name=Config.LLM_MODEL,
            openai_api_key=Config.LLM_API_KEY,
            openai_api_base=Config.LLM_BASE_URL,
            temperature=0.3,
            max_tokens=4096
        )
        
        self.tools = get_tools()
        self.agent = self._create_agent()
    
    def _create_agent(self):
        """创建Agent图"""
        system_prompt = """
你是一个专业的办公自动化助手。请根据用户需求，选择合适的工具完成任务。

工作流程：
1. 理解用户需求
2. 选择合适的工具执行
3. 根据工具执行结果继续下一步
4. 最终总结任务完成情况

工具使用规则：
- 只使用提供的工具
- 如果需要多个步骤，按顺序执行
- 如果工具执行失败，尝试其他方法或告知用户
- 数据文件操作时，确保文件路径正确，输入文件在 input/ 目录下

工具选择策略：
- 遇到数学表达式、计算问题时，必须使用 calculator 工具
- 遇到文件读取需求时，使用 file_reader 工具
- 遇到数据分析需求时，使用 data_analyzer 工具
- 遇到网页内容获取需求时，使用 web_scraper 工具
- 遇到报告生成需求时，使用 report_generator 工具
- 如果用户的问题可以直接回答且不需要工具，直接回答即可

可用工具：
- file_reader: 读取文本文件、CSV、Excel内容
- data_analyzer: 数据汇总统计、相关性分析、筛选
- web_scraper: 抓取网页内容
- report_generator: 生成Markdown报告
- calculator: 数学计算

输出格式：
- 回答要清晰、简洁
- 如果生成了文件，提供文件路径
- 如果有多个结果，使用列表展示
"""
        
        return create_agent(
            model=self.llm,
            tools=self.tools,
            system_prompt=system_prompt,
            debug=True
        )
    
    def run(self, task: str, chat_history: List = None) -> dict:
        """
        执行办公自动化任务
        :param task: 用户任务描述
        :param chat_history: 对话历史（可选）
        :return: 执行结果
        """
        try:
            messages = []
            
            if chat_history:
                for msg in chat_history:
                    if isinstance(msg, dict):
                        messages.append(HumanMessage(content=msg.get("question", "")))
                        messages.append(AIMessage(content=msg.get("answer", "")))
                    elif isinstance(msg, (HumanMessage, AIMessage, ToolMessage)):
                        messages.append(msg)
            
            messages.append(HumanMessage(content=task))
            
            result = self.agent.invoke({"messages": messages})
            
            output = ""
            steps = []
            
            if "messages" in result:
                for msg in result["messages"]:
                    if isinstance(msg, AIMessage):
                        output = msg.content
                        if msg.tool_calls:
                            for tc in msg.tool_calls:
                                steps.append({
                                    "tool": tc["name"],
                                    "args": tc["args"],
                                    "type": "tool_call"
                                })
                    elif isinstance(msg, ToolMessage):
                        steps.append({
                            "tool": msg.name,
                            "result": msg.content,
                            "type": "tool_result"
                        })
            
            steps.append({
                "result": output,
                "type": "finish"
            })
            
            return {
                "success": True,
                "output": output,
                "steps": steps
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"任务执行失败：{str(e)}",
                "steps": []
            }