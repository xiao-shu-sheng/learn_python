import re

# 符号           解释                             示例                说明
# .              匹配任意字符                     "a.c"               匹配 "abc", "axc" 等
# \w             匹配字母、数字或下划线           "\w+"                匹配 "hello", "world123" 等
# \s             匹配空白字符（空格、制表符等）     "\s+"               匹配 " ", "\t" 等
# \d             匹配数字                         "\d+"               匹配 "123", "456" 等
# \b             匹配单词边界                     "\bword\b"           匹配 "word" 但不匹配 "sword"
# ^              匹配字符的开始                   "^The"               匹配The开头的字符串
# $              匹配字符串里的结束                ".exe$"             匹配.exe结束的字符串
# \W             匹配非字母\数字\下划线            "b\Wt"              匹配b#t,b@t,等但不能匹配but,b1t,b_t
# \S             匹配非空白字符                    "love\Syou"         匹配love#you但不匹配love you
# \D             匹配非数字                        "\d\D"              匹配9a\8#\7D等
# \B             匹配非单词边界                     "\Bio\B"
# []             匹配来自地缚鸡的任意单一字符        "[aeiou]"           匹配任一元音字母
# [^]            匹配不在字符集的任意字符            "[^aeiou]"          匹配任意非元音字母字符
# *              匹配0次或者多次                    "\w*"
# +              匹配1次或者多次                    "\w+"
# ?              匹配1次或者多次                    "\w?"
# {N}            匹配N次                           "\w{3}"
# {M}            匹配至少M次                        "\w{3，}"
# {M，N}         匹配至少M次至多N次                  "\w{3，6}"
# |              分支                               "bitch|slut"      匹配bitch或者slut
# (?#)           注释
# 


# user_name = input("请输入用户名,由数字、字母、下划线构成")
# qq = input("请输入QQ号，由数字构成")

# m1 = re.match(r'^[0-9a-zA-z_]{6,20}$', user_name)

# if not m1:
#   print("请输入有效的用户名")


# m2 = re.fullmatch(r'[1-9]\d{4,11}', 4098)

# if not m2:
#   print("请输入有效的QQ号")

# if m1 and m2:
#   print("输入有效")



# sentence = 'Oh, shit! 你是傻逼吗? Fuck you.'
# purified = re.sub('fuck|shit|[傻煞沙][比笔逼叉缺吊碉雕]', '*', sentence, flags=re.IGNORECASE)

# print(purified)

# prices = {
#   'AAPL': 191.88,
#   'GOOG': 1186.96,
#   'IBM': 149.24,
#   'ORCL': 48.44,
#   'ACN': 166.89,
#   'FB': 208.09,
#   'SYMC': 21.29
# }

# # 用股票价格大于100元的股票构建一个新的字典
# prices2 = {key: value for key, value in prices.items() if value > 100}
# print(prices2)



# 生成式可以用来生成列表、集合、字典
names = ['关羽', '张飞', '赵云', '马超', '黄忠']
courses = ['语文', '数学', '英语']

# 录入五个学生的三门课程
scores = [[None] * len(courses) for _ in range(len(names))]

print(scores)

for row, name in enumerate(names):
  for col, course in enumerate(courses):
    scores[row][col] = float(input(f'请输入{name}的{course}成绩'))
    print(scores)
