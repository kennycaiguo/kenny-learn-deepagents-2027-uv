from dotenv import load_dotenv
from langchain.agents.middleware import InterruptOnConfig
from langchain.agents.middleware.human_in_the_loop import Action
from langchain.tools import tool
from deepagents import create_deep_agent
from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

load_dotenv()

@tool
def remove_file(path:str) ->str: #模拟删除，不是真的删除
      """从文件系统中删除一个文件"""
      print("=================已删除==================",path)
      return f"Deleted {path}"

@tool
def fetch_file(path:str) ->str:
      """从文件系统中读取一个文件"""
      return f"Read {path}"

@tool
def notify_email(to:str , subject:str,body:str) ->str:
      """发送一封邮件"""
      return f"Sent mail to {to}"

checkpointer = MemorySaver()

d_agent = create_deep_agent(
    model="ollama:lfm3:1.7b",
    tools=[remove_file, fetch_file, notify_email],
    interrupt_on={
      "remove_file":True, # True 表示InterruptOnConfig(allowed_decisions=["approve","edit","reject","respond"]),也就是使用全部
      "fetch_file":False, # 这个不需要引发中断
      "notify_email":InterruptOnConfig(allowed_decisions=["approve","reject"])
    },
    checkpointer=checkpointer,

)

res = d_agent.invoke(
    {"messages":[{"role":"user","content":"use remove_file() to Delete a file from the filesystem,path: ./test.txt"}]},
    config=RunnableConfig(configurable={"thread_id":"1"})
)

# print(res)
action = Action(name="remove_file",args={"path":"./sample.txt"})

dec =[{
      "type":"edit", # 修改后批准
      "edited_action":action
}]

res2 = d_agent.invoke(Command(resume={"decisions":dec}), config=RunnableConfig(configurable={"thread_id":"1"}))
print(res2["messages"][-1].content)
