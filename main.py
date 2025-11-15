import os
import re

def sanitize_filename(title):
    """生成合法文件名"""
    return re.sub(r'[\\/*?:"<>|]', '_', title).strip()

def main():
    os.makedirs('articles', exist_ok=True)
    saved_files = []  # 记录保存成功的文件路径

    while True:
        # 输入标题（-1退出，0删除上一篇文章）
        title = input("\n请输入标题（-1退出/0删除上一篇）: ").strip()
        
        if title == '-1':
            break
        elif title == '0':
            if saved_files:
                last_file = saved_files.pop()
                try:
                    os.remove(last_file)
                    print(f"已删除上一篇文章：{last_file}")
                except Exception as e:
                    print(f"删除失败：{e}")
            else:
                print("没有可删除的文章")
            continue

        # 初始化当前文档信息
        current_data = {
            'title': title,
            'url': '',
            'paragraphs': [],
            'images': [],
            'canceled': False
        }

        # 输入网址
        url = input("请输入网址（-1取消）: ").strip()
        if url == '-1':
            print(">> 已取消当前文档创建\n")
            continue
        current_data['url'] = url

        # 输入正文（输入0结束）
        print("请输入正文内容（逐段输入，输入0结束/-1取消）:")
        while True:
            para = input().strip()
            if para == '-1':
                current_data['canceled'] = True
                break
            if para == '0':
                break
            current_data['paragraphs'].append(para)
        
        if current_data['canceled']:
            print(">> 已取消当前文档创建\n")
            continue

        # 输入图片链接（输入0结束）
        print("请输入图片链接（逐条输入，输入0结束/-1取消）:")
        while True:
            img = input().strip()
            if img == '-1':
                current_data['canceled'] = True
                break
            if img == '0':
                break
            current_data['images'].append(img)
        
        if current_data['canceled']:
            print(">> 已取消当前文档创建\n")
            continue

        # 生成并保存文件
        filename = sanitize_filename(current_data['title']) + '.txt'
        filepath = os.path.join('articles', filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(f"标题: {current_data['title']}\n")
                f.write(f"网址: {current_data['url']}\n\n")
                f.write("正文内容:\n")
                f.write('\n\n'.join(current_data['paragraphs']))
                f.write('\n\n')
                
                if current_data['images']:
                    f.write("图片列表:\n")
                    for idx, img in enumerate(current_data['images'], 1):
                        f.write(f"{idx}. {img}\n")
            
            # 记录保存信息
            saved_files.append(filepath)
            print(f"文章已保存至: {filepath}\n")
            
        except Exception as e:
            print(f"保存失败: {e}")

if __name__ == '__main__':
    main()