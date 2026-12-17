# state->node->edge
import os
from langgraph.graph import StateGraph, START, END
from langchain_deepseek import ChatDeepSeek
from typing import TypedDict
from dotenv import load_dotenv
from langgraph.graph import StateGraph, START, END
from langgraph.types import Command, interrupt
from langgraph.checkpoint.memory import InMemorySaver

load_dotenv()

model = ChatDeepSeek(
  model="deepseek-flash",
  temperature=0.0,
  max_tokens=None,
  timeout=None,
  max_retries=3,
)

class State(TypedDict):
  user_input: str
  code_content: str
  approved: bool
  file_path: str


# 创建节点node-1
def generate_code_and_save_node(state: State) -> State:
  user_input = state["user_input"]
  res = model.invoke(
    f"请根据用户描述生成代码{user_input},只生成代码，不要md格式，纯代码，你不要返回md格式啊"
  )
  code = res.content.strip()
  save_path = './output/demo.py'
  # 中断发起审批
  return {"code_content": code, "file_path": save_path}

def approved(state: State) -> State:
  save_path = state["file_path"]
  code = state["code_content"]
  payload = interrupt(
    {
      "type": "code_file_approval",
      "file_path": save_path,
      "code": code
    }
  )

  if payload is True:
    os.makedirs('./output', exist_ok=True)
    with open(save_path, 'w', encoding='utf-8') as f:
      f.write(code)
    return {"code_content": code, "file_path": save_path, "approved": True}
  else:
    return {"code_content": code, "file_path": '', "approved": False}

builder = StateGraph(State)
builder.add_node('code_work', generate_code_and_save_node)
builder.add_node("approved", approved)
builder.add_edge(START, "code_work")
builder.add_edge("code_work", "approved")

graph = builder.compile(checkpointer=InMemorySaver())

config = {
  "configurable": {
    "thread_id": "code_terminal_1"
  }
}

chat = input("请输入你要创作的代码: ")
result = graph.invoke(
 {
    "user_input": chat,
    "code_content": "", 
    "approved": False, 
    "file_path": ""
  }, config
)
state = graph.get_state(config)

while True:
  state = graph.get_state(config)
  if not state.next:
    break

  interrupt_data = state.tasks[0].interrupts[0].value
  print("\n ======带人工审批======")
  print(f"文件路径：{interrupt_data['file_path']}")
  print("----------------代码预览----------------")
  print(interrupt_data["code"])
  print("----------------------------------------")

  ans = input("是否允许创建并写入文件？【y / n】：").strip().lower()
  if ans == 'y':
    resume_value = True
  else:
    resume_value = False

  # 用终端输入的结果恢复图
  result = graph.invoke(Command(resume=resume_value), config)

print("\n===== 流程结束，最终状态 =====")
print(result)
