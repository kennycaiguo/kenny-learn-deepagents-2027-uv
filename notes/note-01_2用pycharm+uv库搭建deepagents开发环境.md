## 使用uv库的好处：安装依赖比较块



## 1.安装uv库

```
pip install uv
```

![image-20261229113500871](./note-01_2用pycharm+uv库搭建deepagents开发环境.assets/image-20261229113500871.png)

## 2.在GitHub上面新建一个仓库：kenny-learn-deepagents-2027-uv，然后克隆到本地，用pycharm在里面新建一个project，选择uv库

![image-20261229114205291](./note-01_2用pycharm+uv库搭建deepagents开发环境.assets/image-20261229114205291.png)

## 3.然后把生成的代码删除

![image-20261229114529452](./note-01_2用pycharm+uv库搭建deepagents开发环境.assets/image-20261229114529452.png)

### 也可以使用下面的安装方式

用 [uv](https://www.runoob.com/python3/uv-tutorial.html) 搭建 Deep Agents 开发环境的核心步骤是：**初始化项目 -> 指定 Python 版本（建议 3.11+ 或 3.12）-> 添加 `deepagents` 及模型/工具依赖 -> 配置环境变量并验证**。详细教程可参考 [Deep Agents 入门教程](https://www.runoob.com/ai-agent/deep-agents-usage.html) 和 [Deep Agents 快速上手指南](https://github.com/datawhalechina/deepagents-in-action/blob/main/content/ch02-quickstart.md)。 [[1](https://github.com/didilili/ai-agents-from-zero/blob/main/实战项目-深度研搜/2-DeepAgents快速入门与流式解析.md), [2](https://github.com/datawhalechina/deepagents-in-action/blob/main/content/ch02-quickstart.md), [3](https://www.runoob.com/ai-agent/deep-agents-usage.html)]

1. 初始化项目与 Python 环境

bash

```
mkdir deepagents-demo && cd deepagents-demo
uv init
# 如需锁定 Python 版本（建议 3.11+ / 3.12）
uv python pin 3.12
```

 

2. 安装依赖

根据你的接入方式选择依赖（`uv add` 会写入 `pyproject.toml` 并生成 `uv.lock`）： [[1](https://www.runoob.com/ai-agent/deep-agents-usage.html), [2](https://github.com/didilili/ai-agents-from-zero/blob/main/实战项目-深度研搜/2-DeepAgents快速入门与流式解析.md)]

bash

```
# 基础核心 + OpenAI 兼容接口（适合 OpenAI / DeepSeek / 硅基流动等）
uv add deepagents langchain-openai python-dotenv

# 如需联网搜索（Tavily）或 CLI 工具，可按需加上
uv add tavily-python
# uv add deepagents-cli
```

 

- 如果你是在跟 `v0.7` 系列课程做实验，也可以显式约束版本范围（如 `"deepagents>=0.7,<0.8"`），避免后续小版本变动影响示例。
- 同步虚拟环境（`.venv`）： [[1](https://github.com/datawhalechina/deepagents-in-action/blob/main/content/ch02-quickstart.md)]

bash

```
uv sync
```

 

3. 配置环境变量

在项目根目录创建 `.env`（别提交到 Git）：

env

```
# 示例：OpenAI 兼容接口（也可替换为 OPENAI_API_KEY / ANTHROPIC_API_KEY 等）
OPENAI_API_KEY=your-api-key
OPENAI_BASE_URL=https://api.deepseek.com
TAVILY_API_KEY=your-tavily-key

# 可选：LangSmith 追踪
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your-langsmith-key
LANGSMITH_PROJECT=deepagents-demo
```

 

4. 写一个最小可运行脚本验证

新建 `hello_agent.py`： 

```
from dotenv import load_dotenv
load_dotenv(override=True)

import os
from deepagents import create_deep_agent
from langchain_openai import ChatOpenAI

ollama_host_openai = os.getenv("OLLAMA_HOST_OPENAI") # ok,这个网址已经配置到系统环境变量
print(ollama_host_openai)
model = ChatOpenAI(
    model="lfm3:1.7b",
    api_key="ollama",
    base_url=ollama_host_openai
)


def get_weather(city: str):
    """
    查询天气信息

    Args:
        city : 具体的城市，如:北京等等

    Returns:
         返回城市的天气

    """

    # return f"{city}天气晴朗，万里无云"
    return f"{city}多云，有大到暴雨"

deep_agent = create_deep_agent(
    model=model,
    tools=[get_weather],
    system_prompt="你是一个非常友好的ai助手"
)

res = deep_agent.invoke({"messages":[{"role":"user","content":"上海今天天气如何？"}]})
print(res["messages"][-1])

```

