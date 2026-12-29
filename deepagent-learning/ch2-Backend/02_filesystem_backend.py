from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from dotenv import load_dotenv

load_dotenv()

agent = create_deep_agent(
    model="ollama:lfm3:1.7b",
    backend=FilesystemBackend(root_dir=".",virtual_mode=True),
)

## 创建文件
# agent.invoke({"messages":[{"role":"user","content":"在当前文件夹下面创建一个fs_backend_test.txt文件,内容为：你好FileSystemBackend！！！"}]})

## 读取文件内容
# res = agent.invoke({"messages":[{"role":"user","content":"在当前文件夹下面读取fs_backend_test.txt文件的内容,并且返回内容"}]})
# print(res["messages"][-1].content)

## 不能够创建文件夹，因为工具里面就没有创建文件夹的工具
## 可以使用我们创建的文件夹
# agent.invoke({"messages":[{"role":"user","content":"""
# 把fs_backend_test.txt文件复制到test文件夹里面并且改名fs_backend_test2.txt，
# 把他的内容改为： This is the new Content of fs_backend_test2,Welcome!!!
# """
# }]})

## 查找文件
res = agent.invoke({"messages":[{"role":"user","content":"在当前文件夹下面查找py文件并且放到一个python_files列表里面并且返回"}]})
print(res["messages"][-1].content)
