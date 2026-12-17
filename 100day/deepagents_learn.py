from dotenv import load_dotenv
from langchain_deepseek import ChatDeepSeek
from deepagents import create_deep_agent

load_dotenv()

model = ChatDeepSeek(
  model='deepseek-flash',
  temperature=0,
  max_retries=3,
  max_tokens=None,
  timeout=None,
)

# 设置流式输出模式
# message： llm原生token 流式，打字机效果，突出内容：（AIMessageChunk, metadata）元组
# 每一个token片段都会吐出来，更加精细化，文件写入这些节点逻辑本身不会触发这个流，只有大模型
# 输出文字的时候才走这个

# updates: 节点跑完之后，推送状态变更，一个检点执行完毕之后才推一次，不是字节流，节点内容跑多久
# 都不会中间吐，节点结束才会推送更新

# custom: 自己在节点内部主动往外部推送自定义事件，完全自由，自定义返回内容

deep_agent = create_deep_agent(model=model)

stream = deep_agent.stream(
  {'messages': [('user', '请帮我生成一个vue todo项目')]},
  version='v2', # 控制输出的格式化内容 使用v2最新版本
  stream_model=['messages', 'updates'] # 返回消息
  # messages 打字机效果输出
  # updates 完整输出
)

for chunk in stream:
  if 'messages' in chunk['type']:
    msg,meta = chunk['data'] #返回的元组 第一个是消息实例 第二个是元信息 字典
    print(msg.content, end='', flush=True)



# deepagent内置了一套虚拟文件工具：ls/read_file/write_file/edit_file/glob, backend决定这些工具读写到哪里，有上面路径校验规则

# Backend                                 存储位置                             持久化                                 特点与适用场景
# StateBackend                       内存(图里的state)                  ❌线程内，重启丢失                默认，快速测试，文件只存在当前agent会话里，不会落盘
# FilesystemBackend                  本地真实磁盘文件                    持久化，进程重启还在              写真实项目代码，适合写前端，脚本，重构代码
# PersistentBackend/StoreBackend     KV存储(postgres/redis/s3)          跨进程多用户共享                  云端服务，多agent，线上
# CompositeBankend                    按路径前缀路由到不同backend         看路由配置                        混合模式：比如/memories/持久化存储库
