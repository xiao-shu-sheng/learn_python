import time 
from langchain_core.globals import set_llm_cache
from langchain_redis import RedisCache
from langchain_deepseek import ChatDeepSeek
from dotenv import load_dotenv

load_dotenv()

redis_cache = RedisCache(
  redis_client="redis://127.0.0.1:6379/0",
  ttl=3600
)

set_llm_cache(redis_cache)
