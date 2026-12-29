## 1.HITL

### 1.1概念

![image-20261229135330173](./note08-HITL人在环.assets/image-20261229135330173.png)

### 1.2代码示例

#### 先在项目里面新建一个ch5-hitl文件夹，然后在里面新建一个test.txt文件，内容如下

```
This is a test file
```

#### 然后新建一个01_demo1.py文件，内容如下

```
from dotenv import load_dotenv
from langchain.agents.middleware import InterruptOnConfig
from langchain.tools import tool
from deepagents import create_deep_agent
from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.memory import MemorySaver

load_dotenv()

@tool
def remove_file(path:str) ->str:
      """从文件系统中删除一个文件"""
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
      "remove_file":InterruptOnConfig(allowed_decisions=["approve","reject"]),
      "fetch_file":False, # 这个不需要引发中断
      "notify_email":InterruptOnConfig(allowed_decisions=["approve","reject"])
    },
    checkpointer=checkpointer,

)

res = d_agent.invoke(
    {"messages":[{"role":"user","content":"use remove_file() to Delete a file from the filesystem,path: ./test.txt"}]},
    config=RunnableConfig(configurable={"thread_id":"1"})
)

print(res)
```

#### 文件夹结构如图

![image-20261229142526397](./note08-HITL人在环.assets/image-20261229142526397.png)

### 运行程序，它并没有中断？，输出下面的信息

```
{'messages': [HumanMessage(content='use remove_file() to Delete a file from the filesystem,path: ./test.txt', additional_kwargs={}, response_metadata={}, id='35fe7bf5-8fcd-4857-9f23-775d745c16f8'), AIMessage(content='', additional_kwargs={}, response_metadata={'model': 'lfm3:1.7b', 'created_at': '2026-12-29T20:31:56.5678524Z', 'done': True, 'done_reason': 'stop', 'total_duration': 59705643100, 'load_duration': 2091522000, 'prompt_eval_count': 2701, 'prompt_eval_duration': 16160907000, 'eval_count': 751, 'eval_duration': 41431759000, 'logprobs': None, 'model_name': 'lfm3:1.7b', 'model_provider': 'ollama'}, id='lc_run--01a2c37f-b758-70c2-9a2d-a7a3a5901ff2-0', tool_calls=[{'name': 'remove_file', 'args': {'path': './test.txt'}, 'id': '8e1f9f68-1a84-46a3-b2ce-b835a6edbf8b', 'type': 'tool_call'}], invalid_tool_calls=[], usage_metadata={'input_tokens': 2701, 'output_tokens': 751, 'total_tokens': 3452})], 'files': {}, '__interrupt__': [Interrupt(value={'action_requests': [{'name': 'remove_file', 'args': {'path': './test.txt'}, 'description': "Tool execution requires approval\n\nTool: remove_file\nArgs: {'path': './test.txt'}"}], 'review_configs': [{'action_name': 'remove_file', 'allowed_decisions': ['approve', 'reject']}]}, id='26a3c0c8b5fe633cf8e1851ec3499a05', response_schema=None)]}
```

#### 不过，agent的确知道调用remove_file工具需要审批，并且输出了一个"__interrupt__"

## 2.人工审批的四种决策类型

![image-20261229144012061](./note08-HITL人在环.assets/image-20261229144012061.png)

![image-20261229144828728](./note08-HITL人在环.assets/image-20261229144828728.png)

#### 这四个操作其实可以分为2类，允许：approve和edit，拒绝：reject和respond(用一条信息来告诉你为什么拒绝)

## 3.中断如何继续执行？

### 我们来测试respond，也就是拒绝，先把上面的代码修改一下，改为02_demo_not_allowed.py,代码如下

```
from dotenv import load_dotenv
from langchain.agents.middleware import InterruptOnConfig
from langchain.tools import tool
from deepagents import create_deep_agent
from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

load_dotenv()

@tool
def remove_file(path:str) ->str:
      """从文件系统中删除一个文件"""
      print("=================已删除==================")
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
dec =[{
      "type":"respond",
      "message":"你好，这段内容不能删除哈哈哈黄啊哈"
}]

res2 = d_agent.invoke(Command(resume={"decisions":dec}), config=RunnableConfig(configurable={"thread_id":"1"}))
print(res2["messages"][-1].content)

```

#### 运行程序，发现agent知道不能删除，还把我们的信息返回

![image-20261229150531109](./note08-HITL人在环.assets/image-20261229150531109.png)

### 接着，我们来测试允许同意，代码改为03_demo_approved.py,具体代码如下

```
from dotenv import load_dotenv
from langchain.agents.middleware import InterruptOnConfig
from langchain.tools import tool
from deepagents import create_deep_agent
from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

load_dotenv()

@tool
def remove_file(path:str) ->str: #模拟删除，不是真的删除
      """从文件系统中删除一个文件"""
      print("=================已删除==================")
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
dec =[{
      "type":"approve", # 批准
}]

res2 = d_agent.invoke(Command(resume={"decisions":dec}), config=RunnableConfig(configurable={"thread_id":"1"}))
print(res2["messages"][-1].content)

```

#### 运行程序，效果如下：说明工具成功调用

![image-20261229151338616](./note08-HITL人在环.assets/image-20261229151338616.png)

### 然后我们来测试一下修改，把03文件复制一分改名：04_demo_edit.py，代码如下

```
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

```

## 效果成功执行，注意，虽然是模拟输出，但是如果你删除了一个文件，再次删除它，就会出现下面的报错信息，因为它有检查点。

![image-20261229153321567](./note08-HITL人在环.assets/image-20261229153321567.png)



