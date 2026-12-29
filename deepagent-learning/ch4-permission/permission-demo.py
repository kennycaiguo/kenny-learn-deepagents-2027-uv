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
