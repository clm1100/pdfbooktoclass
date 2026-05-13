"""
分析PDF章节结构
用法: python analyze_chapters.py Dog_Man_4.pdf
"""

import fitz
import sys
from pathlib import Path

def analyze(pdf_name: str):
    pdf_path = Path(__file__).parent / pdf_name
    if not pdf_path.exists():
        print(f"❌ 找不到: {pdf_path}")
        return

    doc = fitz.open(str(pdf_path))
    print(f"📄 {pdf_name}: {doc.page_count} 页\n")
    print("页号 | 文本长度 | 前80字符")
    print("-" * 80)
    
    for i in range(doc.page_count):
        text = doc[i].get_text().strip()
        # 清理文本
        clean = ' '.join(text.split())[:80] if text else '(blank/图片)'
        print(f"p{i+1:3d} | len={len(text):4d} | {clean}")

    doc.close()

if __name__ == "__main__":
    pdf = sys.argv[1] if len(sys.argv) > 1 else "Dog_Man_4.pdf"
    analyze(pdf)
