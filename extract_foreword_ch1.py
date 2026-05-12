import pytesseract
from PIL import Image
import fitz
import os

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

doc = fitz.open(r'C:\Users\15787\Desktop\book1\Dog_Man_6.pdf')
out_dir = r'C:\Users\15787\Desktop\book1\extracted_text'
os.makedirs(out_dir, exist_ok=True)

# 前言: p.5-12 (索引4-11)
# 第1章: p.13-28 (索引12-27)
# 也提取目录页p.5以备参考

# 提取前言
foreword_text = []
for i in range(4, 12):  # pages 5-12
    if i < doc.page_count:
        page = doc[i]
        pix = page.get_pixmap(dpi=300)
        img = Image.frombytes('RGB', [pix.width, pix.height], pix.samples)
        text = pytesseract.image_to_string(img, lang='eng')
        foreword_text.append(f'===== 第{i+1}页 =====\n{text.strip()}\n')

with open(os.path.join(out_dir, 'foreword_raw.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(foreword_text))
print(f'前言已提取: {len(foreword_text)}页')

# 提取第1章
ch1_text = []
for i in range(12, 28):  # pages 13-28
    if i < doc.page_count:
        page = doc[i]
        pix = page.get_pixmap(dpi=300)
        img = Image.frombytes('RGB', [pix.width, pix.height], pix.samples)
        text = pytesseract.image_to_string(img, lang='eng')
        ch1_text.append(f'===== 第{i+1}页 =====\n{text.strip()}\n')

with open(os.path.join(out_dir, 'chapter01_raw.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(ch1_text))
print(f'第1章已提取: {len(ch1_text)}页')

doc.close()
print('提取完成!')
