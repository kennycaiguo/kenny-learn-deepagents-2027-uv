## 1.记忆的分类，主要分为短期记忆和长期记忆

![image-20261227195044071](./note06-长短期记忆.assets/image-20261227195044071.png)

### 1.1短期记忆，不依靠Backend来实现，只有长期记忆才需要Backend

![image-20261227195507169](./note06-长短期记忆.assets/image-20261227195507169.png)

### 代码演示

#### 为了方便学习，我们在postgresSql中创建一个数据库deepagents_db

![image-20261227200541149](./note06-长短期记忆.assets/image-20261227200541149.png)

#### 创建一个用户da_user密码是12345

![image-20261227201619641](./note06-长短期记忆.assets/image-20261227201619641.png)

#### 授予他使用deepagents_db的全部权限

```
-- 1. 授予用户在 public 模式下创建对象和访问的权限（解决报错的核心命令）
GRANT ALL ON SCHEMA public TO da_user;

-- 2. （可选）确保该用户对该模式下已有的所有表、序列和函数拥有操作权限
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO da_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO da_user;
GRANT ALL PRIVILEGES ON ALL FUNCTIONS IN SCHEMA public TO da_user;
```

![image-20261227211443307](./note06-长短期记忆.assets/image-20261227211443307.png)

#### 需要安装postgres和langgraph-checkpoint-postgres

```
pip install postgres
pip install langgraph-checkpoint-postgres
```

#### 用代码测试一下，连接成功

![image-20261227211534529](./note06-长短期记忆.assets/image-20261227211534529.png)

#### 示例代码:01_short-term-memory.py

```
import os
from deepagents import create_deep_agent
from langgraph.checkpoint.postgres import PostgresSaver
from langchain_core.runnables import RunnableConfig
from dotenv import load_dotenv

load_dotenv()

pg_user = os.getenv("postgres_db_user")
pg_pwd = os.getenv("postgres_db_pwd")

db_url = f"postgresql://{pg_user}:{pg_pwd}@localhost:5432/deepagents_db?sslmode=disable"
with PostgresSaver.from_conn_string(db_url) as checkpointer:
    # 初始化PostgreSQL数据库
    checkpointer.setup()
    deep_agent = create_deep_agent(
        # model="ollama:lfm3:1.7b",
        model="ollama:bzwear/gemma-prism:v2-q4",
        checkpointer=checkpointer,
    )
    res = deep_agent.invoke(
        {"messages":[{"role":"user","content":"我是老蔡"}]},
              config=RunnableConfig(configurable={"thread_id":"1"})
        )


    print(res)
    print("=======================================================================")
    res2 = deep_agent.invoke(
        {"messages":[{"role":"user","content":"我是谁"}]},
              config=RunnableConfig(configurable={"thread_id":"1"})
        )


    print(res2)
```



#### 此外，我们可以在pycharm里面创建一个postgres连接，方便查看数据

![image-20261228110153215](./note06-长短期记忆.assets/image-20261228110153215.png)

#### 可以看到，我们的程序帮我们生成了4个数据表，其中我们最需要关注的是checkpoints表。它就是我们agent的短期记忆



### 1.2长期记忆

![image-20261227195535564](./note06-长短期记忆.assets/image-20261227195535564.png)

#### 代码演示

```
import os
from typing_extensions import TypedDict
from dotenv import load_dotenv
from deepagents import create_deep_agent
from deepagents.backends import CompositeBackend, StateBackend, StoreBackend
from langgraph.store.postgres import PostgresStore

load_dotenv()

pg_user = os.getenv("postgres_db_user")
pg_pwd = os.getenv("postgres_db_pwd")
db_url = f"postgresql://{pg_user}:{pg_pwd}@localhost:5432/deepagents_db?sslmode=disable"


class AgentContext(TypedDict):
    assistant_id: str


with PostgresStore.from_conn_string(db_url) as store:
    store.setup()

    deep_agent = create_deep_agent(
        # 建议使用支持稳定 Tool Calling 的模型
        model="ollama:aisingapore/Gemma-SEA-LION-v4.5-E2B-IT:latest",# 这个模型ok,
        memory=["/memories/AGENTS.md"],
        context_schema=AgentContext,  # 这个很重要，没有这个，就不会保存数据
        store=store,  # 建议同时传给顶层 create_deep_agent
        backend=CompositeBackend(
            default=StateBackend(),
            routes={
                "/memories/": StoreBackend(
                    # 注意末尾的逗号，确保返回的是 tuple
                    namespace=lambda rt: (rt.context["assistant_id"],),
                    store=store,
                ),
            },
        ),
    )

    res = deep_agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "我喜欢吃牛筋，把我的习惯保存到 /memories/AGENTS.md",
                }
            ]
        },
        context={"assistant_id": "123"},
    )

    # 检查是否真的调用了写文件工具
    for msg in res["messages"]:
        print(type(msg).__name__, getattr(msg, "tool_calls", None), msg.content)

```

#### 需要注意，最好指定context_schema参数，否则agent拿不到assistant_id

```

缺少 context_schema 导致 rt.context 拿不到 "assistant_id"

• 问题：在 LangGraph / Deep Agents 中，通过 invoke(..., context={"assistant_id": "123"}) 传递运行时上下文时，必须在 create_deep_agent 中声明 context_schema（参考 Customize Deep Agents 文档）。否则 rt.context 为 None 或不包含该字段，触发工具调用失败（模型可能会忽略工具错误直接口头回复“已保存”）。
• 修复：定义 TypedDict 或 Pydantic/Dataclass 作为 context_schema 传入，或者改用标准的 config={"configurable": {"assistant_id": "123"}}（配合 rt.config["configurable"]["assistant_id"]）。
```



#### 长期记忆可以设置多个

![image-20261228114008729](./note06-长短期记忆.assets/image-20261228114008729.png)

![image-20261228114109379](./note06-长短期记忆.assets/image-20261228114109379.png)