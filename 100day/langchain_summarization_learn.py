from langchain.agents.middleware import SummarizationMiddleware
from langchain_deepseek import ChatDeepSeek
from dotenv import load_dotenv
from langchain.agents import create_agent

load_dotenv()

model = ChatDeepSeek(
  model='deepseek-flash',
  temperature=0,
  max_tokens=None,
  timeout=None,
  max_retries=3,
)

agent = create_agent(
  model=model,
  middleware=[
    SummarizationMiddleware(
      model='deepseek-flash',
      trigger=('messages', 50), # 消息超过50条自动提取摘要
      keep=('messages', 10) # 保留十条最近的原始对话
    )
  ]
)


res = agent.invoke(
  {'messages':[
    ('user','吃西瓜不吐西瓜皮，不吃西瓜就要吐西瓜皮')
  ]}
)


print(res['messages'][-1].content)