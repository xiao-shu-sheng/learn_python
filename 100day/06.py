import time
import math
import sys
import requests
import jieba
import random
import string
import functools
from enum import Enum
from abc import ABCMeta, abstractmethod

# print("坏蛋要被抓了！")
# time.sleep(2)
# print("抓到你了！")

# for i in range(5):
#   print(f"倒计时: {5 - i}秒")
#   time.sleep(1)


# total = 0
# a = int(input("请输入一个整数: "))
# for i in range(1, a + 1):
#   total += i
#   time.sleep(0.5)
#   print(f"当前总和: {total}")


# for _ in range(5):
#   print("坏蛋要被抓了！")
#   time.sleep(2)
#   print("抓到你了！")


# c = 42
# b = 0b1010 # 二进制
# c = 0xFF # 十六进制
# big = 100_000_000 # 大数字可以用下划线分隔
# print(7 // 2) #向下取整除法
# print(7 % 2) #取余数
# print(7 ** 2) #幂运算

#浮点数
# pi = 3.1415926
# big = 1.5e6 # 科学计数法表示 1.5 * 10^6
# print(0.1 + 0.2) # 浮点数精度问题
# print(round(0.1 + 0.2, 9)) 


# print(True == 1)
# print(False == 0)
# print(True + False) # 1
# print(bool(" ")) # True


# s1 = "Hello"
# s2 = 'World'
# s3 = """This is a multi-line string."""
# s4 = r"Raw string with \n no escape sequences."

# print(s1)
# print(s2)
# print(s3)
# print(s4)

# s[start:end:step]，
# s = "Python"
# print(s[0])  # P
# print(s[-1]) # n
# print(s[0:3]) # Pyt
# print(s[::2]) # Pto
# print(s[::-1]) # nohtyP

# s.upper() # 转为大写
# s.lower() # 转为小写
# s.title() # 单词首字母大写
# s.capitalize() # 句首字母大写
# s.strip() # 去除首尾空格
# s.lstrip() # 去除左侧空格
# s.rstrip() # 去除右侧空格
# s.find("th") # 查找子串，返回索引,如果不存在返回-1
# s.index("th") # 查找子串，返回索引，如果不存在会报错
# s.count("o") # 统计子串出现次数
# s.startswith("Py") # 判断是否以指定子串开头
# s.endswith("on") # 判断是否以指定子串结尾
# s.replace("Python", "Java") # 替换子串
# s.split(" ") # 按空格分割字符串，返回列表
# s.join(["Hello", "World"]) # 将列表中的字符串用指定分隔符连接成一个字符串
# s.isdecimal() # 判断是否为十进制数字
# s.isalnum() # 判断是否为字母或数字
# s.isalpha() # 判断是否为字母
# s.isspace() # 判断是否为空白字符

# name = "Tom"

# print(f"Hello, {name}!")  # 使用f-string格式化字符串,python 3.6及以上版本支持

# num = [1, 2, 3, 4, 5]
# num.append(6) # 在列表末尾添加元素
# num.insert(0, 0) # 在指定位置插入元素
# num.remove(3) # 移除指定元素
# num.pop() # 移除并返回列表末尾元素
# num.index(2) # 返回指定元素的索引
# num.count(2) # 统计指定元素出现次数
# 2 in num # 判断元素是否在列表中
# del num[1] # 删除指定索引的元素
# num.sort() # 对列表进行排序
# num.reverse() # 反转列表
# num.copy() # 返回列表的浅拷贝
# len(num) # 返回列表长度
# max(num) # 返回列表中最大值
# min(num) # 返回列表中最小值
# num.clear() # 清空列表
# # [表达式 for 变量 in 可迭代对象 if 条件]。
# squares = [x**2 for x in range(10)] # 列表推导式
# print(squares) # [0, 1, 4, 9, 16, 25, 36, 49, 64, 81]

# evens = [x for x in range(10) if x % 2 == 0] # 列表推导式带条件
# print(evens) # [0, 2, 4, 6, 8]

# pairs = [(x, y) for x in range(3) for y in range(3)] # 列表推导式嵌套循环
# print(pairs) # [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2), (2, 0), (2, 1), (2, 2)]

# t1 = (1, 2, 3, 4, 5)
# t2 = (6,)
# ts = tuple([*t1, *t2]) # 合并元组
# print(ts) # (1, 2, 3, 4, 5, 6)
# print(t1 + t2) # (1, 2, 3, 4, 5, 6)
# print(t1 * 2) # (1, 2, 3, 4, 5, 1, 2, 3, 4, 5)
# print(t1[0]) # 1

# a, b, c = (1, 2, 3) # 元组解包
# print(a) # 1
# print(b) # 2
# print(c) # 3

# first, *middle, last = (1, 2, 3, 4, 5) # 元组解包，*middle表示中间的所有元素
# print(first) # 1
# print(middle)
# print(last)

# name, age = ("Tom", 18)
# print(name, age)

# d1 = {
#   "name": "大黄",
#   "age": 19
# }
# print(d1["age"],d1["name"])

# d2 = dict(name="大黄",age=18,hobby="唱、跳、rap")
# d2["name"] = "大傻叉"
# print(d2["age"],d2["name"],d2["hobby"])
# d2.update({"age": 20, "address": "美国白宫"})
# print(d2)

# for k,v in d2.items():
#   print(k,v)

# 集合：无序、元素唯一、元素可哈希
# s1 = {1, 2, 3, 3}       #{1,2,3}
# s2 = set([1, 2, 3])     #{1,2,3}
# empty = set()           #set()
# fz = frozenset([1,2])   #frozenset({1, 2}),不可变合集

# print(s1)
# print(s2)
# print(empty)
# print(fz)

# s1.add(7) #添加单个
# print(s1)
# s1.update([8,9])
# print(s1)
# s1.discard(99)
# print(s1)
# s1.remove(1)
# print(s1)
# a = {1,2,3}
# b = {2,3,4}
# print(a | b) # 并集，两集合所有元素(去重)
# print(a & b) # 交集，两集合共有元素
# print(a - b) # 差集，a-b,在a但不在b
# print(a ^ b) # 对称差，不同时属于a和b的元素
# print({1,2} <= a) # 子集判断，a是否为b的子集

# print(int(3.6)) # 3，转为整数，直接截断小数部分
# print(float(3)) # 3.0，转为小数
# print(str(42))  # '42'，转为字符串
# print(bool('1024')) # True,转为bool类型
# print(list("ab"))   # ['a', 'b']

# x = 42
# print(type(x))                        # <class 'int'>
# # isinstance(x, type)：判断是否为某类型（或其子类）的实例，推荐使用
# print(isinstance(x, float))           # False
# print(isinstance(True, int))          # True, bool是int的子类
# print(type(3.14) == float)            # True 
# print(type([1,2,3]) == list)          # <class 'list'>
# print(type((1,2,3)) == tuple)         # <class 'tuple'>
# print(type({1,2,3}) == set)           # <class 'set'>  
# print(type({
#   "name": "小明"
# }) == dict)                           # <class 'dict'>


# 函数参数传递的影响
# def add_item(container):
#   container.append(9)   # 可变类型：原列表被修改

# nums = [1]
# add_item(nums)
# print(nums)        # [1, 9]，外部对象被修改

# age = 16
# has_id = True

# if age >= 18 & has_id:
#   print("可以观看")

# if age >= 18 | has_id:
#   print("限时观看")

# if not has_id:
#   print("请出示证件")

# day = 3

# match day:
#   case 1:
#     print(f"fuck one time {day} day")
#   case 2:
#     print(f"fuck two times {day} day")
#   case 3:
#     print(f"fuck three times {day} day")
#   case _:
#     print("died")
  

# score = 75
# result = "及格" if score > 60 else "mother fuck"
# print(result)

# i = 1
# while i <= 5:
#   print(i)
#   i+=1


# for i in range(1024):
#   if(i % 16 == 0):
#     print(i)


# fruits = ["苹果", "梨", "香蕉"]
# for fruit in fruits:
#   print(fruit)

# for i in range(len(fruits)):
#   print(i)

# for i, fruit in enumerate(fruits):
#   print(i, fruit)

# print(fruits[0])


# for i in range(1, 6):
#   for j in range(1, 6):
#     print(f"{i}*{j}={i*j}", end=" ")
#   print("\n")

# for i in range(1, 4):
#   for j in range(1, 4):
#     print(i, j)

# for i in range(1, 10):
#   if i == 5:
#     break
#   print(i)

# for i in range(1, 10):
#   if i == 5:
#     continue
#   print(i)

# def call(name="别动"):
#   print(f"{name}, 叫爸爸!")

# call(123)
# call()


# lambda 参数: 表达式

# add = lambda a, b: a+b
# print(add(1,9))

# scores = [("小满", 88), ("阿强", 95), ("豆豆", 79)]
# scores.sort(key=lambda item: item[1])
# print(scores) 

# print(math.sqrt(16))
# print(math.pi)

# def main():
#   print("程序开始运行")

# if __name__ == "__main__":
#   main()


# for p in sys.path:
#   print(p)


# res = requests.get("https://api.github.com")
# print(res.status_code) # 200
# print(res)

# class Cat:
#   def meow(self):
#     print("喵~")

# cat = Cat()
# cat.meow()

# class Cat:
#   species = "猫科动物"

#   def __init__(self, name, age):
#     self.name = name
#     self.age = age
  
#   def meow(self):
#     print(f"{self.name}今年{self.age}岁了，喵~")

# cat = Cat("元宝", 3)
# cat.meow()

# class BankAccount:

#   def __init__(self, balance):
#     self.__balance = balance

#   def deposit(self, amount):
#     if amount > 0:
#       self.__balance += amount

#   def get_balance(self):
#     return self.__balance


# class Animal:

#   def __init__(self, name):
#     self.name = name

#   def speak(self):
#     pass

# class Dog(Animal):

#   def __init__(self, name, age):
#     super().__init__(name) #调用父类的__init__
#     self.age = age

#   def speak(self):
#     print(f"{self.name}今年{self.age}学会了‘汪汪’")

# class Cat(Animal):

#   def speak(self):
#     print(f"{self.name}: 喵喵")

# dog = Dog('大黄', 3)
# dog.speak()

# def let_it_speak(animal):
#   animal.speak()


# let_it_speak(Dog("赛虎", 6))
# let_it_speak(Cat("元宝"))


# class Cat:

#   def __init__(self, name, price):
#     self.name = name
#     self.price = price

# class CatCafe:

#   def __init__(self, name):
#     self.name = name
#     self.cats = []
#     self.total = 0

#   def add_cat(self, cat):
#     self.cats.append(cat)

#   def serve(self, cat):
#     self.total += cat.price
#     print(f"客人在 {self.name} 撸了 {cat.name}，收费 ${cat.price}")

# cafe = CatCafe("猫咖")
# cafe.add_cat(Cat("元宝", 180))
# cafe.add_cat(Cat("银子", 260))

# for cat in cafe.cats:
#   cafe.serve(cat)

# print(f"今日营收：${cafe.total}")

# text = "中国人会飞"
# words1 = jieba.lcut(text)
# print(words1)


# for num in range(2, 100):
#   is_prime = True
#   for i in range(2, int(math.sqrt(num)) + 1):
#     if num % i == 0:
#       is_prime = False
#       break
#   if is_prime:
#     print(num)

# a, b = 0, 1
# for _ in range(10):
#   a, b = b, a + b
#   print(a)

# for num in range(100, 1000):
#   a = num // 100
#   b = (num // 10) % 10
#   c = num % 10
#   if num == a**3 + b**3 + c**3:
#     print(num)


# ALL_CHARS = string.digits + string.ascii_letters
# print(ALL_CHARS)
# def generate_code(*, length=6):
#   return ''.join(random.choice(ALL_CHARS) for _ in range(length))

# for _ in range(5):
#   print(generate_code())

# def calc(*args, **kwargs):
#   items = list(args) + list(kwargs.values())
#   result = 0
#   for item in items:
#     if isinstance(item, (int, float)):
#       result += item
#   return result


# inint_value表示初始值，op_func表示操作函数，*args表示位置参数，**kwargs表示关键字参数。
# def calc(init_value, op_func, *args, **kwargs):
#   items = list(args) + list(kwargs.values())
#   print(f"init_value: {init_value}, op_func: {op_func.__name__}, args: {args}, kwargs: {kwargs}")
#   print(f"items: {items}")
#   result = init_value
#   for item in items:
#     if isinstance(item, (int, float)):
#       result = op_func(result, item)
#   return result

# def add(x, y):
#   return x + y

# def mul(x, y):
#   return x * y

# print(calc(0, add, 1, 2, 3, a=4, b=5)) # 15
# print(calc(1, mul, 2, 3, a=4, b=5)) # 120



# int2 = functools.partial(int, base=2)
# int8 = functools.partial(int, base=8)
# int16 = functools.partial(int, base=16)

# print(int('1001'))    # 1001

# print(int2('1001'))   # 9
# print(int8('1001'))   # 513
# print(int16('1001'))  # 4097


# def download(url, filename):
#   print(f"开始下载 {url} 到 {filename} ...")
#   time.sleep(random.randint(1, 6))  # 模拟下载时间
#   print(f"下载完成 {filename}！")

# def upload(url, filename):
#   print(f"开始上传 {filename} 到 {url} ...")
#   time.sleep(random.randint(1, 6))  # 模拟上传时间
#   print(f"上传完成 {filename}！")

# download('www.baidu.com','MySQL从删库到跑路.avi')
# upload('www.google.com','Python从入门到住院.pdf')

# def record_time(func):
#   def wrapper(*args, **kwargs):
#     start_time = time.time()
#     result = func(*args, **kwargs)
#     end_time = time.time()
#     print(f"{func.__name__} 执行时间: {end_time - start_time:.2f} 秒")
#     return result
#   return wrapper

# download = record_time(download)
# upload = record_time(upload)

# download('www.baidu.com','MySQL从删库到跑路.avi')
# upload('www.google.com','Python从入门到住院.pdf')


# def record_time(func):
#   @functools.wraps(func)  # 保留原函数的元信息
#   def wrapper(*args, **kwargs):
#     start_time = time.time()
#     result = func(*args, **kwargs)
#     end_time = time.time()
#     print(f"{func.__name__} 执行时间: {end_time - start_time:.2f} 秒")
#     return result
#   return wrapper

# @record_time
# def download(url, filename):
#   print(f"开始下载 {url} 到 {filename} ...")
#   time.sleep(random.randint(1, 6))  # 模拟下载时间
#   print(f"下载完成 {filename}！")

# @record_time
# def upload(url, filename):
#   print(f"开始上传 {filename} 到 {url} ...")
#   time.sleep(random.randint(1, 6))  # 模拟上传时间
#   print(f"上传完成 {filename}！")

# download('www.baidu.com','MySQL从删库到跑路.avi')
# upload('www.google.com','Python从入门到住院.pdf')

# download.__wrapped__('www.baidu.com','MySQL从删库到跑路.avi')  # 调用原函数
# upload.__wrapped__('www.google.com','Python从入门到住院.pdf')  # 调用原函数


# def fac(n):
#   if n == 0:
#     return 1
#   else:
#     return n * fac(n - 1)

# 递归调用函数入栈
# 5 * fac(4)
# 5 * (4 * fac(3))
# 5 * (4 * (3 * fac(2))))
# 5 * ( 4 * (3 * (2 * fac(1))))
# 停止递归函数出栈
# 5 * (4 * (3 * (2 * 1)))
# 5 * (4 * (3 * 2))
# 5 * (4 * 6)
# 5 * 24
# 120


# def fib(n):
#   if n <= 1:
#     return n
#   else:
#     return fib(n - 1) + fib(n - 2)

# for i in range(10):
#   print(f"fib({i}) = {fib(i)}")

# fib(5)
# ├── fib(4)
# │   ├── fib(3)
# │   │   ├── fib(2)
# │   │   └── fib(1)
# │   └── fib(2)
# └── fib(3)          ← fib(3) 被重复计算
#     ├── fib(2)      ← fib(2) 被重复计算
#     └── fib(1)


# def fib2(n):
#   a, b = 0, 1
#   for _ in range(n):
#     a, b = b, a + b
#   return a


# class Triangle(object):

#   def __init__(self, a, b, c):
#     self.a = a
#     self.b = b
#     self.c = c

#   @staticmethod
#   def is_valid(a, b, c):
#     return a + b > c and a + c > b and b + c > a

#   def perimeter(self):
#     # 计算三角形的周长
#     return self.a + self.b + self.c

#   def area(self):
#     # 计算三角形的面积，使用海伦公式
#     s = self.perimeter() / 2
#     return (s * (s - self.a) * (s - self.b) * (s - self.c)) ** 0.5

# if Triangle.is_valid(3, 4, 5):
#     t = Triangle(3, 4, 5)
#     print(f'周长: {t.perimeter()}')
#     print(f'面积: {t.area()}')
# else:
#     print('无效的边长!!!')



# class Triangle(object):

#   def __init__(self, a, b, c):
#     self.a = a
#     self.b = b
#     self.c = c

#   @staticmethod
#   def is_valid(a, b, c):
#     return a + b > c and a + c > b and b + c > a

#   @property
#   def perimeter(self):
#     # 计算三角形的周长
#     return self.a + self.b + self.c

#   @property
#   def area(self):
#     # 计算三角形的面积，使用海伦公式
#     s = self.perimeter / 2
#     return (s * (s - self.a) * (s - self.b) * (s - self.c)) ** 0.5

# if Triangle.is_valid(3, 4, 5):
#   t = Triangle(3, 4, 5)
#   print(f'周长: {t.perimeter}')
#   print(f'面积: {t.area}')
# else:
#   print('无效的边长!!!')

# try:
#   a = float(input('请输入边长 a: '))
#   b = float(input('请输入边长 b: '))
#   c = float(input('请输入边长 c: '))
# except ValueError:
#   print('输入无效，请输入数字！')
# else:
#   if Triangle.is_valid(a, b, c):
#     t = Triangle(a, b, c)
#     print(f'周长: {t.perimeter}')
#     print(f'面积: {t.area}')
#   else:
#     print('无效的边长!!!')


# class Person:
  
#   def __init__(self, name, age):
#     self.name = name
#     self.age = age

#   def eat(self):
#     print(f"{self.name}正在吃饭")

#   def sleep(self):
#     print(f"{self.name}正在睡觉")

# class Student(Person):

#   def __init__(self, name, age, student_id):
#     super().__init__(name, age)
#     self.student_id = student_id

#   def study(self):
#     print(f"{self.name}的学生号是{self.student_id}, 他正在学习")


# class Teacher(Person):

#   def __init__(self, name, age, subject):
#     super().__init__(name, age)
#     self.subject = subject

#   def teach(self):
#     print(f"{self.name}正在教{self.subject}")

#   def eat(self):
#     print(f"{self.name}老师正在吃工作餐") 


# student = Student("小明", 18, "2023001")
# student.eat()
# student.sleep()
# student.study()

# teacher = Teacher("张老师", 35, "数学")
# teacher.eat()
# teacher.sleep()
# teacher.teach()

# teacher.name = "李老师"
# teacher.age = 40
# teacher.subject = "英语"
# teacher.teach()


# class Suite(Enum):
#   SPADE = "♠"
#   HEART = "♥"
#   DIAMOND = "♦"
#   CLUB = "♣"


# # for suite in Suite:
# #   print(f"{suite.name}: {suite.value}")


# class Card:

#   def __init__(self, suite, face):
#     self.suite = suite
#     self.face = face

#   def __repr__(self):
#     faces = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]
#     return f"{self.suite.value}{faces[self.face - 2]}"

#   def __str__(self):
#     return self.__repr__()

#   def __lt__(self, other):
#     if self.suite == other.suite:
#       return self.face < other.face
#     else:
#       return self.suite.value < other.suite.value


# card = Card(Suite.SPADE, 2)
# print(card)



# class Poker:

#   def __init__(self):
#     self.cards = [Card(suite, face) 
#       for suite in Suite 
#       for face in range(2, 15)]

#     self.current = 0 # 当前发牌的位置


#   def shuffle(self):
#     """洗牌（随机打乱）"""
#     self.current = 0
#     random.shuffle(self.cards)

#   def deal(self):
#     """发牌"""
#     card = self.cards[self.current]
#     self.current += 1
#     return card

#   @property
#   def has_next(self):
#     return self.current < len(self.cards)



# class Player:
#   """玩家"""
#   def __init__(self, name):
#     self.name = name
#     self.cards = [] # 手中的牌

#   def get_one(self, card):
#     self.cards.append(card)

#   def arrange(self):
#     self.cards.sort()



# class Employee(metaclass=ABCMeta):

#   """员工"""
#   def __init__(self, name):
#     self.name = name

#   @abstractmethod
#   def get_salary(self):
#     """获取工资"""
#     pass

# class Manager(Employee):
#   """部门经理"""
#   def get_salary(self):
#     return 15000.0

# class Programmer(Employee):
#   """程序员"""
#   def __init__(self, name, working_hour=0):
#     super().__init__(name)
#     self.working_hour = working_hour

#   def get_salary(self):
#     return 200 * self.working_hour

# class Salesman(Employee):
#   """销售员"""
#   def __init__(self, name, sales=0):
#     super().__init__(name)
#     self.sales = sales

#   def get_salary(self):
#     return 1800 + self.sales * 0.05