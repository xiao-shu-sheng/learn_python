from operator import pos
from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_deepseek import ChatDeepSeek
from dotenv import load_dotenv
from langgraph.checkpoint.postgres import PostgresSaver # 持久化会话记忆能力
from langgraph.prebuilt.tool_node import ToolRuntime
from langgraph.store.memory import InMemoryStore


load_dotenv()

model = ChatDeepSeek(
  model='deepseek-flash',
  temperature=0,
  max_tokens=None,
  timeout=None,
  max_retries=2,
)

store = InMemoryStore() # 初始化长期记忆能力
store.put(
  namespace=('user_profile', 'xm'),
  key='user_info',
  value={
    'hobby': '乒乓球',
    "age": 19,
    "name": "小满",
    "code": "cursor"
  }
)

@tool
def search_user_profile(query:str, tool_runtime: ToolRuntime):
  """【查询用户长期记忆能力】
    args:
      query:str -> 用户名称
  """
  print(query)

  uid = tool_runtime.config['configurable']['user_id']
  ns = ('user_profile', uid)

  items = tool_runtime.store.search(ns, query=query, limit=3)

  if not items:
    print(f"没有{query}的记忆")
    return '暂无记忆'

  s = ''
  for u in items:
    print(u.value)
    s += str(u.value)
  return s

DBURL="postgresql://postgres:123456@localhost:5432/langchain?sslmode=disable"

with PostgresSaver.from_conn_string(DBURL) as postgres_check_point:
  postgres_check_point.setup()

  agent = create_agent(
    model=model,
    store=store, #添加长期记忆能力
    tools=[search_user_profile], 
    system_prompt="如果用户询问个人信息、爱好，调用 search_user_profile 查询记忆", # 提示词
    checkpointer=postgres_check_point
  )

  thread_config = {"configurable": {"thread_id": "chat_1","user_id": "xm"}}
  res = agent.invoke({"messages": [("user", "我之前问过的历史问题，整理成列表，不要查工具,")]}, thread_config)
  # res = agent.invoke({"messages": [("user", "我喜欢橘子，有哪些好吃的橘子？")]}, thread_config)
  print(res["messages"][-1].content)