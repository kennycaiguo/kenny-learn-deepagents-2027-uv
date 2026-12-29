## 1.权限控制的必要性

![image-20261228161709784](./note07-权限扩展.assets/image-20261228161709784.png)

## 2.权限配置基础

![image-20261228163153398](./note07-权限扩展.assets/image-20261228163153398.png)

### 每条FilesystemPermission 由下面3个字段组成

![image-20261228163350044](./note07-权限扩展.assets/image-20261228163350044.png)

### operations字段与内置文件工具的对应关于如下

![image-20261228165238258](./note07-权限扩展.assets/image-20261228165238258.png)

#### 示例代码

```
import os
from os import access

from typing_extensions import TypedDict
from dotenv import load_dotenv
from deepagents import create_deep_agent, FilesystemPermission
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
        # model="ollama:lfm3:1.7b", # 保存数据不太好
        model="ollama:aisingapore/Gemma-SEA-LION-v4.5-E2B-IT:latest",# 这个模型ok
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
        # 权限控制
        permissions=[
            FilesystemPermission(
                operations=["write"],
                paths=["/**"],
                mode="deny"  #这里设置deny表示不允许写操作，可以设置的值"allow"(允许),"deny"(拒绝),"interrupt"(等待人工审批)
            )
        ]
    )

    res = deep_agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "我喜欢吃牛响螺，把我的习惯保存到 /memories/AGENTS.md",
                }
            ]
        },
        context={"assistant_id": "007"},
    )

    # 检查是否真的调用了写文件工具
    for msg in res["messages"]:
        print(type(msg).__name__, getattr(msg, "tool_calls", None), msg.content)

```

#### 模型输出

![image-20261228165417513](./note07-权限扩展.assets/image-20261228165417513.png)

## 3.路径匹配规则

![image-20261228165954709](./note07-权限扩展.assets/image-20261228165954709.png)

## 4.多权限优先级与匹配流程

![image-20261228170124001](./note07-权限扩展.assets/image-20261228170124001.png)

### 配置实例

#### 实例1

![image-20261228170249466](./note07-权限扩展.assets/image-20261228170249466.png)

#### 实例2

![image-20261228170638176](./note07-权限扩展.assets/image-20261228170638176.png)

## 5.权限控制机制

![image-20261228170718922](./note07-权限扩展.assets/image-20261228170718922.png)

###    通道A：内置文件工具(受permission管控)

​     ![image-20261228171008896](./note07-权限扩展.assets/image-20261228171008896.png)

###    通道B：execute沙箱命令(不受文件权限管控)

![image-20261228171038433](./note07-权限扩展.assets/image-20261228171038433.png)

## 6.注意事项与最佳实践

###    常见误区

![image-20261228171137845](./note07-权限扩展.assets/image-20261228171137845.png)

###    最佳实践 ![image-20261228171431151](./note07-权限扩展.assets/image-20261228171431151.png)