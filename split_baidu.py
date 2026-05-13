"""
统一百度OCR分割脚本 — 支持多书，按配置分割
用法:
  python split_baidu.py dogman4
  python split_baidu.py dogman6

输入: baidu/Dog_Man_X_by_PaddleOCR-VL-1.5.json (JSON数组 或 JSONL)
输出: ocr_split_baiduX/chapter*.txt
"""
import json
import os
import re
import sys

BASE = r'C:\Users\15787\Desktop\book1'

# ═══════════════════════════════════════════
# 书籍配置 — 新增一本书只需加一项
# ═══════════════════════════════════════════

BOOKS = {
    'dogman1': {
        'json_file': 'Dog_Man_1_by_PaddleOCR-VL-1.5.json',
        'pages': [
            ('foreword',  10, 21),
            ('chapter01', 22, 71),
            ('chapter02', 72, 97),
            ('chapter03', 98, 157),
            ('chapter04', 158, 225),
            ('chapter05', 226, 291),
            ('chapter06', 292, 357),
            ('chapter07', 358, 425),
            ('chapter08', 426, 459),
            ('chapter09', 460, 491),
        ],
    },
    'dogman4': {
        'json_file': 'Dog_Man_4_by_PaddleOCR-VL-1.5.json',
        'pages': [
            ('foreword',   5, 12),
            ('chapter01', 13, 28),
            ('chapter02', 29, 44),
            ('chapter03', 45, 54),
            ('chapter04', 55, 74),
            ('chapter05', 75, 88),
            ('chapter06', 89, 112),
            ('chapter07', 113, 146),
            ('chapter08', 147, 170),
            ('chapter09', 171, 182),
            ('chapter10', 183, 220),
            ('chapter11', 221, 225),
        ],
    },
    'dogman2': {
        'json_file': 'Dog_Man_2_by_PaddleOCR-VL-1.5.json',
        'pages': [
            ('foreword',   5, 14),
            ('chapter01', 15, 26),
            ('chapter02', 27, 44),
            ('chapter03', 45, 52),
            ('chapter04', 53, 64),
            ('chapter05', 65, 84),
            ('chapter06', 85, 100),
            ('chapter07', 101, 121),
            ('chapter08', 122, 145),
            ('chapter09', 146, 162),
            ('chapter10', 163, 182),
            ('epilogue',  183, 197),
            ('bonus',     198, 229),
        ],
    },
    'dogman6': {
        'json_file': 'Dog_Man_6.pdf_by_PaddleOCR-VL-1.5.json',
        'pages': [
            ('foreword',   5, 12),
            ('chapter01', 13, 28),
            ('chapter02', 29, 51),
            ('chapter03', 52, 66),
            ('chapter04', 67, 82),
            ('chapter05', 83, 92),
            ('chapter06', 93, 112),
            ('chapter07', 113, 121),
            ('chapter08', 122, 146),
            ('chapter09', 147, 170),
            ('chapter10', 171, 200),
            ('chapter11', 201, 209),
            ('appendix',  210, 225),
        ],
    },
}


def clean_markdown(text):
    text = re.sub(r'<div[^>]*>.*?</div>', '', text, flags=re.DOTALL)
    text = re.sub(r'<img[^>]*>', '', text)
    text = re.sub(r'<[^>]+>', '', text)
    text = re.sub(r'!\[.*?\]\(.*?\)', '', text)
    return text


def load_pages_array(json_path):
    """加载 JSON 数组格式 (每元素=1页) 或 数组包装的batch格式"""
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    pages = {}
    page_idx = 0
    for item in data:
        # 批量格式: 有 result.layoutParsingResults
        if 'result' in item:
            layouts = item['result']['layoutParsingResults']
            for layout in layouts:
                md = layout.get('markdown', {})
                text = md.get('text', '') if isinstance(md, dict) else str(md)
                pages[page_idx] = text
                page_idx += 1
        # 单页格式: 有 markdown
        elif 'markdown' in item:
            md = item.get('markdown', {})
            text = md.get('text', '') if isinstance(md, dict) else str(md)
            pages[page_idx] = text
            page_idx += 1
    return pages


def load_pages_jsonl(json_path):
    """加载 JSONL 格式 (每行=1个batch, 含5页)"""
    with open(json_path, 'r', encoding='utf-8') as f:
        lines = [l.strip() for l in f if l.strip()]
    pages = {}
    page_idx = 0
    for line in lines:
        entry = json.loads(line)
        layouts = entry['result']['layoutParsingResults']
        for layout in layouts:
            md = layout.get('markdown', {})
            if isinstance(md, dict):
                text = md.get('text', '')
            else:
                text = str(md)
            pages[page_idx] = text
            page_idx += 1
    return pages


def load_pages(json_path):
    """自动检测格式并加载所有页文本"""
    with open(json_path, 'r', encoding='utf-8') as f:
        first_char = f.read(1)
        f.seek(0)
        if first_char == '[':
            return load_pages_array(json_path)
        elif first_char == '{':
            return load_pages_jsonl(json_path)
        else:
            raise ValueError(f'无法识别格式: {json_path}')


def split_book(book_key):
    config = BOOKS[book_key]
    json_path = os.path.join(BASE, 'baidu', config['json_file'])
    out_dir = os.path.join(BASE, f'ocr_split_baidu{book_key[-1]}')

    if not os.path.exists(json_path):
        print(f'ERROR: {json_path} 不存在')
        return

    pages = load_pages(json_path)
    total = len(pages)
    print(f'{book_key}: {total} pages loaded from {config["json_file"]}')

    os.makedirs(out_dir, exist_ok=True)

    for name, start_page, end_page in config['pages']:
        start = start_page - 1  # 0-based
        end = min(end_page, total)

        texts = []
        for i in range(start, end):
            if i in pages and pages[i].strip():
                texts.append(pages[i].strip())

        combined = '\n\n'.join(texts)
        combined = clean_markdown(combined)
        combined = re.sub(r'\n{4,}', '\n\n\n', combined)

        out_path = os.path.join(out_dir, f'{name}.txt')
        with open(out_path, 'w', encoding='utf-8') as f:
            f.write(combined)
        print(f'  {name} (p{start_page}-{end_page}): {len(combined)} chars')

    print(f'Done -> {out_dir}/')


def main():
    if len(sys.argv) < 2:
        print('Usage: python split_baidu.py <book_key>')
        print(f'Available: {list(BOOKS.keys())}')
        return

    book_key = sys.argv[1]
    if book_key not in BOOKS:
        print(f'Unknown book: {book_key}')
        print(f'Available: {list(BOOKS.keys())}')
        return

    split_book(book_key)


if __name__ == '__main__':
    main()
