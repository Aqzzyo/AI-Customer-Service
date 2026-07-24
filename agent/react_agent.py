import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from langchain.agents import create_agent
    from model.factory import chat_model
    from utils.prompt_loader import load_system_prompt
    from agent.tools.agent_tools import (
        query_knowledge_base,
        get_weather,
        get_user_location,
        get_user_id,
        get_current_month,
        query_user_record,
        fill_context_for_report
    )
    from agent.tools.middleware import (
        monitor_tool_call,
        log_before_model,
        report_prompt_switch
    )
    from utils.logger_handle import logger
except ImportError:
    from langchain.agents import create_agent
    from model.factory import chat_model
    from utils.prompt_loader import load_system_prompt
    from agent.tools.agent_tools import (
        query_knowledge_base,
        get_weather,
        get_user_location,
        get_user_id,
        get_current_month,
        query_user_record,
        fill_context_for_report
    )
    from agent.tools.middleware import (
        monitor_tool_call,
        log_before_model,
        report_prompt_switch
    )
    from utils.logger_handle import logger


class ReactAgent:
    def __init__(self):
        self.system_prompt = load_system_prompt()
        
        self.tools = [
            query_knowledge_base,
            get_weather,
            get_user_location,
            get_user_id,
            get_current_month,
            query_user_record,
            fill_context_for_report
        ]
        
        self.middleware = [
            monitor_tool_call,
            log_before_model,
            report_prompt_switch
        ]
        
        self.agent = create_agent(
            model=chat_model,
            tools=self.tools,
            system_prompt=self.system_prompt,
            middleware=self.middleware
        )
        
        logger.info("ReactAgent initialized successfully")
    
    def execute_stream(self, messages: list):
        input_dict = {
            "messages": messages
        }
        
        previous_content = ""
        for chunk in self.agent.stream(input_dict, stream_mode="values", context={"report":False}):
            latest_message = chunk["messages"][-1]
            if latest_message.content:
                current_content = latest_message.content.strip()
                delta = current_content[len(previous_content):]
                if delta:
                    yield delta
                    previous_content = current_content
    
    def execute(self, messages: list):
        input_dict = {
            "messages": messages
        }
        
        result = self.agent.invoke(input_dict)
        return result["messages"][-1].content


# if __name__ == '__main__':
#     agent = ReactAgent()
#
#     print("=== Testing ReactAgent ===")
#     query = "给我生成我的使用报告"
#
#     print(f"Query: {query}")
#     print("Response:")
#
#     messages = [{"role": "user", "content": query}]
#     for chunk in agent.execute_stream(messages):
#         print(chunk, end="",flush=True)