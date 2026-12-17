# Windows：必须先 import torch，再 import docling，否则可能 c10.dll 报错
import torch
from langchain_docling.loader import DoclingLoader, ExportType

FILE_PATH='17.pdf'

# load(): 一次性拿到全部块(列表)
# lazy_load(): 边解析边返回，大文件更省内存

# -------------------------------------------------------------------------------------
# 默认 export_type=DOC_CHUNKS：加载后按语义/结构切成多块（适合 RAG）
# loader = DoclingLoader(file_path=FILE_PATH)
# documents = loader.load()

# print(f"共 {len(documents)} 个文本块")

# # 只看前 2 块正文，避免整本书刷屏
# for i, doc in enumerate(documents[:2]):
#   print(f"\n===== 第 {i+1} 块 =====")
#   print(doc.page_content[:300])
#   print("metadata keys:", list(doc.metadata.keys()))
# -------------------------------------------------------------------------------------



# -------------------------------------------------------------------------------------
# 切块：多块document对象,适合向量搜索
# chunks = DoclingLoader(
#   file_path=FILE_PATH,
#   export_type=ExportType.DOC_CHUNKS,
# ).lazy_load()

# for i, chunk in enumerate(chunks[:2]):
#   print(f"\n===== 第 {i+1} 块 =====")
#   print(chunk.page_content[:300])
#   print("metadata keys:", list(chunk.metadata.keys()))
# -------------------------------------------------------------------------------------



# -------------------------------------------------------------------------------------
# 切块：更接近大段文本，适合摘要或者通读
chunks = DoclingLoader(
  file_path=FILE_PATH,
  export_type=ExportType.MARKDOWN,
).lazy_load()

for i, chunk in enumerate(chunks[:2]):
  print(f"\n===== 第 {i+1} 块 =====")
  print(chunk.page_content[:300])
  print("metadata keys:", list(chunk.metadata.keys()))
# -------------------------------------------------------------------------------------