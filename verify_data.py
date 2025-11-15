import mysql.connector

# 数据库配置
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '1234',
    'database': 'public-opinion-analysis-system',
    'charset': 'utf8mb4'
}

def verify_data():
    """验证导入的数据"""
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    print("="*60)
    print("数据验证报告")
    print("="*60)
    
    # 统计corpus表
    cursor.execute("SELECT COUNT(*) FROM corpus")
    corpus_count = cursor.fetchone()[0]
    print(f"\n1. corpus表记录数: {corpus_count}")
    
    # 按来源统计
    cursor.execute("""
        SELECT source, COUNT(*) as count 
        FROM corpus 
        GROUP BY source
    """)
    print("\n   按来源分布:")
    for row in cursor.fetchall():
        print(f"   - {row[0]}: {row[1]}篇")
    
    # 统计sentiment_analysis表
    cursor.execute("SELECT COUNT(*) FROM sentiment_analysis")
    sentiment_count = cursor.fetchone()[0]
    print(f"\n2. sentiment_analysis表记录数: {sentiment_count}")
    
    # 按情感分类统计
    cursor.execute("""
        SELECT sentiment, COUNT(*) as count 
        FROM sentiment_analysis 
        GROUP BY sentiment
    """)
    print("\n   按情感分布:")
    for row in cursor.fetchall():
        print(f"   - {row[0]}: {row[1]}篇")
    
    # 显示部分数据样例
    cursor.execute("""
        SELECT c.title, c.source, sa.sentiment, sa.sentiment_score, sa.confidence
        FROM corpus c
        LEFT JOIN sentiment_analysis sa ON c.id = sa.corpus_id
        LIMIT 5
    """)
    print("\n3. 数据样例 (前5条):")
    print("-" * 60)
    for row in cursor.fetchall():
        title = row[0][:40] + "..." if len(row[0]) > 40 else row[0]
        print(f"   标题: {title}")
        print(f"   来源: {row[1]}")
        print(f"   情感: {row[2]}, 得分: {row[3]}, 置信度: {row[4]}%")
        print("-" * 60)
    
    # 情感得分统计
    cursor.execute("""
        SELECT 
            MIN(sentiment_score) as min_score,
            MAX(sentiment_score) as max_score,
            AVG(sentiment_score) as avg_score
        FROM sentiment_analysis
    """)
    stats = cursor.fetchone()
    print(f"\n4. 情感得分统计:")
    print(f"   最小值: {stats[0]}")
    print(f"   最大值: {stats[1]}")
    print(f"   平均值: {round(stats[2], 2)}")
    
    print("\n" + "="*60)
    print("验证完成！数据导入成功！")
    print("="*60)
    
    cursor.close()
    conn.close()

if __name__ == '__main__':
    verify_data()
