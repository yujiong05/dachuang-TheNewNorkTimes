import mysql.connector

# 数据库配置
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '1234',
    'database': 'public-opinion-analysis-system',
    'charset': 'utf8mb4'
}

def verify_hot_keywords():
    """验证热门关键词导入结果"""
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    print("="*60)
    print("热门关键词数据验证报告")
    print("="*60)
    
    # 统计hot_keywords表
    cursor.execute("SELECT COUNT(*) FROM hot_keywords")
    total_count = cursor.fetchone()[0]
    print(f"\n1. hot_keywords表总记录数: {total_count}")
    
    # 按来源统计
    cursor.execute("""
        SELECT source, COUNT(*) as count
        FROM hot_keywords
        GROUP BY source
    """)
    print("\n   按来源分布:")
    for row in cursor.fetchall():
        print(f"   - {row[0]}: {row[1]}条")
    
    # 显示热度最高的前20个关键词
    cursor.execute("""
        SELECT keyword, source, count, heat_score, stat_date
        FROM hot_keywords
        ORDER BY heat_score DESC, count DESC
        LIMIT 20
    """)
    print("\n2. 热度最高的前20个关键词:")
    print("-" * 60)
    print(f"{'关键词':<15} {'来源':<8} {'出现次数':<10} {'热度得分':<10} {'统计日期'}")
    print("-" * 60)
    for row in cursor.fetchall():
        print(f"{row[0]:<15} {row[1]:<8} {row[2]:<10} {row[3]:<10} {row[4]}")
    
    # 统计信息
    cursor.execute("""
        SELECT 
            MIN(count) as min_count,
            MAX(count) as max_count,
            AVG(count) as avg_count,
            MIN(heat_score) as min_score,
            MAX(heat_score) as max_score,
            AVG(heat_score) as avg_score
        FROM hot_keywords
    """)
    stats = cursor.fetchone()
    print("\n3. 统计信息:")
    print("-" * 60)
    print(f"   出现次数 - 最小: {stats[0]}, 最大: {stats[1]}, 平均: {round(stats[2], 2)}")
    print(f"   热度得分 - 最小: {stats[3]}, 最大: {stats[4]}, 平均: {round(stats[5], 2)}")
    
    # 按统计日期分组
    cursor.execute("""
        SELECT stat_date, COUNT(*) as count
        FROM hot_keywords
        GROUP BY stat_date
        ORDER BY stat_date DESC
    """)
    print("\n4. 按统计日期分布:")
    print("-" * 60)
    for row in cursor.fetchall():
        print(f"   {row[0]}: {row[1]}条记录")
    
    print("\n" + "="*60)
    print("验证完成！")
    print("="*60)
    
    cursor.close()
    conn.close()

if __name__ == '__main__':
    verify_hot_keywords()
