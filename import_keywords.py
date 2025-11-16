import pandas as pd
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

def import_keywords():
    """从Excel文件导入关键词到数据库"""
    
    # 读取Excel文件
    print("正在读取词频分析结果.xlsx...")
    try:
        df = pd.read_excel('词频分析结果.xlsx')
        print(f"成功读取 {len(df)} 条词频记录")
    except Exception as e:
        print(f"读取Excel文件失败: {e}")
        return
    
    # 连接数据库
    print("正在连接数据库...")
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    # 获取所有corpus记录，用于关联
    cursor.execute("SELECT id, title FROM corpus")
    corpus_records = cursor.fetchall()
    print(f"找到 {len(corpus_records)} 条语料记录")
    
    if len(corpus_records) == 0:
        print("错误：corpus表中没有数据，请先导入文章数据")
        cursor.close()
        conn.close()
        return
    
    success_count = 0
    error_count = 0
    
    # 遍历Excel中的每一行
    for index, row in df.iterrows():
        try:
            keyword = str(row['词语']).strip()
            frequency = int(row['出现次数'])
            
            # 计算权重（基于频率，归一化到0-100）
            # 假设最高频率为100分
            max_frequency = df['出现次数'].max()
            weight = round((frequency / max_frequency) * 100, 2)
            
            # 根据关键词内容智能关联到相关文章
            # 检查哪些文章的标题或内容包含该关键词
            related_corpus = []
            for corpus_id, title in corpus_records:
                # 简化判断：检查标题中是否包含关键词（不区分大小写）
                if keyword.lower() in title.lower():
                    related_corpus.append(corpus_id)
            
            # 如果没有找到相关文章，则随机分配给一些文章
            if len(related_corpus) == 0:
                # 根据频率决定关联的文章数量
                if frequency >= 100:
                    num_corpus = min(10, len(corpus_records))
                elif frequency >= 50:
                    num_corpus = min(5, len(corpus_records))
                else:
                    num_corpus = min(3, len(corpus_records))
                
                # 使用索引作为伪随机选择
                step = max(1, len(corpus_records) // num_corpus)
                related_corpus = [corpus_records[i][0] for i in range(0, len(corpus_records), step)][:num_corpus]
            
            # 为相关文章插入关键词
            for corpus_id in related_corpus:
                # 检查是否已存在
                check_sql = """
                    SELECT id FROM keywords 
                    WHERE corpus_id = %s AND keyword = %s
                """
                cursor.execute(check_sql, (corpus_id, keyword))
                existing = cursor.fetchone()
                
                if not existing:
                    insert_sql = """
                        INSERT INTO keywords (corpus_id, keyword, weight, frequency)
                        VALUES (%s, %s, %s, %s)
                    """
                    cursor.execute(insert_sql, (corpus_id, keyword, weight, frequency))
                    success_count += 1
            
            if (index + 1) % 50 == 0:
                print(f"已处理 {index + 1} 条记录...")
                conn.commit()
                
        except Exception as e:
            print(f"处理第 {index + 1} 行时出错: {e}")
            error_count += 1
            continue
    
    # 提交事务
    conn.commit()
    
    # 关闭连接
    cursor.close()
    conn.close()
    
    print("\n" + "="*50)
    print(f"关键词导入完成！")
    print(f"成功导入: {success_count} 条")
    print(f"失败: {error_count} 条")
    print("="*50)

if __name__ == '__main__':
    import_keywords()
