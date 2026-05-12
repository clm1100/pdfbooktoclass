import pytesseract
from PIL import Image
import fitz

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
doc = fitz.open(r'C:\Users\15787\Desktop\book1\Dog_Man_6.pdf')

# 检查各章节标题页
check_pages = [11, 12, 27, 28, 50, 51, 65, 66, 81, 82, 95, 96, 97, 98, 99, 100, 111, 112, 120, 121, 145, 146, 169, 170, 199, 200]

for i in check_pages:
    if i < doc.page_count:
        page = doc[i]
        pix = page.get_pixmap(dpi=200)
        img = Image.frombytes('RGB', [pix.width, pix.height], pix.samples)
        text = pytesseract.image_to_string(img, lang='eng')
        lines = [l for l in text.split('\n') if l.strip() and len(l.strip()) > 2]
        if lines:
            print(f'第{i+1}页: {" | ".join(lines[:5])}')
        else:
            print(f'第{i+1}页: (空白)')
doc.close()
