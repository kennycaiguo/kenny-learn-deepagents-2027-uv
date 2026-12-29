from deepagents import create_deep_agent
from deepagents.backends import StateBackend


agent1 = create_deep_agent(
    model="ollama:lfm3:1.7b"
)

agent2 = create_deep_agent(
    model="ollama:lfm3:1.7b",
    backend=StateBackend()
)
