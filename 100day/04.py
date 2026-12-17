import math


# 将华氏温度转化为摄氏温度

# f = float(input("请输入华氏温度: "))
# c = (f - 32) * 5 / 9
# print("摄氏温度为: {:.2f}".format(c))


# 输入半径计算圆的周长和面积
# f = float(input("请输入圆的半径: "))
# area = 3.1415926 * f ** 2
# perimeter = 2 * 3.1415926 * f
# print("圆的面积为: {:.8f}".format(area))
# print("圆的周长为: {:.8f}".format(perimeter))

# print('周长：%.8f' % perimeter)
# print('面积：%.8f' % area)

# print(f'周长：{perimeter:.8f}')
# print(f'面积：{area:.8f}')





# radius = float(input("请输入圆的半径: "))
# area = math.pi * radius ** 2

# print(f"圆的面积为: {area:.8f}")


# def find_max(a,b,c):
  
#   max_value = a
#   if b > max_value:
#     max_value = b
#   if c > max_value:
#     max_value = c
#   return max_value

# print(find_max(10, 20, 30))

# def bubble_sort(arr):
#   """
#   冒泡排序算法
#   参数arr: 待排序的列表
#   返回值: 排序后的列表
#   """

#   n = len(arr)
#   for i in range(n-1):
#     # 标记本轮是否有交换发生
#     swapped = False
#     # 内层循环，进行一轮冒泡，将最大的元素移动到末尾
#     # 每一轮后，最后的i+1个元素是已经排好序的，所以范围是n-(i+1)
#     for j in range(0, n-i-1):
#       # 如果前面的元素比后面的大，则交换
#       if arr[j] > arr[j+1]:
#         arr[j], arr[j+1] = arr[j+1], arr[j]
#         swapped = True
#     # 如果本轮没有发生交换，说明已经排好序，提前结束
#     if not swapped:
#       break
#   return arr

# # 测试数据与验证
# test_data = [64, 34, 25, 12, 22, 11, 90]
# print("排序前:", test_data)
# sorted_data = bubble_sort(test_data.copy()) # 使用copy防止原列表被修改
# print("排序后:", sorted_data)