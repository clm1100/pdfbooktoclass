import re, os

baidu_path = r'C:\Users\15787\Desktop\book1\baidu\Dog_Man_6.pdf_by_PaddleOCR-VL-1.5.md'
out_dir = r'C:\Users\15787\Desktop\book1\extracted_text'
os.makedirs(out_dir, exist_ok=True)

with open(baidu_path, 'r', encoding='utf-8') as f:
    content = f.read()

# 去掉图片标签
def strip_images(text):
    text = re.sub(r'<div\s+style="text-align:\s*center;">.*?</div>', '', text, flags=re.DOTALL)
    text = re.sub(r'<[^>]+>', '', text)
    return text

clean_text = strip_images(content)

# 用更灵活的方式找章节（不区分大小写）
ch_patterns = []
for i in range(1, 12):
    ch_patterns.append(re.compile(r'Chapter\s+' + str(i), re.IGNORECASE))

# 找到每个章节标题的位置
positions = []
for i, pat in enumerate(ch_patterns, 1):
    m = pat.search(clean_text)
    if m:
        positions.append((m.start(), i))
        print(f'第{i}章: 位置 {m.start()}')
    else:
        print(f'⚠️  第{i}章未找到')

positions.sort()
print(f'\n共找到 {len(positions)} 个章节位置')

# 找附录（跳过TOC里的第一次出现，找正文中的实际附录）
# 使用完整的标题"NEWS BLOG WITH SARAH HATOFF"避免匹配TOC
all_positions = [(m.start(), i) for m in re.finditer(r'NEWS BLOG WITH SARAH HATOFF', clean_text)]
print(f'附录标题出现位置: {[p[0] for p in all_positions]}')

# 也找 "Sarah Hatoff" 作为备选
if not all_positions:
    all_positions = [(m.start(), i) for m in re.finditer(r'Sarah Hatoff', clean_text)]
    print(f'Sarah Hatoff 出现位置: {[p[0] for p in all_positions]}')

appendix_pos = -1
for pos, _ in all_positions:
    if pos > 30000:  # 跳过TOC里的，找正文里的
        appendix_pos = pos
        break

# 如果还没找到，试试 "How to Draw"
if appendix_pos < 0:
    how_draw = clean_text.rfind('How to Draw')
    if how_draw > 0:
        appendix_pos = how_draw
        print(f'使用 "How to Draw" 位置: {appendix_pos}')

if appendix_pos > 0:
    positions.append((appendix_pos, 'appendix'))
    print(f'附录正文: 位置 {appendix_pos}')

# 前言 (从 Fore-Foreword 到 Chapter 1)
foreword_start = clean_text.find('Fore-Foreword:')
if foreword_start >= 0 and len(positions) > 0:
    ch1_pos = positions[0][0]
    foreword_text = clean_text[foreword_start:ch1_pos].strip()
    foreword_text = re.sub(r'\n{4,}', '\n\n\n', foreword_text)
    with open(os.path.join(out_dir, 'foreword_baidu.txt'), 'w', encoding='utf-8') as f:
        f.write(foreword_text)
    print(f'✅ foreword: {len(foreword_text)} 字符')

# 各章节
for idx, (pos, ch_num) in enumerate(positions):
    name = f'chapter{ch_num:02d}' if isinstance(ch_num, int) else ch_num
    start = pos
    if idx + 1 < len(positions):
        end = positions[idx + 1][0]
    else:
        end = len(clean_text)
    
    chapter_text = clean_text[start:end].strip()
    chapter_text = re.sub(r'\n{4,}', '\n\n\n', chapter_text)
    
    out_path = os.path.join(out_dir, f'{name}_baidu.txt')
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(chapter_text)
    print(f'✅ {name}: {len(chapter_text)} 字符')

print('\n完成!')
