import pytesseract
from PIL import Image
import fitz

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
doc = fitz.open(r'C:\Users\15787\Desktop\book1\Dog_Man_6.pdf')

# 查看第6章附近更精细的页
# 先看90-102页
for i in range(89, 103):
    if i < doc.page_count:
        page = doc[i]
        pix = page.get_pixmap(dpi=200)
        img = Image.frombytes('RGB', [pix.width, pix.height], pix.samples)
        text = pytesseract.image_to_string(img, lang='eng')
        lines = [l for l in text.split('\n') if l.strip() and len(l.strip()) > 2]
        print(f'--- 第{i+1}页 ---')
        if lines:
            for l in lines[:8]:
                print(f'   {l}')
        else:
            print('   (空白/纯图片)')
        print()
doc.close()
