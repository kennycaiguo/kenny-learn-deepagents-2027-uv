import os

from deepagents import create_deep_agent
from langgraph.checkpoint.postgres import PostgresSaver
from dotenv import load_dotenv

load_dotenv()

pg_user = os.getenv("postgres_db_user")
pg_pwd = os.getenv("postgres_db_pwd")

db_url = f"postgresql://{pg_user}:{pg_pwd}@localhost:5432/deepagents_db?sslmode=disable"
with PostgresSaver.from_conn_string(db_url) as checkpointer:
    # 初始化PostgreSQL数据库
    checkpointer.setup()
    print(checkpointer)

