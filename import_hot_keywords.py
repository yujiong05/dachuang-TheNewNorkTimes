import pandas as pd
import mysql.connector
from datetime import datetime, date

# 数据库配置
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '1234',
    'database': 'public-opinion-analysis-system',
    'charset': 'utf8mb4'
}

def import_hot_keywords():
    """从Excel文件导入热门关键词到数据库"""
    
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
    
    success_count = 0
    error_count = 0
    
    # 使用今天的日期作为统计日期
    stat_date = date.today()
    
    # 遍历Excel中的每一行
    for index, row in df.iterrows():
        try:
            keyword = str(row['词语']).strip()
            count = int(row['出现次数'])
            
            # 计算热度得分（基于频率，归一化到0-100）
            max_count = df['出现次数'].max()
            heat_score = round((count / max_count) * 100, 2)
            
            # 插入到hot_keywords表
            # source设置为'usa'表示美国媒体来源
            insert_sql = """
                INSERT INTO hot_keywords (keyword, source, count, heat_score, stat_date)
                VALUES (%s, %s, %s, %s, %s)
            """
            
            cursor.execute(insert_sql, (keyword, 'usa', count, heat_score, stat_date))
            success_count += 1
            
            if (index + 1) % 20 == 0:
                print(f"已处理 {index + 1} 条记录...")
                
        except Exception as e:
            print(f"处理第 {index + 1} 行 ({keyword}) 时出错: {e}")
            error_count += 1
            continue
    
    # 提交事务
    conn.commit()
    
    # 关闭连接
    cursor.close()
    conn.close()
    
    print("\n" + "="*50)
    print(f"热门关键词导入完成！")
    print(f"成功导入: {success_count} 条")
    print(f"失败: {error_count} 条")
    print(f"统计日期: {stat_date}")
    print("="*50)

if __name__ == '__main__':
    import_hot_keywords()
