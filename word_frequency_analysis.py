import os
import re
import pandas as pd
from collections import Counter
import string
import jieba

def extract_main_content(text):
    """自动提取正文内容，适配多种格式：去除明显的标题、元数据、图片列表等"""
    text = re.sub(r'图片列表:.*', '', text, flags=re.DOTALL)
    lines = text.splitlines()
    content_lines = [line.strip() for line in lines if len(line.strip()) > 10]
    content = '\n'.join(content_lines)
    return content

def is_chinese(text):
    zh_count = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
    return zh_count > max(5, len(text) // 20)

def is_pure_english(word):
    return re.fullmatch(r'[a-z]+', word) is not None

def is_pure_chinese(word):
    return re.fullmatch(r'[\u4e00-\u9fff]+', word) is not None and len(word) > 1

def tokenize_text(text):
    if is_chinese(text):
        words = list(jieba.cut(text))
        words = [w for w in words if is_pure_chinese(w)]
    else:
        text = text.lower()
        translator = str.maketrans('', '', string.punctuation + "'\"")
        text = text.translate(translator)
        words = text.split()
        words = [word for word in words if is_pure_english(word)]
    return words

def normalize_words(words, lang='en'):
    if lang == 'zh':
        return words
    normalized = []
    for word in words:
        if word.endswith('s') and len(word) > 3:
            singular = word[:-1]
            normalized.append(singular)
        else:
            normalized.append(word)
    return normalized

def get_stopwords():
    # 英文停用词
    stop_words_en = {
        'a', 'an', 'the', 'and', 'or', 'but', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'in', 'on', 'at', 'to', 'for', 'with', 'by',
        'about', 'against', 'between', 'into', 'through', 'during', 'before', 'after', 'above', 'below', 'from', 'up', 'down', 'of', 'off', 'over',
        'under', 'again', 'further', 'then', 'once', 'here', 'there', 'when', 'where', 'why', 'how', 'all', 'any', 'both', 'each', 'few', 'more',
        'most', 'other', 'some', 'such', 'no', 'nor', 'not', 'only', 'own', 'same', 'so', 'than', 'too', 'very', 'can', 'will', 'just', 'should',
        'now', 'that', 'this', 'it', 'its', 'has', 'have', 'had', 'would', 'could', 'says', 'said', 'which', 'they', 'their', 'them', 'these', 'those',
        'who', 'what', 'whom', 'whose', 'may', 'might', 'must', 'shall', 'since', 'does', 'did', 'done', 'doing', 'do', 'you', 'your', 'our', 'we',
        'he', 'she', 'him', 'her', 'his', 'hers', 'my', 'me', 'mine', 'am', 'im', 'also', 'as', 'if', 'because', 'while', 'until', 'unless', 'although',
        'though', 'despite', 'however', 'nevertheless', 'nonetheless', 'therefore', 'thus', 'hence', 'consequently', 'accordingly', 'rather', 'instead',
        'moreover', 'furthermore', 'additionally', 'besides', 'likewise', 'similarly', 'get', 'got', 'getting', 'make', 'made', 'making', 'take', 'took', 'taking',
        'say', 'saying', 'go', 'going', 'went', 'come', 'coming', 'came', 'year', 'day', 'time', 'way', 'use', 'used', 'using', 'one', 'two', 'three', 'four',
        'five', 'six', 'seven', 'eight', 'nine', 'ten', 'etc', 'et', 'al', 'mr', 'mrs', 'ms', 'dr', 'said', 'like', 'would', 'could', 'also', 'even', 'still', 'yet',
        'much', 'many', 'every', 'per', 'cent', 'percent', 'new', 'news', 'said', 'say', 'see', 'seen', 'let', 'make', 'made', 'us', 'u', 'i', 'ii', 'iii', 'iv', 'v',
        'vi', 'vii', 'viii', 'ix', 'x', 'xi', 'xii', 'xiii', 'xiv', 'xv', 'xvi', 'xvii', 'xviii', 'xix', 'xx', 'page', 'pages', 'copyright', 'reuters', 'ap', 'times', 'nytimes', 'ny', 'york', 'ing', 'english', 'ch', 'en', 'will', 'must', 'should', 'might', 'may', 'can', 'cannot', 'could', 'would', 'shall', 'whose', 'whom', 'where', 'when', 'how', 'why', 'which', 'who', 'what', 'that', 'this', 'these', 'those', 'there', 'here', 'then', 'than', 'thus', 'hence', 'however', 'although', 'though', 'because', 'while', 'until', 'unless', 'since', 'if', 'as', 'so', 'just', 'not', 'no', 'nor', 'only', 'own', 'same', 'such', 'too', 'very', 'more', 'most', 'other', 'some', 'any', 'all', 'both', 'each', 'few', 'further', 'again', 'once', 'now', 'down', 'off', 'out', 'over', 'under', 'above', 'below', 'between', 'against', 'during', 'before', 'after', 'from', 'up', 'by', 'with', 'about', 'into', 'through', 'to', 'at', 'on', 'in', 'of', 'for', 'be', 'been', 'being', 'am', 'is', 'are', 'was', 'were', 'has', 'have', 'had', 'do', 'does', 'did', 'doing', 'will', 'would', 'should', 'can', 'could', 'may', 'might', 'must', 'shall', 'it', 'its', 'he', 'she', 'they', 'them', 'their', 'his', 'her', 'you', 'your', 'we', 'our', 'us', 'me', 'my', 'mine', 'him', 'hers', 'im', 'also', 'said', 'says', 'get', 'got', 'getting', 'make', 'making', 'take', 'taking', 'go', 'going', 'went', 'come', 'coming', 'came', 'see', 'seen', 'let', 'say', 'saying', 'year', 'day', 'time', 'way', 'use', 'used', 'using', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'etc', 'et', 'al', 'mr', 'mrs', 'ms', 'dr', 'page', 'pages', 'copyright', 'reuters', 'ap', 'times', 'nytimes', 'ny', 'york'
    }
    # 中文常用停用词（可根据需要扩充）
    stop_words_zh = set([
        '的', '了', '和', '是', '在', '我', '有', '就', '不', '人', '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这', '那', '吧', '吗', '还', '为', '但', '与', '及', '或', '被', '并', '等', '被', '及', '与', '等', '并', '其', '他', '她', '它', '我们', '你们', '他们', '她们', '它们', '我', '你', '他', '她', '它', '之', '其', '而', '并', '及', '等', '与', '着', '啊', '啦', '呢', '嘛', '哦', '呀', '呗', '吧', '吗', '么', '嘛', '呀', '呗', '啊', '啦', '哦'
    ])
    return stop_words_en, stop_words_zh

def analyze_articles():
    articles_dir = 'articles'
    all_words = []
    if not os.path.exists(articles_dir):
        print(f"错误: {articles_dir}文件夹不存在")
        return
    article_files = [f for f in os.listdir(articles_dir) if f.endswith('.txt')]
    if not article_files:
        print(f"错误: {articles_dir}文件夹中没有txt文件")
        return
    print(f"开始分析{len(article_files)}篇文章...")
    stop_words_en, stop_words_zh = get_stopwords()
    for filename in article_files:
        file_path = os.path.join(articles_dir, filename)
        with open(file_path, 'r', encoding='utf-8') as f:
            raw = f.read()
        content = extract_main_content(raw)
        if not content:
            print(f"警告: 无法从{filename}中提取正文内容")
            continue
        lang = 'zh' if is_chinese(content) else 'en'
        words = tokenize_text(content)
        if lang == 'en':
            words = [w for w in words if w not in stop_words_en]
        else:
            words = [w for w in words if w not in stop_words_zh]
        words = normalize_words(words, lang=lang)
        all_words.extend(words)
    word_count = Counter(all_words)
    total_words = len(all_words)
    top_100 = word_count.most_common(100)
    df_freq = pd.DataFrame(top_100, columns=['词语', '出现次数'])
    df_freq['频率'] = df_freq['出现次数'] / total_words
    df_freq['频率'] = df_freq['频率'].apply(lambda x: f"{x*100:.4f}%")
    output_file = '词频分析结果.xlsx'
    with pd.ExcelWriter(output_file, engine='xlsxwriter') as writer:
        df_freq.to_excel(writer, sheet_name='词频分析', index=False)
        workbook = writer.book
        ws1 = writer.sheets['词频分析']
        ws1.set_column('A:A', 15)
        ws1.set_column('B:B', 10)
        ws1.set_column('C:C', 10)
        header_format = workbook.add_format({
            'bold': True,
            'text_wrap': True,
            'valign': 'top',
            'fg_color': '#D7E4BC',
            'border': 1
        })
        for col_num, value in enumerate(df_freq.columns.values):
            ws1.write(0, col_num, value, header_format)
    print(f"分析完成，共分析了{total_words}个词语")
    print(f"结果已保存到: {output_file}")

if __name__ == '__main__':
    analyze_articles() 