import asyncio 
from deepagents import create_deep_agent
from langchain.mcp import MCPAdapter
from langchain_deepseek import ChatDeepSeek
from dotenv import load_dotenv



load_dotenv()

model = ChatDeepSeek(
  model="deepseek-flash",
  temperature=0,
  max_retries=2,
  max_tokens=None,
  timeout=None,
)

config = {
  "mcpServers": {
    "weather":{"type": "http","url": "http://127.0.0.1:8000/mcp"}
  }
}

async def main():
  async with MCPAdapter(config) as mcp:
    tools = await mcp.list_tools()

    agent = create_deep_agent(model=model, tools=tools)

    res = await agent.ainvoke({
      "messages":[
        ("user", "我要查看上海的天气，调用mcp的工具传入参数")
      ]
    })

    print(res['messages'][-1].content)

asyncio.run(main())