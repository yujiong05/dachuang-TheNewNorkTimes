import os
import re
import nltk
from nltk.sentiment import SentimentIntensityAnalyzer
from snownlp import SnowNLP

# 下载VADER词典（用于英文情感分析）
nltk.download('vader_lexicon', quiet=True)

# 初始化英文情感分析器
sia = SentimentIntensityAnalyzer()

def is_chinese(text):
    zh_count = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
    return zh_count > max(5, len(text) // 20)

def extract_main_content(text):
    # 去除图片列表
    text = re.sub(r'图片列表:.*', '', text, flags=re.DOTALL)
    lines = text.splitlines()
    content_lines = [line.strip() for line in lines if len(line.strip()) > 10]
    content = '\n'.join(content_lines)
    return content

def analyze_sentiment(text):
    if is_chinese(text):
        s = SnowNLP(text)
        score = s.sentiments  # 0~1
        if score > 0.6:
            label = '正面'
        elif score < 0.4:
            label = '负面'
        else:
            label = '中性'
        return score, label
    else:
        scores = sia.polarity_scores(text)
        compound_score = scores['compound']
        if compound_score >= 0.4:
            label = 'Positive'
        elif compound_score <= -0.4:
            label = 'Negative'
        else:
            label = 'Neutral'
        return compound_score, label

# 统计变量
positive = 0
negative = 0
neutral = 0
positive_articles = []
negative_articles = []
neutral_articles = []

# 遍历articles文件夹中的所有txt文件
for file in os.listdir('articles'):
    if file.endswith('.txt'):
        file_path = os.path.join('articles', file)
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                # 提取标题
                title_match = re.search(r'标题: (.*?)(?:\n|$)', content)
                title = title_match.group(1) if title_match else file
                # title=title.replace('.txt', '')
                # 自动提取正文
                text = extract_main_content(content)
                if not text:
                    continue
                # 进行情感分析
                score, label = analyze_sentiment(text)
                # 分类
                if (is_chinese(text) and label == '正面') or (not is_chinese(text) and label == 'Positive'):
                    positive += 1
                    positive_articles.append((title, score))
                elif (is_chinese(text) and label == '负面') or (not is_chinese(text) and label == 'Negative'):
                    negative += 1
                    negative_articles.append((title, score))
                else:
                    neutral += 1
                    neutral_articles.append((title, score))
        except Exception as e:
            print(f"处理文件 {file} 时出错: {e}")

# 排序
positive_articles.sort(key=lambda x: x[1], reverse=True)
negative_articles.sort(key=lambda x: x[1])
neutral_articles.sort(key=lambda x: abs(x[1]))

# 输出到sentiment_analysis_results.txt
with open('sentiment_analysis_results.txt', 'w', encoding='utf-8-sig') as f:
    f.write("情感分析详细结果\n")
    f.write("==============\n\n")
    f.write(f"汇总统计:\n")
    f.write(f"正向报道: {positive}篇\n")
    f.write(f"负面报道: {negative}篇\n")
    f.write(f"中性报道: {neutral}篇\n")
    f.write(f"总计: {positive + negative + neutral}篇\n\n")
    f.write("正向报道列表 (共{}篇):\n".format(positive))
    for i, (title, score) in enumerate(positive_articles, 1):
        f.write(f"{i}. {title} (得分: {score:.3f})\n")
    f.write("\n负面报道列表 (共{}篇):\n".format(negative))
    for i, (title, score) in enumerate(negative_articles, 1):
        f.write(f"{i}. {title} (得分: {score:.3f})\n")
    f.write("\n中性报道列表 (共{}篇):\n".format(neutral))
    for i, (title, score) in enumerate(neutral_articles, 1):
        f.write(f"{i}. {title} (得分: {score:.3f})\n")

print("\n详细分析结果已保存到 sentiment_analysis_results.txt") 