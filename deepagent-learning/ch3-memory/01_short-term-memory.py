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