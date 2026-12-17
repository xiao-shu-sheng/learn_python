from langchain_deepseek import ChatDeepSeek
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import (
  AgentState,
  after_agent,
  after_model,
  before_agent,
  before_model,
  wrap_model_call,
)
from langgraph.runtime import Runtime
import os

load_dotenv()


# agent执行时机
# 事件式钩子(node-style)：到这个节点久自动跑一遍逻辑，只做观测，修改状态，不能控制调用本身要不要重试，要不要多次执行
# before_agent：整个agent任务开始前(一次会话只跑一次)
# before_model：每一轮调用大模型之前
# after_model：每一次大模型返回结果之后
# after_agent：整个agent任务全部结束(一次会话只跑一次)


# 包装式狗子(warp-style)：不光是“前后插代码”，而是把这次模型调用/工具调用整个交给你包裹接管
# 你拿到handler原始调用语句柄，你可以选择：放行调用、修改参数再调用、捕获异常重试、直接伪造返回、短路跳过本次调用

# wrap_model_call: 包裹LLM模型调用
# wrap_tool_call：包裹工具调用

# 完整生命周期
# 用户输入 
#   ↓
# invoke 
#   ↓
# Ml.before_agent ->表示再用户输入之后的拦截操作，可以对会话进行加工
#   ↓ 
# agent主循环开始 
#   ↓
# Ml.before_model 
#   ↓
# Ml.wrap_model_call外层包裹
#   ↓
# 真实LLM调用
#   ↓
# Ml.wrap_model_call后置逻辑
#   ↓
# Ml.after_model
#      ↓ 
# 模型返回，是否需要调用工具
# ----------------------------------------
# ↓ 是                                    ↓否
# Ml.wrap_tool_call                 退出agent循环
#      ↓                                  ↓
# 真实tool执行                       Ml.after_agent
#      ↓                                  ↓
# Ml.wrap_tool_call  -------------->返回结果给用户



model = ChatDeepSeek(
  model='deepseek-flash',
  temperature=0,
  max_retries=3,
  max_tokens=None,
  timeout=None,
)

# -----------------------------------------------------------------------------------------------------------------------------
# agent = create_agent(
#   model=model,
# )

# agent.invoke(
#   {'messages':[('user', '你好')]}
# )

# result = agent.invoke(
#   {'messages': [('user', '你好, 请根据B站各种教学厨艺教学视频，给出一份通用卤肉配方及制作方法和一份牛肉专用配方及制作方法')]}
# )
# # print(result['messages'][-1].content)

# for msg in result['messages']:
#   msg.pretty_print()
# ----------------------------------------------------------------------------------------------------------------------------

@before_agent
def before_agent_fn(state: AgentState, runtime: Runtime):
  print(state)
  print("已有会话内容")
  return None

@before_model
def befeore_model_fn(state: AgentState, runtime: Runtime):
  print(state)
  print('模型调用之前')
  return None

@wrap_model_call
def wrap_model_call_fn(request, handler):
  print("前置逻辑")
  res = handler(request)
  print("后置逻辑")
  return res

@after_model
def after_model_fn(state: AgentState, runtime: Runtime):
  print(state)
  print('模型调用结束')

@after_agent
def after_agent_fn(state: AgentState, runtime: Runtime):
  print(state)
  print('流程执行结束')
  return None

agent = create_agent(
  model=model,
  middleware = [
    before_agent_fn,
    befeore_model_fn,
    wrap_model_call_fn,
    after_model_fn,
    after_agent_fn,
  ]
)

result = agent.invoke(
  {"messages":[("user","你好, 根据B站老饭骨的上传的教学视频，帮我整理一份年夜饭菜谱及制作方法，要求要有荤有素，有凉有热，且严格遵循宴席菜谱的要求，满足10人餐")]}
)

save_path = './output/菜谱.md'

os.makedirs(os.path.dirname(save_path), exist_ok=True)  # 确保目录存在

if 'messages' in result and result['messages']:
    last_content = result['messages'][-1].content
    if last_content:  # 确保有内容再写
        with open(save_path, 'w', encoding='utf-8') as f:
            f.write(last_content)
        print('菜谱已保存')
    else:
        print('警告：最后一条消息内容为空，未保存')
else:
    print('错误：result 中没有 messages')

# print(result['messages'][-1].content)

# 文档地址：https://docs.langchain.com/oss/python/langchain/middleware/built-in

# 中间件(middleware)                     说明(discription)
# 工具错误(Tool error)                   捕获工具执行过程中抛出的异常，并将其转换为错误消息返回给模型
# 工具重试(Tool retry)                   工具调用失败时，按照指数退避策略自动重试
# 模型重试(Model retry)                  模型调用失败时，按照指数退避策略自动重试
# 模型回退(Model fallback)               主模型调用失败时，自动退避到备选模型
# 模型拒答(Model refusal)                模型拒绝回答时直接抛出错误而不是把这次拒答当作最终答案
# 对话摘要(Summarization)                在接近token上限时自动对会话历史进行摘要压缩
# 人机协同(Human-in-the-loop)            暂停执行，等待人工批准工具调用后再继续
# 模型调用上限(Model call limit)          限制模型调用次数，避免产生过高的成本
# 工具调用上限(Tool call limit)           通过限制工具调用次数来控制工具的执行
# PII检测(PII detection)                 检测并处理个人信息
# 代办清单(To-do-list)                   为agent提供任务规划与进度追踪能力
# LLM工具选择(LLM tool secetor)          在调用主模型之前先用一个LLM筛选出相关工具
# 路由模型(Model router)                 使用一个决策模型为每次agent运行选择所用的模型
# 自动模式(Auto mode)                    使用一个决策模型，在风险较高的工具调用执行前将其拦截
# 提供商侧工具搜索(Provider tool search)  把工具延迟到提供商的服务端工具搜索之后，按需呈现给模型
# shell工具(Shell tool)                  向agent暴露一个持久的shell会话，用于执行命令
# 文件系统(Filesystem)                   为agent提供文件系统，用于存储上下文和长期记忆
# 子agent系统(Subagent)                  增加创建子agent的能力
# 评分标准打分(Rubric grading)            采用LLM作为裁判的评分方式，让agent自我评估并迭代，直到满足评分标准
# 文件搜索(File search)                   提供Glob和Grep两个搜索工具，用于检索文件系统
# 上下文编辑器(Context editing)           通过裁剪或清理工具调用记录来管理上下文
# LLM工具模拟器(LLM tool emulator)        用LLM模拟工具执行结果，主要用于测试

