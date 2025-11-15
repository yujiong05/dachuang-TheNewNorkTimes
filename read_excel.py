import pandas as pd

# 读取Excel文件
df = pd.read_excel('词频分析结果.xlsx')

# 排名前20的词频结果
print("== 出现频率最高的前20个词 ==")
print(df.head(20).to_string(index=False))

# 打印排名21-40的词
print("\n== 排名21-40的词 ==")
print(df.iloc[20:40].to_string(index=False))

# 读取词频分析脚本中显示的总词数
# 从之前运行的结果中我们知道总词数是30508
total_words = 30508

# 显示总行数和词汇统计
print(f"\n总计高频词汇: {len(df)}个")
print(f"所有词语总数: {total_words}")

# 计算前100个高频词占总词数的比例
top_100_count = df['出现次数'].sum()
percentage = (top_100_count / total_words) * 100
print(f"前100个高频词出现次数: {top_100_count}")
print(f"前100个高频词占总词量的: {percentage:.2f}%") 