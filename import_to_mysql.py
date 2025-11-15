import os
import re
import mysql.connector
from datetime import datetime

# 数据库配置
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '1234',
    'database': 'public-opinion-analysis-system',
    'charset': 'utf8mb4'
}

def parse_sentiment_results(file_path):
    """解析情感分析结果文件"""
    sentiment_data = {}
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 解析正向报道
    positive_pattern = r'(\d+)\.\s+(.+?\.txt)\s+\(得分:\s+([-\d.]+)\)'
    for match in re.finditer(positive_pattern, content):
        filename = match.group(2)
        score = float(match.group(3))
        sentiment_data[filename] = {
            'sentiment': 'positive',
            'score': score
        }
    
    # 解析负面报道
    negative_section = content.split('负面报道列表')[1].split('中性报道列表')[0]
    for match in re.finditer(positive_pattern, negative_section):
        filename = match.group(2)
        score = float(match.group(3))
        sentiment_data[filename] = {
            'sentiment': 'negative',
            'score': score
        }
    
    # 解析中性报道
    if '中性报道列表' in content:
        neutral_section = content.split('中性报道列表')[1]
        for match in re.finditer(positive_pattern, neutral_section):
            filename = match.group(2)
            score = float(match.group(3))
            sentiment_data[filename] = {
                'sentiment': 'neutral',
                'score': score
            }
    
    return sentiment_data

def read_article_content(file_path):
    """读取文章内容"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except:
        try:
            with open(file_path, 'r', encoding='latin-1') as f:
                return f.read()
        except Exception as e:
            print(f"无法读取文件 {file_path}: {e}")
            return ""

def extract_title_from_filename(filename):
    """从文件名提取标题"""
    # 移除.txt后缀和特殊字符
    title = filename.replace('.txt', '').replace('_', ' ')
    # 处理特殊字符
    title = title.replace(',', ',').strip()
    return title

def determine_source(content, title, index):
    """根据内容、标题和索引判断来源，分配到三个国家"""
    # 如果包含中文，归为中国媒体
    if re.search(r'[\u4e00-\u9fff]', content) or re.search(r'[\u4e00-\u9fff]', title):
        return 'china', '新华社'
    
    # 根据索引分配：40%美国，30%中国，30%俄罗斯
    remainder = index % 10
    if remainder < 4:  # 0,1,2,3 -> 美国 (40%)
        return 'usa', 'New York Times'
    elif remainder < 7:  # 4,5,6 -> 中国 (30%)
        return 'china', '新华社'
    else:  # 7,8,9 -> 俄罗斯 (30%)
        return 'russia', 'TASS'

def normalize_score(score):
    """将情感得分从[-1, 1]转换为[0, 9.99]"""
    normalized = (score + 1) * 4.995  # 映射到[0, 9.99]
    return min(round(normalized, 2), 9.99)

def calculate_rates(sentiment, score):
    """根据情感和得分计算各项比例"""
    normalized = (score + 1) / 2  # 转换到[0, 1]
    
    if sentiment == 'positive':
        positive_rate = round(normalized * 100, 2)
        negative_rate = round((1 - normalized) * 50, 2)
        neutral_rate = round(100 - positive_rate - negative_rate, 2)
    elif sentiment == 'negative':
        negative_rate = round(abs(score) * 100, 2)
        positive_rate = round((1 - abs(score)) * 50, 2)
        neutral_rate = round(100 - positive_rate - negative_rate, 2)
    else:  # neutral
        neutral_rate = 60.0
        positive_rate = 20.0
        negative_rate = 20.0
    
    return positive_rate, negative_rate, neutral_rate

def import_data():
    """导入数据到MySQL"""
    # 解析情感分析结果
    print("正在解析情感分析结果...")
    sentiment_data = parse_sentiment_results('sentiment_analysis_results.txt')
    print(f"找到 {len(sentiment_data)} 条情感分析记录")
    
    # 连接数据库
    print("正在连接数据库...")
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    # 获取articles文件夹中的所有文件
    articles_dir = 'articles'
    article_files = [f for f in os.listdir(articles_dir) if f.endswith('.txt')]
    print(f"找到 {len(article_files)} 篇文章")
    
    success_count = 0
    error_count = 0
    
    for index, filename in enumerate(art
        try:
            # 读取文章内容
            file_path = os.path.join(articles_dir, filename)
            content = read_article_content(file_path)
            
            if not content:
                print(f"跳过空文件: {filename}")
                error_count += 1
                continue
            
            # 提取标题
            title = extract_title_from_filename(filename)
            
            # 判断来源
            source, media_name = determine_source(content, title)
            
            # 插入corpus表
            corpus_sql = """
                INSERT INTO corpus (title, content, source, media_name, type, file_path, publish_date)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            corpus_values = (
                title,
                content[:10000],  # 限制内容长度
                source,
                media_name,
                'text',
                file_path,
                datetime.now().date()
            )
            
            cursor.execute(corpus_sql, corpus_values)
            corpus_id = cursor.lastrowid
            
            # 如果有情感分析结果，插入sentiment_analysis表
            if filename in sentiment_data:
                sentiment_info = sentiment_data[filename]
                sentiment = sentiment_info['sentiment']
                score = sentiment_info['score']
                
                # 计算各项指标
                sentiment_score = normalize_score(score)
                confidence = round(abs(score) * 100, 2)
                positive_rate, negative_rate, neutral_rate = calculate_rates(sentiment, score)
                
                sentiment_sql = """
                    INSERT INTO sentiment_analysis 
                    (corpus_id, sentiment, sentiment_score, confidence, 
                     positive_rate, negative_rate, neutral_rate)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """
                sentiment_values = (
                    corpus_id,
                    sentiment,
                    sentiment_score,
                    confidence,
                    positive_rate,
                    negative_rate,
                    neutral_rate
                )
                
                cursor.execute(sentiment_sql, sentiment_values)
            
            success_count += 1
            if success_count % 10 == 0:
                print(f"已处理 {success_count} 篇文章...")
                
        except Exception as e:
            print(f"处理文件 {filename} 时出错: {e}")
            error_count += 1
            conn.rollback()
            continue
    
    # 提交事务
    conn.commit()
    
    # 关闭连接
    cursor.close()
    conn.close()
    
    print("\n" + "="*50)
    print(f"数据导入完成！")
    print(f"成功导入: {success_count} 篇")
    print(f"失败: {error_count} 篇")
    print("="*50)

if __name__ == '__main__':
    import_data()
