from langchain_deepseek import ChatDeepSeek
from langchain.agents import create_agent
from dotenv import load_dotenv
from toolcall import web_search, find_user

load_dotenv()

model = ChatDeepSeek(
  model="deepseek-flash",
  temperature=1.3, # 控制内容输出
  max_tokens=None, # 最大输出长度，默认无限制
  timeout=None, # 请求超时时间，默认无限制
  max_retries=3,
)

# =======================================================================================
#创建一个新的agent应用
# agent = create_agent(
#   model=model,
#   tools=[web_search], #工具列表
#   # system_prompt="你是一个植物学家，擅长回答植物相关问题。", 

#   system_prompt="你回答任何一句话都要基于规矩得立住，立住规矩才不烧心这种",
# )

#----------------------------------------------------
# res = agent.invoke({
#   "messages": [
#     {"role": "user", "content": "浆果种植推荐。"}
#   ]
# })

# print(res)
#----------------------------------------------------



# res = agent.invoke({"messages": [{"role": "user", "content": "10-50等于多少"}]})

#打印最后一条数据
# print(res["messages"][-1].content)

# print(res)
#========================================================================================



agent = create_agent(model=model, tools=[find_user])

res = agent.invoke({"messages": [("user", "帮我查一下黄教主的信息")]})
print(res["messages"][-1].content)