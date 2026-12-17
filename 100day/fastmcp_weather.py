import requests
from fastmcp import FastMCP

mcp = FastMCP("天气预报")

@mcp.tool()
def get_weather(lat: float, lgt: float):
  """
  根据经纬度获取当前的气温
  lat 维度
  lgt 经度
  """
  params = {"latitude": lat, "longitude": lgt, "current": "temperature_2m"}
  res = requests.get(
    url='https://api.open-meteo.com/v1/forecast',params=params,timeout=20
  )
  return res.json()

@mcp.resource("weather://data")
def weather_resource()->str:
  """天气说明文档资源"""
  return """
  这个MCP服务提供天气查询工具get_weather
  参数：
    lat: 维度 float
    lgt: 经度 float
  返回open-meteo原始天气json数据
  """

mcp.run(transport="http", port=8000)