
import streamlit as st

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings
from dotenv import load_dotenv
from langchain_deepseek import ChatDeepSeek
from langchain_core.tools import tool
from langchain.agents import create_agent


# =========================================================
# 一、网页配置
# =========================================================

st.set_page_config(
    page_title="RAG Agent 智能知识库",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 RAG Agent 智能知识库")
st.caption("基于 DeepSeek + Ollama + BGE-M3 + Chroma")

# 加载环境变量
load_dotenv()


# =========================================================
# 二、加载文档
# =========================================================

def load_text(path: str, encoding="utf-8") -> list[Document]:
    with open(path, "r", encoding=encoding) as f:
        return [
            Document(
                page_content=f.read(),
                metadata={"source": path}
            )
        ]


# =========================================================
# 三、初始化 RAG Agent
# =========================================================

@st.cache_resource
def init_agent():

    # 1. 创建对话模型
    model = ChatDeepSeek(
        model="deepseek-flash",
        temperature=0,
        max_retries=2,
        max_tokens=None,
        timeout=None
    )

    # 2. 创建向量化模型
    embedding = OllamaEmbeddings(
        model="bge-m3"
    )

    # 3. 加载原始文档
    txt = load_text(
        "./output/laofangu_50_meat_dishes_2.md"
    )

    # 4. 文本切分
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=400,
        chunk_overlap=80
    )

    split_docs = splitter.split_documents(txt)

    # 5. 创建或加载 Chroma 向量数据库
    vector_db = Chroma(
        collection_name="laofangu_knowledge",
        embedding_function=embedding,
        persist_directory="./chroma_db"
    )

    # 只有数据库为空时才执行向量化入库
    if vector_db._collection.count() == 0:
        vector_db.add_documents(split_docs)

    # 6. 创建检索器
    retrieval = vector_db.as_retriever(
        search_kwargs={"k": 3}
    )

    # 7. 定义知识库检索工具
    @tool
    def zq_knowledge_search(query: str) -> str:
        """用于查询个人知识库中的菜谱、食材和烹饪方法。

        Args:
            query: 用户提出的问题。
        """
        print("zq_knowledge_search 工具开始调用")

        docs = retrieval.invoke(query)

        if not docs:
            return "暂无相关资讯"

        content_chunks = []

        for idx, doc in enumerate(docs, 1):
            content_chunks.append(
                f"【片段id{idx}】\n"
                f"数据：{doc.page_content}\n"
                f"来源：{doc.metadata.get('source')}"
            )

        return "\n\n".join(content_chunks)

    # 8. 创建 Agent
    agent = create_agent(
        model=model,
        tools=[zq_knowledge_search]
    )

    return agent


# =========================================================
# 四、初始化 Agent
# =========================================================

try:
    with st.spinner("正在初始化 RAG Agent，请稍候..."):
        agent = init_agent()

    st.success("知识库和 Agent 已准备就绪！")

except Exception as e:
    st.error(f"初始化失败：{str(e)}")
    st.stop()


# =========================================================
# 五、初始化聊天历史
# =========================================================

if "messages" not in st.session_state:
    st.session_state.messages = []


# =========================================================
# 六、显示历史聊天记录
# =========================================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# =========================================================
# 七、接收用户输入
# =========================================================

prompt = st.chat_input("请输入你想查询的问题，例如：红烧肉如何制作？")


if prompt:

    # 显示用户问题
    with st.chat_message("user"):
        st.markdown(prompt)

    # 保存用户问题
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    # 调用 Agent
    with st.chat_message("assistant"):

        with st.spinner("正在检索知识库并生成回答..."):

            try:
                # 将历史对话和当前问题一起交给 Agent
                res = agent.invoke({
                    "messages": st.session_state.messages
                })

                # 获取 Agent 最终回答
                answer = res["messages"][-1].content

                st.markdown(answer)

                # 保存 AI 回答
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as e:
                st.error(f"回答生成失败：{str(e)}")


# =========================================================
# 八、侧边栏
# =========================================================

with st.sidebar:

    st.header("知识库信息")

    st.write("**向量模型：** BGE-M3")
    st.write("**向量数据库：** Chroma")
    st.write("**对话模型：** DeepSeek")
    st.write("**Agent 框架：** LangChain")

    st.divider()

    if st.button("清空聊天记录"):
        st.session_state.messages = []
        st.rerun()
