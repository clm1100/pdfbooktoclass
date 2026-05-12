"""检查示例文本是否有重复引号问题"""
import re

with open('courseware/foreword/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# Find example div content
matches = re.findall(r'<div class="example">(.*?)</div>', html)
print(f"Found {len(matches)} examples")
for m in matches[:5]:
    print(repr(m))
