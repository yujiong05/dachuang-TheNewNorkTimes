import pandas as pd

df = pd.read_excel('词频分析结果.xlsx')
print("前10行数据:")
print(df.head(10))
print("\n列名:", df.columns.tolist())
print("\n总行数:", len(df))
print("\n数据类型:")
print(df.dtypes)
