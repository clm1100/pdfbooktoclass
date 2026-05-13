"""
从百度OCR JSONL结果中按章节分割Dog_Man_4的文本

章节定义 (基于 TOC - PaddleOCR 提取):
  Foreword:  Behind the Scenes        p5-p12  (索引4-11)
  Ch 1:      The Kitty Sitter         p13-p28 (索引12-27)
  Ch 2:      Hollywood Hero           p29-p44 (索引28-43)
  Ch 3:      The Talk                 p45-p54 (索引44-53)
  Ch 4:      An Aching Kind of Growing p55-p74 (索引54-73)
  Ch 5:      The Dog-Man              p75-p88 (索引74-87)
  Ch 6:      The Bark Knight Rises    p89-p112(索引88-111)
  Ch 7:      A Buncha Stuff...        p113-p146(索引112-145)
  Ch 8:      Destroy All Weenies      p147-p170(索引146-169)
  Ch 9:      Cannery Grow             p171-p182(索引170-181)
  Ch 10:     Beast of Eden            p183-p220(索引182-219)
  Ch 11:     Of Rice and Yen          p221-p225+(索引220-224+)
"""

import json, os, re
from pathlib import Path

BASE_DIR = Path(__file__).parent
JSON_PATH = BASE_DIR / "baidu" / "Dog_Man_4_by_PaddleOCR-VL-1.5.json"
OUT_DIR = BASE_DIR / "ocr_split_dogman4"

# 章节页范围 (1-based page number → chapter)
CHAPTER_RANGES = [
    ("foreword",   5, 12),
    ("chapter01", 13, 28),
    ("chapter02", 29, 44),
    ("chapter03", 45, 54),
    ("chapter04", 55, 74),
    ("chapter05", 75, 88),
    ("chapter06", 89, 112),
    ("chapter07", 113, 146),
    ("chapter08", 147, 170),
    ("chapter09", 171, 182),
    ("chapter10", 183, 220),
    ("chapter11", 221, 225),  # 可能有更多，先到261
]

def clean_markdown(text):
    """清理markdown文本：去HTML标签、多余空行"""
    text = re.sub(r'<div[^>]*>.*?</div>', '', text, flags=re.DOTALL)
    text = re.sub(r'<img[^>]*>', '', text)
    text = re.sub(r'<[^>]+>', '', text)
    text = re.sub(r'\n{4,}', '\n\n\n', text)
    return text.strip()

def main():
    # 读取JSONL (每行一个JSON对象)
    with open(JSON_PATH, 'r', encoding='utf-8') as f:
        content = f.read()
    
    entries = []
    for line in content.strip().split('\n'):
        line = line.strip()
        if line:
            entries.append(json.loads(line))
    
    print(f"📄 共 {len(entries)} 个条目 (每5页一个batch)")
    
    # 构建 页索引 → markdown文本 的映射
    page_md = {}
    page_idx = 0
    for entry in entries:
        result = entry.get("result", {})
        layouts = result.get("layoutParsingResults", [])
        data_info = result.get("dataInfo", {})
        num_pages = data_info.get("numPages", 1)
        
        for i, layout in enumerate(layouts):
            md = layout.get("markdown", {})
            if isinstance(md, dict):
                text = md.get("text", "")
            else:
                text = str(md)
            page_md[page_idx] = text
            page_idx += 1
    
    total_pages = len(page_md)
    print(f"📖 实际 {total_pages} 页有数据")
    
    # 按章节分割
    os.makedirs(OUT_DIR, exist_ok=True)
    
    total_chars = 0
    for ch_name, start_page, end_page in CHAPTER_RANGES:
        # page_md 键是 0-based，对应 page_number-1
        start_idx = start_page - 1
        end_idx = min(end_page, total_pages)
        
        texts = []
        for i in range(start_idx, end_idx):
            if i in page_md:
                t = page_md[i].strip()
                if t:
                    texts.append(t)
        
        combined = clean_markdown('\n\n'.join(texts))
        
        out_path = OUT_DIR / f"{ch_name}.txt"
        with open(out_path, 'w', encoding='utf-8') as f:
            f.write(combined)
        
        print(f"✅ {ch_name} (p{start_page}-{end_page}): {len(combined)} chars")
        total_chars += len(combined)
    
    # 剩余页
    last_end = CHAPTER_RANGES[-1][2]
    if last_end < total_pages:
        remaining_texts = []
        for i in range(last_end, total_pages):
            if i in page_md:
                t = page_md[i].strip()
                if t:
                    remaining_texts.append(t)
        if remaining_texts:
            combined = clean_markdown('\n\n'.join(remaining_texts))
            out_path = OUT_DIR / "remaining.txt"
            with open(out_path, 'w', encoding='utf-8') as f:
                f.write(combined)
            print(f"📌 remaining (p{last_end+1}-{total_pages}): {len(combined)} chars")
    
    print(f"\n📊 总计: {total_chars} chars / {total_pages} 页")

if __name__ == "__main__":
    main()
