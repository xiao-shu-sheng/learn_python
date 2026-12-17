from matplotlib.cm import pink_r
import asyncio
import time
from contextvars import ContextVar
import heapq
import itertools
from collections import Counter


# def greet(name, age, hobby='喜欢看美女'):
#   print(f"{name}今年{age}岁了啊，听说你喜欢{hobby}?")

# greet("阿强", 18)


# add = lambda a, b: a+b+a*b
# print(add(11,11))

# scores = [("晓婉", 98), ("橘子", 18), ("晓雪", 99)]

# scores.sort(key=lambda item: item[-1])

# print(scores)

# total = lambda item: sum(score for _, score in item)
# print(total(scores))


# 同步：代码从上往下执行，按照顺序执行
# 异步：把“未来才完成”的操作表示出来，等待时可以让出执行权
# 并发：多个任务在一段时间内交替推进，不要求同一时间一起执行
# 并行：多个任务在同一时刻真正同时执行，通常需要多个执行单元

#  async将函数变为携程对象
# async def main():
#   print("A")

# asyncio.run(main())

# python的可等待对象主要有三类：携程，task,Future,日常业务代码最长接触前两种；Future偏底层
# 通常由库和asyncio自己管理

# 事件循环采用协作式调度，一个task遇到暂时无法完成的异步操作时，可以挂起，事件循环再去推动其他task
# 通过sayncio.TaskGroup()创建一个任务组管理器，把多个异步任务放进一个组，统一处理，统一启动



# async def foo(tg:asyncio.TaskGroup):
#   print('start')
#   await asyncio.sleep(1) # 等待1秒
#   print('end')

# async def bar(tg:asyncio.TaskGroup):
#   print('exec')

# async def main():
#   async with asyncio.TaskGroup() as tg:
#     tg.create_task(foo(tg))
#     tg.create_task(bar(tg))

# asyncio.run(main())

# async def mm_slow_download() -> None:
#   try:
#     print('开始一个需要5秒的下载')
#     await asyncio.sleep(5)
#   except asyncio.CancelledError: # 任务取消枚举
#     print('收到取消通知，准备收尾')
#     raise # 清理后继续传播，别把取消吞掉
#   finally:
#     print('关闭连接，释放资源')

# async def main() -> None:
#   try:
#     async with asyncio.timeout(1):
#       await mm_slow_download()
#   except TimeoutError:
#     print('超过一秒，按超时处理')

# asyncio.run(main())


# async def he yield的函数时异步生成器函数
# 每次async for请求下一项时，它执行到下一个yield，而不是把所有数据装进列表
# async def mm_msg_stream():
#   for msg in ["第一段","第二段","第三段"]:
#     await asyncio.sleep(0.5)
#     yield msg

# async def main() -> None:
#   async for msg in mm_msg_stream():
#     print(msg)

# asyncio.run(main())

# 异步上下文管理器：进入和退出都可以await
# self: 实例本身，和普通方法里 的self一样，代表socket
# exc_type：异常类型，如果上下文里没有报错，就是None，报错了就是ZeroDivisionError、ValueError这类异常
# exc_tb：traceback追踪对象，保存报错的行号、调用栈信息、用来打印报错堆栈。没有报错就是None
# __aenter__(): 负责异步获取资源，__aexit__(): 负责异步清理。


# class SaoConnection:
#   async def __aenter__(self): # 进入上下文时执行
#     await asyncio.sleep(1)
#     print('建立连接')
#     return self

#   async def send(self, message: str) -> None:
#     await asyncio.sleep(1)
#     print(f'发送消息：{message}')

#   async def __aexit__(self, exc_type, exc_val, exc_tb): # 退出上下文时执行
#     await asyncio.sleep(1)
#     print('关闭连接') # __aexit__不返回True，业务异常仍会继续向外传播，不会被吞掉

# async def main() -> None:
#   async with SaoConnection() as conn:
#     await conn.send('bitch or slut, 你好骚啊')


# asyncio.run(main())


# asyncio.to_thread():把同步阻塞调用移除事件循环

# def read_slut_sync()->str:
#   time.sleep(1)
#   return "同步读取数据完成"

# async def main() -> None:
#   start = time.perf_counter()

#   async with asyncio.TaskGroup() as tg:

#     sync_task = tg.create_task(asyncio.to_thread(read_slut_sync))

#     async_task = tg.create_task(
#       asyncio.sleep(1, result="异步任务完成")
#     )

#   print(sync_task.result())
#   print(async_task.result())

#   print(f"总耗时: {time.perf_counter() - start}")

# asyncio.run(main())

# 前端node.js可以用AsyncLocalStorage保存请求上下文，python对应常用工具是contextvars。
# Task创建时会复制上下文，适合保存request_id、当前用户、链路追踪信息

# current_bitch = ContextVar("current_bitch")

# async def handle_bitch(name: str) -> None:
#   token = current_bitch.set(name)

#   try:
#     await asyncio.sleep(1)
#     print(f"当前处理人: {current_bitch.get()}")
#   finally:
#     current_bitch.reset(token)

# async def main():
#   async with asyncio.TaskGroup() as tg:
#     await tg.create_task(handle_bitch("泰勒.斯威夫特"))
#     await tg.create_task(handle_bitch("安吉丽娜.朱莉"))

# asyncio.run(main())


# JavaScript                     python asyncio                      最重要的差别
# async函数调用后立即开始        async def调用后得到协程对象         python默认尚未执行函数体
# Promise                        Coroutine/Task/Future               协程时待执行计算，Task是已调度任务，Future偏底层结果容器
# Promise.all()                  TaskGroup/gather()                  TaskGroup失败会取消其余任务，gather默认不会
# Promise.race()                 asyncio.wait()                      python wait()返回done/pending集合，剩余任务仍需处理，race()返回第一个完成任务
# 按完成顺序处理多个promise      as_completed()                      3.13+可直接async for迭代,不会自动取消剩余任务，3.12及以前需要手动迭代
# AbortController                Task.cancel()                       协作式取消，要清理资源并继续传播CancelledError异常，gather()可传入cancel_futures=True取消所有任务
# AbortSignal.timeout()          asyncio.timeout()                   Python 用异步上下文管理器限定代码块时限,3.11+可直接async with使用，3.10及以前需要asyncio.wait_for()包装
# p-limit                        asyncio.Semaphore()                 限制同一时刻进入临界区的任务数
# for await ...of                async for ...                       逐项等待异步数据，而不是一次性收集完整列表
# AsyncLocalStorage              contextvars                         让并发请求持有各自的上下文



# list = [34, 25, 12, 99, 87, 63, 58, 78, 88, 92]
# list2 = [
#   {'name': 'IBM', 'shares': 100, 'price': 91.1},
#   {'name': 'AAPL', 'shares': 50, 'price': 543.22},
#   {'name': 'FB', 'shares': 200, 'price': 21.09},
#   {'name': 'HPQ', 'shares': 35, 'price': 31.75},
#   {'name': 'YHOO', 'shares': 45, 'price': 16.35},
#   {'name': 'ACME', 'shares': 75, 'price': 115.65}
# ]

# print(heapq.nlargest(1, list))
# print(heapq.nsmallest(3, list))
# print(heapq.nlargest(1, list2, key=lambda x: x['price']))
# print(heapq.nlargest(2, list2, key=lambda x: x['shares']))



# 产生ABCD的全排列 A₄⁴
# a = itertools.permutations('ABCD')
# print(list(a))

# 产生ABCDE的五选三组合 C₅³，分子从 5 开始往下连乘 3 个数，分母从 3 开始往下连乘到 1
# a = itertools.combinations('ABCDE', 3)
# print(list(a))

# 产生ABCD和123的笛卡尔积 A*B={（a,b) | a∈A且b∈B}
# a = itertools.product('ABCD', '123')
# print(list(a))

# 产生ABC的无限循环序列：在没有停止条件或显式设定位永久重复时，不断重复执行的指令、数据或动画序列
# itertools.cycle(('A', 'B', 'C'))


# collections
# words = [
#   'look', 'into', 'my', 'eyes', 'look', 'into', 'my', 'eyes',
#   'the', 'eyes', 'the', 'eyes', 'the', 'eyes', 'not', 'around',
#   'the', 'eyes', "don't", 'look', 'around', 'the', 'eyes',
#   'look', 'into', 'my', 'eyes', "you're", 'under'
# ]

# counter = Counter(words)
# print(counter.most_common(3))



# 简单排序算法
# def select_sort(items, comp=lambda x,y: x<y):
#   """简单排序"""
#   items = items[:] # create a shallow copy of the list
#   for i in range(len(items) - 1):
#     min_index = i
#     for j in range(i+1, len(items)):
#       if comp(items[j], items[min_index]):
#         min_index = j
#     items[i], items[min_index] = items[min_index], items[i]
#   return items


# list = [96,63,102,15,21,76,389]
# list2 = select_sort(list)
# print(list2)

# 冒泡排序(bubble sort)
# 通过重复的遍历待排序的列表，比较相邻的元素并交换它们的位置来实现排序
# 算法步骤
# 比较相邻元素：从列表的第一个元素开始比较相邻的两个元素
# 交换位置：如果前一个元素比后一个元素大，则交换它们的位置
# 重复遍历：对列表中的每一对相邻元素重复上述操作，直到末尾，这样最大的元素会被冒泡到列表的最后
# 缩小范围：忽略已经排好的最后一个元素，重复上述步骤，直到整个列表排序完成
# def bubble_sort(items, comp=lambda x,y: x>y):
#   items = items[:] # create a shallow copy of the list
#   for i in range(len(items)-1):
#     swapped = False
#     for j in range(len(items)-1-i):
#       if comp(items[j], items[j+1]):
#         items[j], items[j+1] = items[j+1], items[j]
#         swapped = True
#       if not swapped:
#         break
#   return items

# 搅拌排序/双向冒泡排序(cocktail shaker sort)
# 是冒泡排序的一种改进算法。它通过交替进行从左到右和从右到左的遍历，使较大的元素向右移动，较小的元素向左移动，从而提高排序效率
# 算法步骤
# 正向比较：从列表的第一个元素开始，从左向右依次比较相邻的两个元素
# 正向交换：如果前一个元素比后一个元素大，则交换它们的位置，使较大的元素逐渐向列表右侧移动
# 缩小右侧范围：完成一次从左向右的遍历后，最大的元素会被移动到列表的末尾，将其视为已排序元素，缩小下一轮的排序范围
# 反向比较：从列表的右侧开始，从右向左一次比较相邻的两个元素
# 反向交换：如果前一个元素比后一个元素大，则交换它们的位置，使较小的元素逐渐向列表左侧移动
# 缩小左侧范围：完成一次从右向左的遍历后，最小的元素会被移动到列表的开头，将其视为已排序元素，缩小下一轮的排序范围
# 重复双向遍历：重复伤处正向遍历及反向遍历的过程，每轮分别将当前排序部分的最大元素移动到右侧，将最小的元素移动到左侧
# 判断排序完成：如果某一路遍历过程中没有发生任何元素交换，说明列表已经有序，提前结束排序，或者当左右边界相遇时，排序完成
# def cocktail_sort(items, comp):
#   items = items[:]

#   for i in range(len(items) -1):
#     swapped = False

#     # 正向遍历：将较大的元素移动到右侧
#     for j in range(len(items)-1-i):
#       if(comp(items[j], items[j+1])):
#         items[j], items[j+1] = items[j+1], items[j]
#         swapped=True

#     # 如果正向遍历没有发生交换，排序完成
#     if not swapped:
#       break

#     # 反向遍历
#     # range(start, stop, step)
#     # start	len(items)-2-i	反向遍历的起点（靠右）
#     # stop	i	停止位置（不包含），靠左
#     # step	-1	从右往左，每次减 1
#     for j in range(len(items)-1-i-1, i, -1):
#       if(comp(items[j-1], items[j])):
#         items[j-1], items[j] = items[j], items[j-1]
#         swapped=True

#     # 如果反向遍历没有发生交换，排序完成
#     if not swapped:
#       break

#   return items


# 归并排序: 归并排序采用的是分治思想（Divide and Conquer），整个过程分为两个主要阶段
# 拆分阶段（Divide）： 将一个无序列表不断从中间拆分成左右两个子列表，直到每个子列表只剩下一个元素
# 合并阶段（Merge）： 将拆分得到的单元素子列表两两合并，每次合并都按照指定的比较规则排列元素，最终得到一个完整的有序列表
# 归并操作时归并排序算法的核心步骤。它通常用于将两个已经有序的子列表合并成一个更大的有序列表  
# 它采用双指针的方式，分别指向两个列表当前尚未处理的元素，通过比较两个元素的大小，
# 将符合排序规则的元素依次添加到新列表中，最终得到一个完整的有序列表
# 算法步骤
# 第一阶段：启动归并排序（merge_sort）
# 1. 初始化新列表：创建一个空列表items，用于存放合并后的有序元素;
# 接收待排序列表： 接收需要排序的列表 items，默认比较函数为 lambda x, y: x < y，表示升序排序。
# 2. 转换列表： 使用 list(items) 将传入的数据转换成一个新的列表，避免直接修改原始列表
# 3. 调用递归函数： 将新的列表和比较函数 comp 传递给 _merge_sort()，开始归并排序
# 第二阶段：递归拆分列表（_merge_sort）
# 1. 判断递归终止条件： 判断列表长度是否小于 2。如果列表长度为 0 或 1，说明列表已经有序，直接返回该列表。
# 2. 计算中间位置： 使用 len(items) // 2 计算列表的中间索引，将列表拆分为左右两个部分。
# 3. 拆分左侧列表： 使用 items[:mid] 获取左侧子列表，并递归调用 _merge_sort()，继续拆分左侧列表。
# 4. 拆分右侧列表： 使用 items[mid:] 获取右侧子列表，并递归调用 _merge_sort()，继续拆分右侧列表。
# 5. 递归返回： 当左右子列表都拆分到只剩一个元素时，递归终止，开始逐层返回已经有序的子列表。

# 初始化双指针：定义有两个索引变量index1和index2,分别指向两个有序列表items1和items2的第一个元素，初始值均为0
# 判断遍历条件：使用while循环判断两个指针是否都没有到达各自列表的末尾，只要两个列表都还有未处理的元素就继续比较
# 比较当前元素：使用比较函数comp比较两个列表当前指针所指向的元素：如果comp(items1[index1], items2[index2])返
# 回True，则说明items1当前元素应该优先放入新的列表，否则将item2当前元素放入新的列表
# 添加元素并移动指针：将比较后符合排序规则的元素添加到新的列表items中，同时将对应列表的指针指向后移以为，准备比较
# 下一个元素
# 处理第一个列表的剩余元素：当items2中的所有元素全部处理完毕，或者items1中的所有元素全部处理完毕时，while循环
# 结束。如果items1中还有剩余元素，则使用切片items1[index1:]将其添加到新列表中
# 处理第二个列表的剩余元素： 如果 items2 还有剩余元素，则使用切片 items2[index2:] 将其全部添加到新列表中
# 返回合并结果： 返回新列表 items，此时两个有序列表已经合并成一个完整的有序列表。
# 示意图：100day\images\merge_sort_split.png；100day\images\merge_sort_merge.png

# def merge(items1,items2,comp=lambda x,y: x < y):
#   """
#   合并（将两个有序的列表合并成一个有序的列表）

#   归并排序（Merge Sort）的核心操作。
#   通过双指针分别遍历两个有序列表，
#   每次选择符合排序规则的较小元素放入新列表。
#   """

#   # 初始化一个空列表，用于存放合并后的有序元素
#   items =[]
#   # 初始化双指针
#   # index1：指向 items1 当前待比较的元素
#   # index2：指向 items2 当前待比较的元素
#   index1, index2 = 0, 0
#   # 双指针遍历：
#   # 当两个列表都还有未处理的元素时，继续循环
#   while index1 < len(items1) and index2 < len(items2):
#     # 比较两个列表当前指针所指向的元素
#     if comp(items1[index1], index2[index2]):
#       # 如果items1当前元素符合排序规则，则将其添加到新的列表中
#       items.append(items1[index1])
#       # items1的指针向后移动一位
#       index1+=1
#     else:
#       # 如果items1当前元素符合排序规则，则将其添加到新的列表中
#       items.append(items2[index2])
#       # items1的指针向后移动一位
#       index2+=1

#   # 处理 items1 中剩余的元素
#   # 如果 items1 还有未处理的元素，则全部追加到新列表中
#   items += items1[index1:]

# def merge_sort(items, comp=lambda x, y: x < y):
#   # 将传入的数据转换为列表
#   # list(items) 会创建一个新的列表，避免直接修改原始列表
#   # 将列表和比较函数传递给递归排序函数
#   return _merge_sort(list(items), comp)

# def _merge_sort(items, comp):
#   """归并排序"""

#   # 判断递归终止条件
#   # 如果列表长度小于 2，说明列表只有 0 个或 1 个元素
#   # 此时列表已经有序，不需要继续拆分，直接返回

#   if len(items) < 2:
#     return items
#   # 计算列表的中间索引
#   # 使用整除运算 //，将列表拆分成左右两个部分
#   mid = len(items) // 2
#   # 拆分左侧子列表
#   # items[:mid] 获取从索引 0 到 mid（不包含 mid）的元素
#   # 递归调用 _merge_sort()，继续拆分左侧子列表
#   # 直到满足递归终止条件，再逐层返回有序结果
#   left = _merge_sort(items[:mid], comp)
#   # 拆分右侧子列表
#   # items[mid:] 获取从索引 mid 开始到列表末尾的元素
#   # 递归调用 _merge_sort()，继续拆分右侧子列表
#   # 直到满足递归终止条件，再逐层返回有序结果
#   right = _merge_sort(items[mid:], comp)
#   # 合并左右两个已经排好序的子列表
#   # 调用 merge()，通过双指针比较两个子列表中的元素
#   # 将符合排序规则的元素依次放入新列表
#   # 返回合并后的有序列表
#   return merge(left, right, comp)

# 穷举法例子：百钱百鸡和五人分鱼。
# 公鸡5元一只 母鸡3元一只 小鸡1元三只
# 用100元买100只鸡 问公鸡/母鸡/小鸡各多少只
# for x in range(20):
#   for y in range(33):
#     z = 100 - x - y
#     if 5 * x + 3 * y + z // 3 == 100 and z % 3 == 0:
#       print(x, y, z)

# A、B、C、D、E五人在某天夜里合伙捕鱼 最后疲惫不堪各自睡觉
# 第二天A第一个醒来 他将鱼分为5份 扔掉多余的1条 拿走自己的一份
# B第二个醒来 也将鱼分为5份 扔掉多余的1条 拿走自己的一份
# 然后C、D、E依次醒来也按同样的方式分鱼 问他们至少捕了多少条鱼
# fish = 6
# while True:
#   total = fish
#   enough = True
#   for _ in range(5):
#     if (total - 1) % 5 == 0:
#       total = (total - 1) // 5 * 4
#     else:
#       enough = False
#       break
#   if enough:
#     print(fish)
#     break
#   fish += 5


# 将函数视为“一等公民”
# 函数可以赋值给变量
# 函数可以作为函数的参数
# 函数可以作为函数的返回值
# Python搜索变量的LEGB顺序（Local >>> Embedded >>> Global >>> Built-in）

# 装饰器（Decorator）是 Python 中的一种高级特性，本质上是一个接收函数作为参数
# 并返回新函数的高阶函数。它允许在不修改原函数代码的前提下，为函数"动态地"添加额外功能。

# 装饰器的核心价值：
# 代码复用：把通用逻辑（日志、计时、鉴权、缓存）抽离出来

# 关注点分离：业务逻辑与横切关注点解耦

# 可读性：用 @ 语法糖让功能声明一目了然
# 装饰器的本质：理解装饰器的关键是记住：装饰器就是一个函数，@ 只是语法糖。

# 写法一：使用 @ 语法糖
# @my_decorator
# def say_hello():
#   print("hello")

# # 写法二：等价于手动调用
# say_hello = my_decorator(say_hello)


# 外层函数 log_decorator 接收被装饰函数 func
# 内层函数 wrapper 用 *args, **kwargs 接收任意参数，保证被装饰函数的通用性
# wrapper 中先执行附加逻辑，再调用原函数，最后返回结果
# 装饰器返回 wrapper 函数对象
# def log_decorator(func):
#   def wrapper(*args, **kwargs):
#     print(f"调用函数：{func.__name__}")
#     result = func(*args, **kwargs)
#     print(f"函数{func.__name__}执行完毕")
#     return result
#   return wrapper

# @log_decorator
# def add(a, b):
#   return a+b

# print(add(6, 1))


# 直接用 wrapper 替换原函数会导致函数元信息丢失：__name__、__doc__、__module__ 等都会变成 wrapper 的信息

# def log_decorator(func):
#   def wrapper(*args, **kwargs):
#     print(f"调用: {func.__name__}")
#     return func(*args, **kwargs)
#   return wrapper

# @log_decorator
# def add(a, b):
#   """两数相加"""
#   return a + b

# print(add.__name__)  # 输出 wrapper，而不是 add ❌
# print(add.__doc__)   # 输出 None，而不是 "两数相加" ❌

# 解决方案：使用 functools.wraps 装饰 wrapper
# from functools import wraps

# def log_decorator(func):
#   @wraps(func)          # ✅ 保留原函数的元信息
#   def wrapper(*args, **kwargs):
#     print(f"调用: {func.__name__}")
#     return func(*args, **kwargs)
#   return wrapper

# @log_decorator
# def add(a, b):
#   """两数相加"""
#   return a + b

# print(add.__name__)  # add ✅
# print(add.__doc__)   # 两数相加 ✅

# 装饰器本身也可以接受参数，这需要三层嵌套
# from functools import wraps

# def repeat(times):
#   """控制函数执行次数的装饰器工厂"""
#   def decorator(func):
#     @wraps(func)
#     def wrapper(*args, **kwargs):
#       result = None
#       for _ in range(times):
#         result = func(*args, **kwargs)
#       return result
#     return wrapper
#   return decorator

# @repeat(times=3)
# def greet(name):
#   print(f"你好, {name}")

# greet("大黄")

# 结构拆解：
# 最外层 repeat(times)：接收装饰器参数，返回真正的装饰器
# 中间层 decorator(func)：接收被装饰函数，返回包装函数
# 最内层 wrapper(*args, **kwargs)：执行实际逻辑
# 等价调用链为：greet = repeat(times=3)(greet)。
# 判断规则：
# 不带参数的装饰器：两层嵌套（decorator(func) + wrapper）
# 带参数的装饰器：三层嵌套（factory(...) + decorator(func) + wrapper）

# 类装饰器
# 装饰器不一定是函数，任何可调用对象（callable）都可以作为装饰器。类装饰器有两种常见写法
# 方式一：__call__ 方法

# class CountCalls:
#   def __init__(self, func):
#     self.func = func
#     self.count = 0
#   def __call__(self, *args, **kwargs):
#     self.count += 1
#     print(f"第 {self.count} 次调用")
#     return self.func(*args, **kwargs)

# @CountCalls
# def say_hi():
#   print("hi")

# say_hi()  # 第 1 次调用 / hi
# say_hi()  # 第 2 次调用 / hi


# 方式二：带参数的类装饰器
# from functools import wraps
# from time import time

# class Repeat:
#   def __init__(self, times):
#     self.times = times

#   def __call__(self, func):
#     @wraps(func)
#     def wrapper(*args, **kwargs):
#       result = None
#       for _ in range(self.times):
#         result = func(*args, **kwargs)
#       return result
#     return wrapper

# @Repeat(times=2)
# def hello():
#   print("call me daddy")

# hello()
# 由于对带装饰功能的函数添加了@wraps装饰器，可以通过func.__wrapped__方式获得被装饰之前的函数或类来取消装饰器的作用

# def d1(func):
#   def wrapper(*args, **kwargs):
#     print("进入 d1")
#     r = func(*args, **kwargs)
#     print("离开 d1")
#     return r
#   return wrapper

# def d2(func):
#   def wrapper(*args, **kwargs):
#     print("进入 d2")
#     r = func(*args, **kwargs)
#     print("离开 d2")
#     return r
#   return wrapper

# @d1
# @d2
# def f():
#   print("执行 f")

# f()



# import time
# from functools import wraps

# def timer(func):
#   @wraps(func)
#   def wrapper(*args, **kwargs):
#     start = time.perf_counter()
#     result = func(*args, **kwargs)
#     end = time.perf_counter()
#     print(f"{func.__name__} 耗时 {end - start:.4f}s")
#     return result
#   return wrapper

# @timer
# def slow():
#   time.sleep(0.5)

# slow()  # slow 耗时 0.5012s


# 有问题的写法（反面教材）
# def singleton(cls):
#   instance = None
#   def wrapper(*args, **kwargs):
#     nonlocal instance
#     if instance is None:          # ⚠️ 检查
#       instance = cls(*args, **kwargs)  # ⚠️ 创建
#     return instance
#   return wrapper
# 检查与创建之间不是原子操作，多线程下可能创建多个实例
# 并发创建时，先创建的实例可能被后创建的覆盖，导致不同线程拿到不同对象
# 如果构造函数有副作用（如打开连接、注册回调），会被执行多次

import threading
from functools import wraps

def singleton(cls):
  instance = None
  lock = threading.Lock()

  @wraps(cls)
  def wrapper(*args, **kwargs):
      nonlocal instance
      if instance is None:              # 双重检查：避免每次调用都加锁
        with lock:
          if instance is None:      # 加锁后再检查一次
            instance = cls(*args, **kwargs)
      return instance

  return wrapper

# 双重检查锁（Double-Checked Locking）解析
# 外层检查：实例已存在时直接返回，不加锁——这样后续调用几乎没有开销
# 内层检查：只有首次创建时才进入临界区，加锁后再确认一次，防止多个线程同时通过外层检查后重复创建

# 内层 if 不能省：线程 A 通过外层检查后等待锁，期间线程 B 已创建实例，A 拿到锁后必须重新判断

