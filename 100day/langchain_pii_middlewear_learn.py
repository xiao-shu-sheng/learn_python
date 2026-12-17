from langchain.agents.middleware import PIIMiddleware
from langchain_deepseek import ChatDeepSeek
from dotenv import load_dotenv
from langchain.agents import create_agent

load_dotenv()

model = ChatDeepSeek(
  model='deepseek-flash',
  temperature=0,
  max_tokens=None,
  max_retries=2,
  timeout=None,
)


agent = create_agent(
  model=model,
  middleware=[
    PIIMiddleware('ip',strategy='mask',apply_to_input=True,apply_to_output=True)
  ]
)

res = agent.invoke({
  'messages': [
    ('user','ip:127.0.0.1:8080 你知道吗')
  ]
})

print(res["messages"][-1].content)