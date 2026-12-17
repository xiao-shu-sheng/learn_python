from pathlib import Path
from dotenv import load_dotenv
from langchain_deepseek import ChatDeepSeek
from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend

load_dotenv()
_resolve = Path.resolve
# Windows 并行创建目录是，resolve()，有时会留下\\?\前缀，和普通路径一比就被判成越界
# mac一般不会有问题，如果出现问题windows/mac添加下面的代码即可
def _resolve_without_profix(self, strict=False):
  path = _resolve(self, strict=strict)
  text = str(path)
  if text.startswith('\\\\?\\'):
    text = '\\\\' + text[8:] if text.startswith("\\\\?\\UNC\\") else text[4:]
    return Path(text)
  return path

Path.resolve = _resolve_without_profix

work_dir = Path("./agent_workspace")

print(work_dir.resolve())
work_dir.mkdir(exist_ok=True)

model = ChatDeepSeek(
  model="deepseek-flash",
  temperature=0,
  max_retries=3,
  max_tokens=None,
  timeout=None
)

deep_agent = create_deep_agent(
  model=model,
  system_prompt="使用内置工具实现用户提出的问题",
  backend=FilesystemBackend(
    root_dir=work_dir,
    virtual_mode=True
  )
)

stream = deep_agent.stream(
  {"messages": [('user', '请帮我生成一个vue todo的项目')]},
  version='v2',
  stream_model=['messages', 'updates']
)

for chunk in stream:
  if 'messages' in chunk['type']:
    msg, meta = chunk['data']
    print(msg.content, end='', flush=True)