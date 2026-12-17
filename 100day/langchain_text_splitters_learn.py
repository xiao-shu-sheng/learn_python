from langchain_text_splitters import RecursiveCharacterTextSplitter


# 随机示例长文本（演示切片，不依赖 PDF）
text = """
小满科技成立于2020年，总部在艾欧尼亚，主营智能客服与知识库产品。
公司核心产品包括：对话机器人、文档问答、工单助手。目前服务客户超过300家。

产品手册指出：接入前需准备 API Key、知识库文档、以及业务常见问题清单。
推荐先上传 PDF 或 Markdown，系统会自动完成加载与切片，再写入向量库。

常见问题一：如何减少幻觉？答案是优先使用企业私有知识库，并开启引用来源展示。
常见问题二：支持哪些文件？目前支持 PDF、DOCX、PPTX、HTML、TXT。
常见问题三：切片大小怎么选？一般中文场景 chunk_size 建议 300 到 800，并设置适量 overlap。

销售话术：我们的方案可在一周内上线，支持私有化部署，数据不出企业内网。
技术支持工作日 9:00-18:00 在线，紧急故障可拨打值班电话。

未来规划包括多模态检索、表格增强解析，以及与企业内部 IM 打通。
"""

splitter = RecursiveCharacterTextSplitter(
  chunk_size=100, # 每个块的大小
  chunk_overlap=20, # 每个块的 overlap 大小
)

chunks = splitter.create_documents([text])

print("chunk_size:", chunks[0].page_content)
print("text splitter块数:", len(chunks))

for i, chunk in enumerate(chunks):
    print(f"\n===== 第 {i+1} 块 =====")
    print(chunk.page_content)