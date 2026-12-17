import uuid
from pathlib import Path

import streamlit as st

from dotenv import load_dotenv

from langchain_core.documents import Document
from langchain_core.tools import tool

from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings
from langchain_deepseek import ChatDeepSeek

from langchain.agents import create_agent

# LangGraph 会话状态管理
from langgraph.checkpoint.memory import InMemorySaver


# ============================================================
# 一、Streamlit 网页配置
# ============================================================

st.set_page_config(
    page_title="RAG Agent 智能知识库",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 RAG Agent 智能知识库")
st.caption("DeepSeek + Ollama + BGE-M3 + Chroma + LangGraph")

# 项目根目录
BASE_DIR = Path(__file__).resolve().parent

# 加载环境变量
load_dotenv(BASE_DIR / ".env")


# ============================================================
# 二、每个用户创建独立会话
# ============================================================

# 每个 Streamlit 浏览器会话拥有独立的 session_state

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = []


# ============================================================
# 三、加载原始文档
# ============================================================

def load_text(path: str, encoding="utf-8") -> list[Document]:

    with open(path, "r", encoding=encoding) as f:

        return [
            Document(
                page_content=f.read(),
                metadata={
                    "source": path
                }
            )
        ]


# ============================================================
# 四、初始化 RAG Agent
# ============================================================

@st.cache_resource(show_spinner=False)
def init_agent():

    # --------------------------------------------------------
    # 1. 创建 DeepSeek 对话模型
    # --------------------------------------------------------

    model = ChatDeepSeek(
        model="deepseek-flash",
        temperature=0,
        max_retries=2,
        max_tokens=None,
        timeout=None
    )

    # --------------------------------------------------------
    # 2. 创建 Ollama 向量化模型
    # --------------------------------------------------------

    embedding = OllamaEmbeddings(
        model="bge-m3"
    )

    # --------------------------------------------------------
    # 3. 加载原始文档
    # --------------------------------------------------------

    document_path = (
        BASE_DIR / "output" / "laofangu_50_meat_dishes_2.md"
    )

    if not document_path.exists():
        raise FileNotFoundError(
            f"知识库文件不存在：{document_path}"
        )

    txt = load_text(str(document_path))

    # --------------------------------------------------------
    # 4. 文本切分
    # --------------------------------------------------------

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=400,
        chunk_overlap=80
    )

    split_docs = splitter.split_documents(txt)

    # --------------------------------------------------------
    # 5. 创建或加载 Chroma 向量数据库
    # --------------------------------------------------------

    vector_db = Chroma(
        collection_name="laofangu_knowledge",
        embedding_function=embedding,
        persist_directory=str(BASE_DIR / "chroma_db")
    )

    # 如果数据库为空，则执行首次向量化入库
    if vector_db._collection.count() == 0:

        print("正在执行知识库向量化入库...")

        vector_db.add_documents(split_docs)

        print("知识库向量化入库完成！")

    else:

        print("检测到已有向量数据库，直接加载！")

    # --------------------------------------------------------
    # 6. 创建 Retriever
    # --------------------------------------------------------

    retrieval = vector_db.as_retriever(
        search_kwargs={
            "k": 3
        }
    )

    # --------------------------------------------------------
    # 7. 定义知识库检索工具
    # --------------------------------------------------------

    @tool
    def zq_knowledge_search(query: str) -> str:
        """
        用于查询个人菜谱知识库中的信息。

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

    # --------------------------------------------------------
    # 8. 创建 LangGraph Checkpointer
    # --------------------------------------------------------

    # 一个 Checkpointer 可以管理多个 thread_id
    # 每个 thread_id 对应独立的会话状态

    checkpointer = InMemorySaver()

    # --------------------------------------------------------
    # 9. 创建 Agent
    # --------------------------------------------------------

    agent = create_agent(
        model=model,
        tools=[zq_knowledge_search],
        checkpointer=checkpointer
    )

    return agent


# ============================================================
# 五、初始化 Agent
# ============================================================

try:

    with st.spinner("正在初始化 RAG Agent..."):

        agent = init_agent()

    st.success("RAG Agent 初始化成功！")

except Exception as e:

    st.error(f"初始化失败：{str(e)}")

    st.stop()


# ============================================================
# 六、侧边栏：会话管理
# ============================================================

with st.sidebar:

    st.header("💬 会话管理")

    st.caption(
        f"当前会话 ID：{st.session_state.session_id[:12]}..."
    )

    st.divider()

    if st.button(
        "➕ 新建会话",
        use_container_width=True
    ):

        # 生成新的会话 ID
        st.session_state.session_id = str(uuid.uuid4())

        # 清空当前页面聊天记录
        st.session_state.messages = []

        st.rerun()

    if st.button(
        "🗑️ 清空当前聊天",
        use_container_width=True
    ):

        # 清空聊天时也创建新 thread_id
        # 避免旧 Checkpoint 中的历史消息重新出现

        st.session_state.session_id = str(uuid.uuid4())

        st.session_state.messages = []

        st.rerun()

    st.divider()

    st.subheader("知识库配置")

    st.write("**对话模型：** DeepSeek")
    st.write("**向量模型：** BGE-M3")
    st.write("**向量数据库：** Chroma")
    st.write("**Agent 框架：** LangGraph")

    st.divider()

    st.caption("每个浏览器会话拥有独立的聊天上下文。")


# ============================================================
# 七、显示历史聊天记录
# ============================================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# ============================================================
# 八、接收用户提问
# ============================================================

prompt = st.chat_input(
    "请输入你想查询的问题，例如：红烧肉如何制作？"
)


if prompt:

    # --------------------------------------------------------
    # 1. 显示用户问题
    # --------------------------------------------------------

    with st.chat_message("user"):

        st.markdown(prompt)

    # 保存到当前浏览器会话
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    # --------------------------------------------------------
    # 2. 调用 Agent
    # --------------------------------------------------------

    with st.chat_message("assistant"):

        with st.spinner("正在检索知识库并生成回答..."):

            try:

                # 每次只传入当前问题
                # 历史消息由 Checkpointer 根据 thread_id 自动恢复

                res = agent.invoke(

                    {
                        "messages": [
                            ("user", prompt)
                        ]
                    },

                    config={
                        "configurable": {
                            "thread_id": st.session_state.session_id
                        }
                    }

                )

                # ------------------------------------------------
                # 3. 获取最终回答
                # ------------------------------------------------

                answer = res["messages"][-1].content

                # 处理普通文本回答
                if isinstance(answer, str):

                    answer_text = answer

                # 兼容部分多模态消息内容
                elif isinstance(answer, list):

                    answer_text = "\n".join(
                        item.get("text", "")
                        for item in answer
                        if isinstance(item, dict)
                        and item.get("type") == "text"
                    )

                else:

                    answer_text = str(answer)

                # ------------------------------------------------
                # 4. 显示 AI 回答
                # ------------------------------------------------

                st.markdown(answer_text)

                # 保存当前浏览器的聊天记录
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer_text
                })

            except Exception as e:

                st.error(f"回答生成失败：{str(e)}")