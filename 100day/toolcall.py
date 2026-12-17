import serpapi
import os
from dotenv import load_dotenv
from langchain.tools import tool #引入工具
import data


load_dotenv()

@tool #增加注解
def web_search(query):

  """【联网搜索工具】
  只有在你不知道答案的时候去调用，如果知道直接回答
  args:
    query:查询字符串
  """
  #上面这一段docstring 会被传入工具的 desc 工具会根据这个提示自主选择是否调用这个方法
  
  # 获取 SerpApi API Key
  serp_api_key = os.getenv("SERP_API_KEY")

  # 创建 SerpApi 客户端
  client = serpapi.Client(serp_api_key)

  # 执行搜索
  results = client.search({
    "q": query, # 搜索查询
    "engine": "google", # 搜索引擎
    "location": "United States", # 搜索位置
    "google_domain": "google.com", # 搜索域名
    "gl": "cn", # 国家编码
    "hl": "zh-cn", # 语言编码
  }) 

  # 返回搜索结果
  res = results["organic_results"] if "organic_results" in results else []

  items = []
  for item in res:
    items.append({
      "title": item.get("title", ""),
      "link": item.get("link", ""),
      "snippet": item.get("snippet", "")
    })
  print("触发了联网搜索工具",query)
  return str(items)





@tool
def find_user(name: str):
  """该函数用于查找用户信息
    args:
        name 用户名称
    """

  print("触发了查找用户工具",name)
  for user in data.list:
    if user["name"] == name:
      print("触发了查找用户工具",name)
      return str(user)
  return "未找到该用户"