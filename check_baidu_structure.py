import json, re, os

BASE = r'C:\Users\15787\Desktop\book1'

with open(os.path.join(BASE, 'baidu', 'Dog_Man_6.pdf_by_PaddleOCR-VL-1.5.json'), 'r', encoding='utf-8') as f:
    pages = json.load(f)

print(f"Total pages: {len(pages)}")

# Check structure of first page
p0 = pages[0]
print(f"Keys: {list(p0.keys())}")
print(f"markdown type: {type(p0['markdown'])}")
if isinstance(p0['markdown'], dict):
    md = p0['markdown']
    print(f"markdown keys: {list(md.keys())}")
    text = md.get('text', '')
    print(f"First 200 chars: {text[:200]}")
elif isinstance(p0['markdown'], str):
    print(f"First 200 chars: {p0['markdown'][:200]}")

# Check a page with text (page 7 or 8, which should be foreword content)
for i in [6, 7, 8]:
    p = pages[i]
    md = p.get('markdown', {})
    text = md.get('text', '') if isinstance(md, dict) else str(md)
    if text.strip():
        preview = text.strip().replace('\n', ' ')[:120]
        print(f"\nPage {i}: {preview}")
