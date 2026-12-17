import asyncio
from deepagents import create_deep_agent
from langchain_deepseek import ChatDeepSeek
from dotenv import load_dotenv
from langchain.mcp import MCPAdapter

# 把 .env 里的 key 读进环境变量，模型才拿得到凭证。
load_dotenv()


model = ChatDeepSeek(
  model='deepseek-flash',
  temperature=0,
  max_tokens=None,
  max_retries=2,
  timeout=None,
)

async def main():
  # 和目标 MCP 服务建立连接，async with 负责用完自动关闭，跟操作文件是一个思路
  async with MCPAdapter("https://docs.langchain.com/mcp") as mcp:

    # 拿到这个服务提供的工具列表，直接传给 create_deep_agent(tools=tools)，不用自己一个个包成函
    # 会输出当前 MCP 提供的工具集，这次连的是 LangChain 的文档服务，所以列出来的是这几个：
    # 1. search_docs_by_lang_chain：搜索文档知识库（只读）
    # 2. query_docs_filesystem_docs_by_lang_chain：在它虚拟文档文件系统里执行 ls / tree / rg / cat / head 这类命令，读文档源码
    # 3. submit_feedback：提交文档反馈
    # 需要其他MCP服务 可查看 https://mcp.so/zh/remote-servers
    tools = await mcp.list_tools()

    agent = create_deep_agent(
      model=model,
      tools=tools,
    )

    res = await agent.ainvoke({
      'messages': [
        ('user', '我如何去创建一个agent')
      ]
    })

    print(res['messages'][-1].content)

asyncio.run(main())