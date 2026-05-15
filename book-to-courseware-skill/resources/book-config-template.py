"""
Book Config Template — 新增一本书的 HTML 生成脚本模板

使用方法:
  1. 复制此文件到项目根目录，命名为 generate_html_dogmanX.py
  2. 修改 BookConfig 和 CHAPTERS 配置
  3. 运行: python generate_html_dogmanX.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from courseware_engine import BookConfig, render_book


# ═══════════════════════════════════════════════
# 1. 书籍配置
# ═══════════════════════════════════════════════

book = BookConfig(
    folder='dogmanX',             # courseware 下的子目录名
    number=0,                     # 书序号
    title='Dog Man X',            # 书名
    subtitle='Subtitle Here',     # 副标题
    emoji='🐶',                   # 首页 icon
    logo_emoji='🐶',             # 顶部栏 logo
    gradient='linear-gradient(135deg, #E53935 0%, #FF6F00 100%)',  # 目录页 header 渐变
    accent_color='#E53935',       # 强调色
    footer_text='Dog Man X by Dav Pilkey',
    analysis_dir='analysis_dogmanX',    # 素材 JSON 所在目录
    ocr_dir='ocr_split_baiduX',         # OCR 分割文本所在目录
)


# ═══════════════════════════════════════════════
# 2. 章节列表
# ═══════════════════════════════════════════════

CHAPTERS = [
    {
        'folder': 'foreword',
        'badge': '📖 Foreword',
        'badge_text': '📖 Foreword',
        'title': 'Foreword: Title',
        'pages': 'p5-12',
        'summary': '本章为前言部分，介绍了...',
        'prev': None,
        'next': ('chapter01', 'Chapter 1'),
    },
    {
        'folder': 'chapter01',
        'badge': '📖 Chapter 01',
        'badge_text': '📖 Chapter 01',
        'title': 'Chapter 1: Title',
        'pages': 'p13-28',
        'summary': '本章讲述了...',
        'prev': ('foreword', 'Foreword'),
        'next': ('chapter02', 'Chapter 2'),
    },
    # ... 继续添加更多章节
]


# ═══════════════════════════════════════════════
# 3. 生成
# ═══════════════════════════════════════════════

if __name__ == '__main__':
    render_book(book, CHAPTERS)
