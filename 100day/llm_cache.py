from langchain_core.caches import InMemoryCache
from dotenv import load_dotenv
import time
from langchain_deepseek import ChatDeepSeek
from langchain_core.globals import set_llm_cache  # 内存缓存：开发测试阶段使用，进程一关就没有了




load_dotenv()
# 启用全局缓存
set_llm_cache(InMemoryCache())

model = ChatDeepSeek(
  model="deepseek-flash",
  temperature=1.3, # 控制内容输出
  max_tokens=None, # 最大输出长度，默认无限制
  timeout=None, # 请求超时时间，默认无限制
  max_retries=3,
)

start_time = time.time()
res = model.invoke("你知道阿拉斯加帝王蟹吗？")

print(res.content,"\n耗时",time.time() - start_time)

start_time = time.time()
res2 = model.invoke("你知道阿拉斯加帝王蟹吗？")

print(res2.content,"\n耗时",time.time() - start_time)