import pytesseract
from PIL import Image
import fitz

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
doc = fitz.open(r'C:\Users\15787\Desktop\book1\Dog_Man_6.pdf')

# 保存关键章节页面的截图供查看
# 页12（索引11）- 可能是第1章标题页
# 页28 - 可能是第2章标题页
# 页51 - 可能是第3章标题页
# 页66 - 可能是第4章标题页
# 页82 - 可能是第5章标题页
# 页92 - 可能是第6章标题页
# 页112 - 可能是第7章标题页
# 页121 - 可能是第8章标题页
# 页146 - 可能是第9章标题页
# 页170 - 可能是第10章标题页
# 页200 - 可能是第11章标题页

chapter_title_pages = [11, 27, 50, 65, 81, 91, 111, 120, 145, 169, 199]

import os
save_dir = r'C:\Users\15787\Desktop\book1\chapter_screenshots'
os.makedirs(save_dir, exist_ok=True)

for idx, i in enumerate(chapter_title_pages):
    if i < doc.page_count:
        page = doc[i]
        pix = page.get_pixmap(dpi=200)
        img = Image.frombytes('RGB', [pix.width, pix.height], pix.samples)
        img.save(os.path.join(save_dir, f'page_{i+1}.png'))
        print(f'已保存第{i+1}页')

print('完成!')
doc.close()
