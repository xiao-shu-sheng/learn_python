# from dotenv import load_dotenv
# from langchain_deepseek import ChatDeepSeek

# load_dotenv()

# # 实例化
# llm = ChatDeepSeek(
#   model="deepseek-flash",
#   temperature=0.7, # 控制内容输出
#   max_retries=3, # 请求失败最大自动重试次数
# )

# # 消息格式
# messages = [
#   {"role": "system", "content": "你是一个植物学家，擅长回答植物相关问题。"},
#   {"role": "user", "content": "浆果种植推荐。"},
# ]

# # res = llm.invoke(messages) # invoke方法会返回一个字典，包含模型的输出结果
# # print(res.content) # 输出模型的回答

# res = llm.stream(messages) # stream方法会返回一个生成器，逐步输出模型的回答

# print("-------------开始输出-------------")
# for chunk in res:
#   #chunk.conten 输出内容
#   #end="" 保证连续输出不换行
#   #flush 打字机效果终端一行一行往出蹦
#   print(chunk.content, end="", flush=True) # 输出模型的回答

# print("\n-------------输出结束-------------")



















# from dotenv import load_dotenv
# from langchain_deepseek import ChatDeepSeek
# from langchain.messages import SystemMessage, HumanMessage, AIMessage

# load_dotenv()

# llm = ChatDeepSeek(
#   model="deepseek-flash",
#   temperature=1.3, # 控制内容输出
#   max_tokens=None, # 最大输出长度，默认无限制
#   timeout=None, # 请求超时时间，默认无限制
#   max_retries=3,
# )


#消息格式
#1.系统消息 一般放在头部 定规则
#2.用户消息 我们给AI发送的消息
#3.助手消息 AI返回的信息
#4.工具消息 tool查询天气状态 返回的信息

# 1.通过消息的方法创建消息体
# system_msg = SystemMessage(content="你是一个植物学家，擅长回答植物相关问题。")
# human_msg = HumanMessage(content="浆果种植推荐。")

# 2.通过元组的方式创建消息体
# messages = [
#   ("system", "你是一个植物学家，擅长回答植物相关问题。"),
#   ("human", "浆果种植推荐。")
# ]

# 3.通过json的方式创建消息体
# messages = [  
#   {"role": "system", "content": "你是一个植物学家，擅长回答植物相关问题。"},
#   {"role": "user", "content": "浆果种植推荐。"}
# ]

# messages = [system_msg, human_msg]

# 发送给ai模型

# 1.直接回复 需要等待
# res = llm.invoke(messages) # invoke方法会返回一个字典，包含模型的输出结果； res格式 = AIMessage(content="...")
# print(res.content) # 输出模型的回答

#2.流式输出 打字机
#chunk 迭代器 for of 只不过在python for in
# for chunk in llm.stream(messages):
#   print(chunk.content,end="")