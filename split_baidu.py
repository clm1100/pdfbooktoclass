"""从Baidu OCR markdown按页分割并分配给各章节"""
import re, os

with open('baidu/Dog_Man_6.pdf_by_PaddleOCR-VL-1.5.md', 'r', encoding='utf-8') as f:
    content = f.read()

# 删除所有HTML img标签
cleaned = re.sub(r'<div style="text-align: center;">.*?</div>\s*', '', content, flags=re.DOTALL)
cleaned = re.sub(r'<img[^>]*>', '', cleaned)

# 按markdown_0, markdown_1, ... 标记分割（每页开始标记）
pages = re.split(r'(?=<!--markdown_)', cleaned)
print(f'Found {len(pages)} page sections')

# 章节起始页索引（0-based）
CHAPTER_PAGES = {
    'foreword': 4,      # p5  Fore-Foreword
    'chapter01': 12,    # p13 Chapter 1
    'chapter02': 28,    # p29 Chapter 2
    'chapter03': 51,    # p52 Chapter 3
    'chapter04': 66,    # p67 Chapter 4  
    'chapter05': 82,    # p83 Chapter 5
    'chapter06': 92,    # p93 Chapter 6
    'chapter07': 112,   # p113 Chapter 7
    'chapter08': 121,   # p122 Chapter 8
    'chapter09': 146,   # p147 Chapter 9
    'chapter10': 170,   # p171 Chapter 10
    'chapter11': 200,   # p201 Chapter 11
    'appendix': 209,    # p210 Appendix
}

ch_names = list(CHAPTER_PAGES.keys())
ch_starts = list(CHAPTER_PAGES.values())

os.makedirs('ocr_split', exist_ok=True)

for i, ch_name in enumerate(ch_names):
    start = ch_starts[i]
    end = ch_starts[i + 1] if i + 1 < len(ch_starts) else 225  # total pages
    
    ch_pages = pages[start:end] if end <= len(pages) else pages[start:]
    
    text_parts = []
    for pg in ch_pages:
        lines = pg.strip().split('\n')
        meaningful = [l.strip() for l in lines 
                     if l.strip() 
                     and not l.strip().startswith('<!--markdown_')]
        if meaningful:
            text_parts.append('\n'.join(meaningful))
    
    text = '\n\n'.join(text_parts)
    
    with open(f'ocr_split/{ch_name}.txt', 'w', encoding='utf-8') as f:
        f.write(text)
    
    lines = [l for l in text.split('\n') if l.strip()]
    preview = lines[0][:80] if lines else '(empty)'
    print(f'{ch_name} (p{start}-{end-1}): {len(text)} chars, ~{len(lines)} lines')
    if lines:
        print(f'  首行: {preview}')

print('\nDone!')
