import pytesseract
from PIL import Image
import fitz
import os

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

doc = fitz.open(r'C:\Users\15787\Desktop\book1\Dog_Man_6.pdf')
out_dir = r'C:\Users\15787\Desktop\book1\extracted_text'
os.makedirs(out_dir, exist_ok=True)

# 章节定义: (文件名, 起始页, 结束页)
chapters = [
    ('chapter02', 28, 51),   # The Sad Guys, p.29-51
    ('chapter03', 51, 66),   # Things Get Worse!, p.52-66
    ('chapter04', 66, 82),   # A Buncha Stuff That Happened Next, p.67-82
    ('chapter05', 82, 92),   # Dog Jail Blues, p.83-92
    ('chapter06', 92, 112),  # Even More Stuff Happens!, p.93-112
    ('chapter07', 112, 121), # Girl Power!, p.113-121
    ('chapter08', 121, 146), # Help Is on the Way, p.122-146
    ('chapter09', 146, 170), # Dog Man: The Major Motion Picture, p.147-170
    ('chapter10', 170, 200), # The Great Cat's Bee, p.171-200
    ('chapter11', 200, 209), # March of the Misfits, p.201-209
    ('appendix', 209, 225),  # Sarah Hatoff News Blog + How to Draw, p.210-225
]

total = len(chapters)
for idx, (name, start, end) in enumerate(chapters, 1):
    print(f'[{idx}/{total}] 正在提取 {name} (第{start+1}-{end}页)...')
    chapter_text = []
    for i in range(start, end):
        if i < doc.page_count:
            page = doc[i]
            pix = page.get_pixmap(dpi=300)
            img = Image.frombytes('RGB', [pix.width, pix.height], pix.samples)
            text = pytesseract.image_to_string(img, lang='eng')
            chapter_text.append(f'===== 第{i+1}页 =====\n{text.strip()}\n')
    
    with open(os.path.join(out_dir, f'{name}_raw.txt'), 'w', encoding='utf-8') as f:
        f.write(''.join(chapter_text))
    print(f'  -> 完成 ({end-start}页)')

doc.close()
print('\n全部提取完成!')
