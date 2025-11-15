import mysql.connector

# 数据库配置
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '1234',
    'database': 'public-opinion-analysis-system',
    'charset': 'utf8mb4'
}

def clear_tables():
    """清空相关表的数据"""
    print("正在连接数据库...")
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    try:
        # 禁用外键检查
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        
        # 清空表
        print("正在清空sentiment_analysis表...")
        cursor.execute("TRUNCATE TABLE sentiment_analysis")
        
        print("正在清空corpus表...")
        cursor.execute("TRUNCATE TABLE corpus")
        
        # 启用外键检查
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
        
        conn.commit()
        print("数据清空完成！")
        
    except Exception as e:
        print(f"清空数据时出错: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

if __name__ == '__main__':
    clear_tables()
    
    # 导入数据
    print("\n开始导入数据...")
    import import_to_mysql
    import_to_mysql.import_data()
