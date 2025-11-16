import mysql.connector

# 数据库配置
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '1234',
    'database': 'public-opinion-analysis-system',
    'charset': 'utf8mb4'
}

def verify_keywords():
    """验证关键词导入结果"""
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    print("="*60)
    print("关键词数据验证报告")
    print("="*60)
    
    # 统计keywords表
    cursor.execute("SELECT COUNT(*) FROM keywords")
    keywords_count = cursor.fetchone()[0]
    print(f"\n1. keywords表记录数: {keywords_count}")
    
    # 统计不同关键词数量
    cursor.execute("SELECT COUNT(DISTINCT keyword) FROM keywords")
    unique_keywords = cursor.fetchone()[0]
    print(f"   不同关键词数: {unique_keywords}")
    
    # 显示频率最高的前10个关键词
    cursor.execute("""
        SELECT keyword, MAX(frequency) as max_freq, MAX(weight) as max_weight, COUNT(*) as corpus_count
        FROM keywords
        GROUP BY keyword
        ORDER BY max_freq DESC
        LIMIT 10
    """)
    print("\n2. 频率最高的前10个关键词:")
    print("-" * 60)
    for row in cursor.fetchall():
        print(f"   {row[0]:15s} | 频率: {row[1]:4d} | 权重: {row[2]:5.2f} | 关联文章数: {row[3]}")
    
    # 显示部分关键词关联的文章
    cursor.execute("""
        SELECT c.title, k.keyword, k.frequency, k.weight
        FROM keywords k
        JOIN corpus c ON k.corpus_id = c.id
        ORDER BY k.frequency DESC
        LIMIT 10
    """)
    print("\n3. 关键词与文章关联示例 (前10条):")
    print("-" * 60)
    for row in cursor.fetchall():
        title = row[0][:40] + "..." if len(row[0]) > 40 else row[0]
        print(f"   文章: {title}")
        print(f"   关键词: {row[1]} | 频率: {row[2]} | 权重: {row[3]}")
        print("-" * 60)
    
    # 统计每篇文章的关键词数量
    cursor.execute("""
        SELECT corpus_id, COUNT(*) as keyword_count
        FROM keywords
        GROUP BY corpus_id
        ORDER BY keyword_count DESC
        LIMIT 5
    """)
    print("\n4. 关键词最多的前5篇文章:")
    print("-" * 60)
    for row in cursor.fetchall():
        cursor.execute("SELECT title FROM corpus WHERE id = %s", (row[0],))
        title = cursor.fetchone()[0]
        title = title[:40] + "..." if len(title) > 40 else title
        print(f"   {title} | 关键词数: {row[1]}")
    
    print("\n" + "="*60)
    print("验证完成！")
    print("="*60)
    
    cursor.close()
    conn.close()

if __name__ == '__main__':
    verify_keywords()
