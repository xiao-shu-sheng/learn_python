# 向量化 + 向量存储
# 我们需要选择一个向量化的模型，这里推荐使用bge-m3
# https://ollama.ac.cn/download/mac
# 选择bge-m3 向量模型 https://ollama.com/library/bge-m3
# ollama pull bge-m3

"""
RAG Agent 完整流程说明（可直接放在 .py 文件头部作为模块注释）

=====================================================================
一、初始化阶段（程序启动时执行一次）
=====================================================================

1. 加载环境变量
   load_dotenv() 读取 .env 文件，注入 DEEPSEEK_API_KEY 等密钥。

2. 创建对话模型
   ChatDeepSeek(model='deepseek-flash', temperature=0, ...)
   负责最终的答案生成。

3. 创建嵌入模型
   OllamaEmbeddings(model='bge-m3')
   负责把文本转成向量，文档入库和用户提问转向量都用它。

4. 加载原始文档
   load_text('./output/laofangu_50_meat_dishes_2.md')
   读取 Markdown 全文，包装成 Document：
   - page_content = 全文
   - metadata = {'source': 文件路径}

5. 切分文本
   RecursiveCharacterTextSplitter(chunk_size=400, chunk_overlap=80)
   切成不超过 400 字符的片段，相邻片段重叠 80 字符。
   结果 split_docs 是 list[Document]。

6. 向量化入库
   Chroma.from_documents(documents=split_docs, embedding=embedding,
                         persist_directory='./chroma_db')
   调用 bge-m3 把每个片段转成向量，连同原文和 metadata 存入本地
   Chroma 目录。这是知识库的物理载体。

7. 创建检索器
   vector_db.as_retriever(search_kwargs={'k': 3})
   每次查询返回相似度最高的 3 个片段。

8. 定义工具
   @tool 装饰 zq_knowledge_search
   文档字符串告诉大模型“这是用来查 sun 信息的”。
   参数 query 是用户问题。
   工具内部逻辑：检索 -> 拼字符串 -> 返回。

9. 创建 Agent
   create_agent(model=model, tools=[zq_knowledge_search])
   把对话模型和工具组装成 Agent。
   Agent 负责判断是否调工具、调哪个工具、拿到结果后如何组织回答。


=====================================================================
二、运行阶段（用户提问时执行）
=====================================================================

10. 用户提问
    agent.invoke({'messages': [HumanMessage(content='红烧肉如何制作')]})
    把问题交给 Agent。

11. Agent 决策
    Agent 把问题和工具描述一起交给大模型，
    模型判断“这个问题需要查知识库”，生成一次工具调用请求，
    参数为 query='红烧肉如何制作'。

12. 调用工具
    LangGraph 的 ToolNode 执行
    zq_knowledge_search(query='红烧肉如何制作')。

13. 工具内部检索
    retrieval.invoke(query)
    用 bge-m3 把 query 转成向量，在 Chroma 里做相似度搜索，
    返回 list[Document]，最多 3 条。

14. 拼字符串
    遍历 docs，用 enumerate(docs, 1) 编号，把每条片段的
    doc.page_content 和 doc.metadata.get('source') 拼成：

        【片段id1】
        数据<片段1内容>,来源<文件路径>

        【片段id2】
        数据<片段2内容>,来源<文件路径>
        ...

    用 \n\n 连接成一个字符串，返回给 Agent。
    如果 docs 为空，返回 '暂无相关资讯'。

15. 大模型生成回答
    Agent 把工具返回的字符串作为上下文，连同原始问题一起交给
    ChatDeepSeek，模型照着这些资料组织答案。

16. 输出结果
    res['messages'][-1].content 取出最后一条消息的文本内容，打印给用户。


=====================================================================
三、关键数据流
=====================================================================

用户问题
   ↓
Agent（大模型判断是否调工具）
   ↓
zq_knowledge_search(query)
   ↓
retrieval.invoke(query) -> list[Document]（最多 3 条）
   ↓
拼成字符串（片段id + 内容 + 来源）
   ↓
Agent 把字符串作为上下文交给大模型
   ↓
大模型照着资料生成回答
   ↓
res['messages'][-1].content

"""


from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings
from dotenv import load_dotenv
from langchain_deepseek import ChatDeepSeek
from langchain_core.tools import tool
from langchain.agents import create_agent

load_dotenv()

model = ChatDeepSeek(
  model='deepseek-flash',
  temperature=0,
  max_retries=2,
  max_tokens=None,
  timeout=None
)

embedding = OllamaEmbeddings(model='bge-m3') # 向量化，向量模型，用于把文本转成对应的向量，用户的提问，也会自动用这个模型转向量，再做相似度对比

def load_text(path:str,encoding='utf-8')->list[Document]:
  with open(path, 'r', encoding=encoding) as f:
    return [Document(page_content=f.read(), metadata={'source':path})]

txt = load_text('./output/laofangu_50_meat_dishes_2.md')
splitter = RecursiveCharacterTextSplitter(chunk_size=400, chunk_overlap=80)
split_docs = splitter.split_documents(txt)


vector_db = Chroma.from_documents(
  documents=split_docs,
  embedding=embedding,
  persist_directory='./chroma_db' # 将向量、原文、元素据，全部序列化保存在这个本地文件夹中
)

retrieval = vector_db.as_retriever(search_kwargs={'k':3}) #k=2~4：小文档、短知识库k=5~8：长文档、合同、技术手册，需要更多上下文

@tool
def zq_knowledge_search(query:str):
  """[用于查询sun的信息]
  Args:
    query: str ->用户要查询的问题，必须传入关键字/问句
  """
  print('zq_knowledge_search工具开始调用')
  docs = retrieval.invoke(query)
  if not docs:
    return '暂无相关资讯'
  content_chunks =[]
  for idx, doc in enumerate(docs, 1):
    content_chunks.append(
      f"【片段id{idx}】\n数据{doc.page_content},来源{doc.metadata.get('source')}"
    )
  return '\n\n'.join(content_chunks)

agent = create_agent(
  model=model,
  tools=[zq_knowledge_search]
)

res = agent.invoke({
  'messages': [
    ('user','红烧肉如何制作')
  ]
})

print(res['messages'][-1].content)


