from langgraph.graph import StateGraph, START, END
from typing import TypedDict
from langchain_deepseek import ChatDeepSeek
from dotenv import load_dotenv


load_dotenv()

class State(TypedDict):
  user_input: str # 用户提出的问题
  result: str # 模型返回的答案
  food: str # 喜欢的食物
  food_approved: bool # 食物是否被批准

model = ChatDeepSeek(
  model="deepseek-flash",
  temperature=0.0,
  max_tokens=None,
  timeout=None,
  max_retries=3,
)

# 构建节点1
def generate_food(state: State) -> State:
  res = model.invoke(f"请生成一些食物,五个,用户输入：{state['user_input']}")
  return {"food": res.content, "result": res.content}

# 构建节点2
def select_food(state: State) -> State:
  has_pork = "猪肉" in state["food"]
  return {"food_approved": has_pork}

# 是否通过
def no_pork(state: State) -> State:
  return {"result": f"生成数据：{state['food']}，没有猪肉"}

def yes_pork(state: State) -> State:
  return {"result": f"生成数据：{state['food']}，有猪肉"}


# 分支检查
def check_food(state: State) -> State:
  if state["food_approved"]:
    return "yes_pork"
  else:
    return "no_pork"

# 构建图
graph = StateGraph(State)

graph.add_node("generate_food", generate_food) # 生成食物
graph.add_node("select_food", select_food) # 选择食物
graph.add_node("no_pork", no_pork) # 没有猪肉
graph.add_node("yes_pork", yes_pork) # 有猪肉

graph.add_edge(START, "generate_food") # 生成食物
graph.add_edge("generate_food", "select_food") # 选择食物

# 分支检查
graph.add_conditional_edges("select_food", check_food)
graph.add_edge("no_pork", END)
graph.add_edge("yes_pork", END)

# 编译图
compiled_graph = graph.compile()

user_input = input("请输入你喜欢的事物：")
output = compiled_graph.invoke({"user_input": user_input})
print(output["result"])
