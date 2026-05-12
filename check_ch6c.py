import pytesseract
from PIL import Image
import fitz

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
doc = fitz.open(r'C:\Users\15787\Desktop\book1\Dog_Man_6.pdf')

# 详细查看103-112页的内容
for i in range(102, 113):
    if i < doc.page_count:
        page = doc[i]
        pix = page.get_pixmap(dpi=200)
        img = Image.frombytes('RGB', [pix.width, pix.height], pix.samples)
        text = pytesseract.image_to_string(img, lang='eng')
        lines = [l for l in text.split('\n') if l.strip()]
        print(f'--- 第{i+1}页 ({len(lines)}行) ---')
        for l in lines[:10]:
            print(f'  {l}')
        print()
doc.close()
