import re, os

# 读取百度OCR markdown
baidu_path = r'C:\Users\15787\Desktop\book1\baidu\Dog_Man_6.pdf_by_PaddleOCR-VL-1.5.md'
out_dir = r'C:\Users\15787\Desktop\book1\extracted_text'
os.makedirs(out_dir, exist_ok=True)

with open(baidu_path, 'r', encoding='utf-8') as f:
    content = f.read()

# 去掉所有图片标签（保留文字）
def strip_images(text):
    # 去掉 <div style="text-align:center">...</div> 图片包裹
    text = re.sub(r'<div\s+style="text-align:\s*center;">.*?</div>', '', text, flags=re.DOTALL)
    # 去掉其他零散HTML标签
    text = re.sub(r'<[^>]+>', '', text)
    return text

clean_text = strip_images(content)

# 章节标题关键词（用于分割）
chapters = {
    'foreword': ('Fore-Foreword:', 'Chapter 1'),
    'chapter01': ('Chapter 1', 'Chapter 2'),
    'chapter02': ('Chapter 2', 'Chapter 3'),
    'chapter03': ('Chapter 3', 'Chapter 4'),
    'chapter04': ('Chapter 4', 'Chapter 5'),
    'chapter05': ('Chapter 5', 'Chapter 6'),
    'chapter06': ('Chapter 6', 'Chapter 7'),
    'chapter07': ('Chapter 7', 'Chapter 8'),
    'chapter08': ('Chapter 8', 'Chapter 9'),
    'chapter09': ('Chapter 9', 'Chapter 10'),
    'chapter10': ('Chapter 10', 'Chapter 11'),
    'chapter11': ('Chapter 11', 'Sarah Hatoff'),
    'appendix': ('Sarah Hatoff', None),
}

for name, (start, end) in chapters.items():
    # 找起始位置
    start_idx = clean_text.find(start)
    if start_idx == -1:
        print(f'⚠️  未找到 {name} 的起始标记: {start}')
        continue
    
    if end:
        end_idx = clean_text.find(end, start_idx + len(start))
        if end_idx == -1:
            print(f'⚠️  未找到 {name} 的结束标记: {end}')
            end_idx = len(clean_text)
    else:
        end_idx = len(clean_text)
    
    chapter_text = clean_text[start_idx:end_idx].strip()
    
    # 清理多余空行
    chapter_text = re.sub(r'\n{4,}', '\n\n\n', chapter_text)
    
    # 保存
    out_path = os.path.join(out_dir, f'{name}_baidu.txt')
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(chapter_text)
    print(f'✅ {name}: {len(chapter_text)} 字符')

print('\n全部提取完成!')
