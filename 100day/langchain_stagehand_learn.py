from torch.fx.experimental.proxy_tensor import prim
from langchain.agents.structured_output import ToolStrategy
from dotenv import load_dotenv
from langchain_deepseek import ChatDeepSeek
from langchain.agents import create_agent
import asyncio
from pydantic import BaseModel, Field
from stagehand import Stagehand, local_browser
from langchain_stagehand import StagehandMiddleware
from deepagents import create_deep_agent

load_dotenv()
#  定义一条视频数据，包含播放量、标题和博主名称
class Data(BaseModel):
  play_video: float = Field(description="视频播放量")
  title: str = Field(description="视频标题")
  name: str = Field(description="博主名称")

# DataList 则把这些数据放进 list[Data] 列表。Field(description=...) 用来告诉模型每个字段该填什么
class DataList(BaseModel):
  data:list[Data] = Field(description="视频列表")


async def main():
  browser = await local_browser.launch(headless=False) # 启动可见的本地浏览器，方便观察操作过程
  stagehand = await Stagehand.create(browser=browser) # 接管这个浏览器，提供自动化操作能力
  
  # 创建模型客户端
  model = ChatDeepSeek(
    model='deepseek-flash',
    temperature=0, # 降低随机性
    max_retries=2,
    max_tokens=None,
    timeout=None,
  )

  # create_deep_agent 把模型、返回格式和浏览器能力组合起来
  agent = create_deep_agent(
    model=model,
    response_format=ToolStrategy(DataList), # ToolStrategy(DataList) 要求结果符合前面定义的结构
    middleware=[
      StagehandMiddleware(stagehand=stagehand) # StagehandMiddleware 则让 Agent 能操作浏览器，类似在现有流程中接入一层工具能力
    ]
  )

  # agent.ainvoke(...) 异步发送用户任务，Agent 会自主访问网页、查找视频并整理数据。
  # 最后的 print 打印的是最后一条消息；如果返回结果包含 structured_response，
  # 需要直接使用结构化数据时可以查看该字段。
  res = await agent.ainvoke({
    "messages":[
      ('user', '访问 哔哩哔哩 并且找到五个小姐姐的视频，记录播放量 标题')
    ]
  })

  print(res['messages'][-1].content)

# asyncio.run(main()) 是异步程序入口。直接调用 main() 只会得到协程对象，要真正运行还需要这个入口
asyncio.run(main())