import os
from pathlib import Path
import tempfile
import json
import requests
import csv
import random
import pandas as pd
import openpyxl
import akshare as ak
from collections import defaultdict
from openpyxl.styles import Font, Alignment, Border, Side
from openpyxl.chart import BarChart, Reference



# print(os.getcwd())

# file = open('一枝花.txt', 'r', encoding='utf-8')


# print(file.read())

# for line in file:
#     print(line, end='')


# lines = file.readlines()

# for line in lines:
#     print(line, end='')

#--------------------------------------------------------------
# file_path = Path('一枝花.txt')

# line_number =2

# new_content = "作者：关汉卿"


# with file_path.open('r', encoding='utf-8') as file:
#     lines = file.readlines()
#     lines[line_number - 1] = new_content + '\n'

# with file_path.open('w', encoding='utf-8') as file:
#     file.writelines(lines)

# file.close()

#--------------------------------------------------------------




# file_path = Path("一枝花.txt")

# line_number = 2
# new_content = "作者：关汉卿"

# inserted = False

# # 获取绝对路径，方便确认文件位置
# file_path = file_path.resolve()

# with (
#     open(file_path, "r", encoding="utf-8") as src,
#     tempfile.NamedTemporaryFile(
#         "w",
#         encoding="utf-8",
#         dir=file_path.parent,
#         delete=False
#     ) as tmp,
# ):
#     tmp_path = Path(tmp.name)

#     for idx, line in enumerate(src, start=1):
#         if idx == line_number:
#             tmp.write(new_content + "\n")
#             inserted = True
#         else:
#             tmp.write(line)

#     # 如果指定行不存在，则追加内容
#     if not inserted:
#         tmp.write(new_content + "\n")

# # 此时临时文件已经关闭，可以进行替换
# try:
#     os.replace(tmp_path, file_path)
# except PermissionError:
#     print("文件替换失败，请检查文件是否被其他程序占用或是否具有相应权限。")
#     # 保留临时文件，方便恢复或检查
# else:
#     print("文件修改成功！")


# try:
#   with open('一枝花.txt', 'r+', encoding='utf-8') as file:
#     lines = file.readlines()
#     for line in lines:
#       print(line, end='')
# except PermissionError:
#   print("文件替换失败，请检查文件是否被其他程序占用或是否具有相应权限。")
# else:
#   print("文件修改成功！")

#--------------------------------------------------------------
# my_dict = {
#   'name': '关汉卿',
#   'age': 128,
#   'friends': ['王实甫', '白朴'],
#   'books': [
#     {'title': '窦娥冤', 'author': '关汉卿'},
#     {'title': '救风尘', 'author': '关汉卿'},
#     {'title': '望江亭', 'author': '关汉卿'}
#   ]
# }
# print(json.dumps(my_dict, ensure_ascii=True))
# print(json.dumps(my_dict, ensure_ascii=False))


# with open('data.json', 'w', encoding='utf-8') as file:
#   json.dump(my_dict, file, ensure_ascii=False)


# with open('data.json', 'r', encoding='utf-8') as file:
#   data = json.load(file)
#   print(data)

# --------------------------------------------------------------


# --------------------------------------------------------------
# 只要标题、作者、初版年份、封面id
# params = {
#   'q': '杀死一只知更鸟',
#   'fields': 'title,author_name,first_publish_year,cover_i',
#   'limit': 10
# }

# response = requests.get('https://openlibrary.org/search.json', params=params)

# data = response.json()

# for book in data['docs']:
#   print(book['title'])
#   print(book['author_name'])
#   print(book['first_publish_year'])
#   print(book['cover_i'])
#   print('--------------------------------')

# --------------------------------------------------------------


# --------------------------------------------------------------

# with open('data.csv', 'w', encoding='utf-8-sig') as file:
#   writer = csv.writer(file)
#   writer.writerow(['name', 'age', 'city'])
#   writer.writerow(['张三', 20, '北京'])
#   writer.writerow(['李四', 21, '上海'])
#   writer.writerow(['王五', 22, '广州'])

# with open('data.csv', 'r', encoding='utf-8-sig') as file:
#   reader = csv.reader(file)
#   for row in reader:
#     print(reader.line_num, end=' \t')
#     for el in row:
#       print(el, end=' \t')
#     print()
#   print('--------------------------------')



# df = pd.read_csv('data.csv')
# print(df)

# df.to_csv('data_new.csv', index=False)


# for var in ["HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy"]:
#   os.environ.pop(var, None)
# # 1. 使用更新后的接口名 stock_zh_a_hist_em
# df = ak.stock_zh_a_hist_em(
#   symbol="300476",
#   period="daily",
#   start_date="20250101",
#   end_date="20251231",
#   adjust="qfq"  # qfq: 前复权
# )

# # 2. 查看前几行确认列名与数据
# print(df.head())

# # 3. 导出为 Excel 文件（注：需提前安装 openpyxl 库: pip install openpyxl）
# df.to_excel("2025年胜宏科技股票数据.xlsx", index=False)
# --------------------------------------------------------------

# --------------------------------------------------------------
# FILE_PATH = "2025年股票数据表.xlsx"

# # 打开工作簿(data_only=True 读取计算后的值而非公式字符串;read_only=True适合大表流式读取)
# wb = openpyxl.load_workbook(FILE_PATH, data_only=True, read_only=True)
# print("工作表列表:",wb.sheetnames)


# # 2. 选择明细工作表并读取表头与数据行
# ws = wb["2025年日线数据明细"]
# rows_iter = ws.iter_rows(values_only = True)

# header = next(rows_iter) # 第一行为表头
# print(header)

# col_ids = {name: idx for idx, name in enumerate(header)}
# print(col_ids)

# # 按照(证券代码、证券名称)分组收集数据
# grouped = defaultdict(list)
# total_rows = 0

# for row in rows_iter:
#   # 跳过空行
#   if not row or row[col_ids["交易日期"]] is None:
#     continue

#   total_rows += 1
#   code = str(row[col_ids["证券代码"]]).strip()
#   name = str(row[col_ids["证券名称"]]).strip()
#   grouped[code, name].append(row)

# print(f"成功解析有效数据行: {total_rows} 行，共 {len(grouped)} 个标的\n")


# # 4. 按标的解析并计算基础指标
# summary_records = []

# for (code, name), srows in grouped.items():
#   #按照交易日期升序排列
#   srows.sort(key=lambda r: str(r[col_ids["交易日期"]]))

#   start_date = str(srows[0][col_ids["交易日期"]])
#   end_date = str(srows[-1][col_ids["交易日期"]])

#   start_close = float(srows[0][col_ids["收盘价"]])
#   end_close = float(srows[-1][col_ids["收盘价"]])
#   period_return_pct = (end_close - start_close) / start_close * 100.0

#   closes = [float(r[col_ids["收盘价"]]) for r in srows]
#   highs = [float(r[col_ids["最高价"]]) for r in srows]
#   lows = [float(r[col_ids["最低价"]]) for r in srows]
#   volumes = [float(r[col_ids["成交量(手)"]]) for r in srows]
#   amounts = [float(r[col_ids["成交额(元)"]]) for r in srows]

#   record = {
#       "证券代码": code,
#       "证券名称": name,
#       "交易天数": len(srows),
#       "起止日期": f"{start_date} ~ {end_date}",
#       "期初收盘": round(start_close, 2),
#       "期末收盘": round(end_close, 2),
#       "区间涨跌幅(%)": round(period_return_pct, 2),
#       "区间最低价": round(min(lows), 2),
#       "区间最高价": round(max(highs), 2),
#       "日均收盘价": round(sum(closes) / len(closes), 2),
#       "累计成交量(手)": int(sum(volumes)),
#       "累计成交额(亿元)": round(sum(amounts) / 1e8, 2),
#   }
#   summary_records.append(record)

# wb.close()

# # 5. 打印解析汇总结果
# for rec in summary_records:
#   print(
#     f"{rec['证券代码']} {rec['证券名称']:<8} | 天数:{rec['交易天数']} | "
#     f"收盘:{rec['期初收盘']} -> {rec['期末收盘']} ({rec['区间涨跌幅(%)']:+.2f}%) | "
#     f"高低:[{rec['区间最低价']}, {rec['区间最高价']}] | "
#     f"累计成交额:{rec['累计成交额(亿元)']}亿元"
#   )

# --------------------------------------------------------------


# --------------------------------------------------------------
# 创建工作簿
# wb = openpyxl.Workbook()
# # 添加工作表
# sheet = wb.active
# sheet.title = '期末成绩'

# titles = ('姓名', '语文', '数学', '英语', '总分')
# for col_idx, title in enumerate(titles):
#   sheet.cell(1, col_idx+1, title)

# names = ('张三', '李四', '王五', '小六')
# for row_idx, name in enumerate(names):
#   sheet.cell(row_idx+2, 1, name)
#   for col_idx in range(2,5):
#     sheet.cell(row_idx+2, col_idx, random.randrange(50,100))
  
#   #添加总分计算
#   total = sum(sheet.cell(row_idx+2, col_idx).value for col_idx in range(2,5))
#   sheet.cell(row_idx+2, 5, total)

# wb.save('期末考试成绩.xlsx')

# --------------------------------------------------------------


# --------------------------------------------------------------
# # 对齐方式
# alignment = Alignment(horizontal='center', vertical='center')
# # 边框线条
# side = Side(color='ff7f50', style='mediumDashed')

# wb = openpyxl.load_workbook('期末考试成绩.xlsx')
# sheet = wb.worksheets[0]

# # 调整行高和列宽
# sheet.row_dimensions[1].height = 30
# sheet.column_dimensions['E'].width = 120

# sheet['E1'] = '平均分'
# # 设置字体
# sheet.cell(1, 5).font = Font(size=18, bold=True, color='ff1493', name='华文楷体')
# # 设置对齐方式
# sheet.cell(1, 5).alignment = alignment
# # 设置单元格边框
# sheet.cell(1, 5).border = Border(left=side, top=side, right=side, bottom=side)
# for i in range(2, 7):
#     # 公式计算每个学生的平均分
#     sheet[f'E{i}'] = f'=average(B{i}:D{i})'
#     sheet.cell(i, 5).font = Font(size=12, color='4169e1', italic=True)
#     sheet.cell(i, 5).alignment = alignment

# wb.save('考试成绩表.xlsx')

# --------------------------------------------------------------

# --------------------------------------------------------------
# wb = openpyxl.Workbook(write_only=True)
# sheet = wb.create_sheet()

# rows = [
#   ('类别', '销售A组', '销售B组'),
#   ('手机', 40, 30),
#   ('平板', 50, 60),
#   ('笔记本', 80, 70),
#   ('外围设备', 20, 10),
# ]

# # 向表单中添加行
# for row in rows:
#     sheet.append(row)

# # 创建图表对象
# chart = BarChart()
# chart.type = 'col'
# chart.style = 10
# # 设置图表的标题
# chart.title = '销售统计图'
# # 设置图表纵轴的标题
# chart.y_axis.title = '销量'
# # 设置图表横轴的标题
# chart.x_axis.title = '商品类别'
# # 设置数据的范围
# data = Reference(sheet, min_col=2, min_row=1, max_row=5, max_col=3)
# # 设置分类的范围
# cats = Reference(sheet, min_col=1, min_row=2, max_row=5)
# # 给图表添加数据
# chart.add_data(data, titles_from_data=True)
# # 给图表设置分类
# chart.set_categories(cats)
# chart.shape = 4
# # 将图表添加到表单指定的单元格中
# sheet.add_chart(chart, 'A10')

# wb.save('demo.xlsx')
# --------------------------------------------------------------


# --------------------------------------------------------------
from docx import Document
from docx.shared import Cm, Pt

from docx.document import Document as Doc

# 创建代表Word文档的Doc对象
document = Document()  # type: Doc
# 添加大标题
document.add_heading('快快乐乐学Python', 0)
# 添加段落
p = document.add_paragraph('Python是一门非常流行的编程语言，它')
run = p.add_run('简单')
run.bold = True
run.font.size = Pt(18)
p.add_run('而且')
run = p.add_run('优雅')
run.font.size = Pt(18)
run.underline = True
p.add_run('。')

# 添加一级标题
document.add_heading('Heading, level 1', level=1)
# 添加带样式的段落
document.add_paragraph('Intense quote', style='Intense Quote')
# 添加无序列表
document.add_paragraph(
    'first item in unordered list', style='List Bullet'
)
document.add_paragraph(
    'second item in ordered list', style='List Bullet'
)
# 添加有序列表
document.add_paragraph(
    'first item in ordered list', style='List Number'
)
document.add_paragraph(
    'second item in ordered list', style='List Number'
)

# 添加图片（注意路径和图片必须要存在）
document.add_picture('07.webp', width=Cm(5.2))

# 添加分节符
document.add_section()

records = (
    ('骆昊', '男', '1995-5-5'),
    ('孙美丽', '女', '1992-2-2')
)
# 添加表格
table = document.add_table(rows=1, cols=3)
table.style = 'Dark List'
hdr_cells = table.rows[0].cells
hdr_cells[0].text = '姓名'
hdr_cells[1].text = '性别'
hdr_cells[2].text = '出生日期'
# 为表格添加行
for name, sex, birthday in records:
    row_cells = table.add_row().cells
    row_cells[0].text = name
    row_cells[1].text = sex
    row_cells[2].text = birthday

# 添加分页符
document.add_page_break()

# 保存文档
document.save('demo.docx')
# --------------------------------------------------------------
