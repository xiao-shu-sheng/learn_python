# RAG
# retrieval: 检索（从知识库/向量库找相关片段）
# augmented: 增强（把找到的内容拼进提示词(prompt)）
# generation: 生成（大模型基于上下文输出答案）

# 检索：从预先建好的向量数据库中，根据用户的提问查找和问题相关的数据，这样做主要是为了避免AI幻觉，瞎编等问题
# 增强：把检索到的内容返还给大模型，附加到提示词给大模型，这样就不用让大模型瞎想了，只回答有意义且正确的答案
# 生成：大模型读取[参考资料+问题]，理解信息之后，整理、组织语言，输出通顺的回答

# 向量库：简单来说将一段文本编程一串数字，这串数字就是向量，something likes
# 苹果手机: [0.82, 0.31]
# iPhone: [0.80, 0.33]
# 今天天气不错：[-0.15, 0.91]
# 计算欧式距离或者余弦相似度
# "苹果手机" vs "iPhone"：距离很近，余弦相似度接近 1。虽然字面完全不同，但语义指向同一事物
# "苹果手机" vs "今天天气不错"：距离很远，余弦相似度接近 0。语义无关
# 语义相近不等于字面相近，但也不总是"越近越好"。比如"苹果手机"和"苹果公司"语义相关但不等同；
# "退款"和"退货"相近但有区别。嵌入模型的质量决定了这些细微差别能否被区分——这也是为什么选嵌入模型比选向量库更影响检索效果
# 根据上面的结论来看，越相近的语义，向量也就越相近，当用户问问题的时候，把问题转成向量，在向量数据库搜索，召唤距离最近的几个向量，就是向量检索

# 构建RAG流程
# Document load(文档加载)-->Text split(文本分割)-->Embedding(向量化)-->Vector store(向量存储)-->Retrieval + Generation(检索+生成)

# 加载文档：这里的文档可以是txt、md、PDF、Excel、Word以及代码类ts、py、java、go等其他语言，在线网页html、邮件、图片等


# from langchain_core.documents import Document
# from langchain_text_splitters import RecursiveCharacterTextSplitter


# RecursiveCharacterTextSplitter/递归字符文本分割器：普通字符分割，子按照一个间隔符切，不会递归，容易打断句子，很少用
# TokenTextSplitter：按照token切割，适合严格控制LLM输入token上限
# PythonCodeTextSplitter；专门切割代码，按照函数、类、注释分割

# def load_text(path:str, encoding='utf-8')->list[Document]:
#   with open(path, 'r', encoding=encoding) as f:
#     return [
#       Document(
#         page_content=f.read(), # 内容模块
#         metadata={'source': path} # 自定义元数据，内容随便定义，定义了来源方便ai引用
#       )
#     ]

# text = load_text('一枝花.txt')
# chunk_size=500 每段文本的最大字符数。注意是"最多"，不是"恰好"。切分器会优先在段落、句子等自然边界处断开，只有找不到合适边界时才硬切到 500
# chunk_overlap=80 相邻两段之间重叠 80 字符。目的是防止一句话被切断后，上下文信息在边界处丢失。重叠部分让检索时更容易命中跨边界的语义
# splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=80)
# split_doc = splitter.split_documents(text)

# for i, doc in enumerate(split_doc):
#   print(f"===== 片段 {i+1} =====")
#   print("page_content:", doc.page_content)
#   print("metadata:", doc.metadata)
#   print("长度:", len(doc.page_content))
#   print()

