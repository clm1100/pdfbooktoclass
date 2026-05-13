"""
Dog Man 英文教学课件 — 统一HTML生成引擎

新增一本书只需：
1. 定义 BookConfig（书名、图标、颜色等）
2. 定义 CHAPTERS 列表（每章标题、页码范围、摘要等）
3. 运行 python courseware_engine.py

CSS路径自动计算：
- 章节目录页 (courseware/dogmanX/) → ../style.css
- 章节详情页 (courseware/dogmanX/chapterYY/) → ../../style.css
"""
import json
import os
import re

BASE_DIR = r'C:\Users\15787\Desktop\book1'

FONT_LINK = '<link href="https://fonts.googleapis.com/css2?family=Bangers&family=Fredoka:wght@400;500;600;700&family=Nunito:wght@400;600;700;800&display=swap" rel="stylesheet">'


# ═══════════════════════════════════════════════
# BookConfig — 每本书的元信息
# ═══════════════════════════════════════════════

class BookConfig:
    def __init__(self, *, folder, number, title, subtitle, emoji, logo_emoji,
                 gradient, accent_color, footer_text, analysis_dir, ocr_dir=None):
        self.folder = folder          # 'dogman4'
        self.number = number          # 4
        self.title = title            # 'Dog Man 4'
        self.subtitle = subtitle      # 'Dog Man and Cat Kid'
        self.emoji = emoji            # '🐱' (index hero icon)
        self.logo_emoji = logo_emoji  # '🐱' (top bar logo)
        self.gradient = gradient      # CSS gradient for index header
        self.accent_color = accent_color  # '#1565C0' for toc item accents
        self.footer_text = footer_text    # 'Dog Man: Dog Man and Cat Kid'
        self.analysis_dir = analysis_dir  # 'analysis_dogman4'
        self.ocr_dir = ocr_dir            # 'ocr_split_baidu4' (optional)

    @property
    def chapter_css_path(self):
        """章节详情页CSS路径: courseware/{book}/chapter/ → ../../style.css"""
        return '../../style.css'

    @property
    def index_css_path(self):
        """章节目录页CSS路径: courseware/{book}/ → ../style.css"""
        return '../style.css'

    @property
    def index_home_path(self):
        """从章节目录页返回总首页: courseware/{book}/ → ../../index.html"""
        return '../../index.html'

    @property
    def chapter_home_path(self):
        """从章节详情页返回章节目录: courseware/{book}/chapter/ → ../index.html"""
        return '../index.html'

    @property
    def data_dir(self):
        return os.path.join(BASE_DIR, self.analysis_dir)

    @property
    def output_dir(self):
        return os.path.join(BASE_DIR, 'courseware', self.folder)


# ═══════════════════════════════════════════════
# 模板片段
# ═══════════════════════════════════════════════

def _esc(text):
    return text.replace('"', '\\"')


def make_vocab(v):
    word_text = _esc(v['word'])
    ex_text = _esc(v['example'].strip('"'))
    return f'''    <div class="vocab-card">
      <div class="word">
        <span class="audio-btn" data-text="{word_text}" onclick="speak(this)">🔊</span>
        {v['word'].lower()}
      </div>
      <div class="meaning">{v['meaning']}</div>
      <div class="example">
        <span class="audio-btn audio-btn-sm" data-text="{ex_text}" onclick="speak(this)">🔊</span>
        {v['example']}
      </div>
    </div>'''


def make_phrase(p):
    phrase_text = _esc(p['phrase'])
    ex_text = _esc(p['example'].strip('"'))
    return f'''    <div class="phrase-item">
      <div class="phrase">
        <span class="audio-btn" data-text="{phrase_text}" onclick="speak(this)">🔊</span>
        {p['phrase'].lower()}
      </div>
      <div class="meaning">{p['meaning']}</div>
      <div class="example">
        <span class="audio-btn audio-btn-sm" data-text="{ex_text}" onclick="speak(this)">🔊</span>
        {p['example']}
      </div>
    </div>'''


def make_item(i, s):
    eng_text = _esc(s['english'])
    return f'''    <tr><td><div class="num">{i+1}</div></td><td>
      <div class="eng"><span class="audio-btn" data-text="{eng_text}" onclick="speak(this)">🔊</span> {s['english']}</div>
      <div class="cn">{s['chinese']}</div>
    </td></tr>'''


# ═══════════════════════════════════════════════
# 渲染函数
# ═══════════════════════════════════════════════

def render_chapter(book, ch):
    """渲染单个章节详情页"""
    json_path = os.path.join(book.data_dir, f'{ch["folder"]}_data.json')
    if not os.path.exists(json_path):
        print(f'  SKIP {ch["folder"]}: JSON not found')
        return

    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    content = data[ch['folder']]

    # 加载OCR原文
    ocr_text = ''
    if book.ocr_dir:
        ocr_path = os.path.join(BASE_DIR, book.ocr_dir, f'{ch["folder"]}.txt')
        if os.path.exists(ocr_path):
            with open(ocr_path, 'r', encoding='utf-8') as f:
                raw = f.read().strip()
            ocr_text = re.sub(r'\n{4,}', '\n\n\n', raw)
            if len(ocr_text) > 8000:
                ocr_text = ocr_text[:8000] + '\n\n... (文本过长，已截断)'

    # 渲染四个模块
    vocab_html = '\n'.join(make_vocab(v) for v in content['vocabulary'])
    phrases_html = '\n'.join(make_phrase(p) for p in content['phrases'])
    sentences_html = '\n'.join(make_item(i, s) for i, s in enumerate(content['sentences']))

    dialogues = content.get('dialogues', [])
    if dialogues:
        dialogues_html = '\n'.join(make_item(i, d) for i, d in enumerate(dialogues))
        dialogues_section = f'''
      <div class="section-title">
        <span class="icon">🎭</span>
        <h2>Dialogues · 经典对白</h2>
      </div>
      <table class="sentences-table">
    {dialogues_html}
      </table>'''
        dialogue_count = len(dialogues)
    else:
        dialogues_section = ''
        dialogue_count = 0

    # 导航
    prev_html, next_html = _page_nav(ch)
    top_links = _top_nav(ch)

    subtitle_short = ch['badge_text'].replace('📖 ', '').replace('📎 ', '')

    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{ch['badge']} - {ch['title']} - {book.title} 英文教学课件</title>
  {FONT_LINK}
  <link rel="stylesheet" href="{book.chapter_css_path}">
  <style>
    .dialogue-icon {{ color: var(--accent); }}
    .audio-btn {{
      cursor: pointer; display: inline-block;
      font-size: 1.1rem; margin-right: 4px;
      transition: transform 0.2s; user-select: none;
      vertical-align: middle;
    }}
    .audio-btn:hover {{ transform: scale(1.3); }}
    .audio-btn-sm {{ font-size: 0.85rem; }}
    .vocab-card .word .audio-btn {{ font-size: 1.3rem; }}
    .phrase-item .phrase .audio-btn {{ font-size: 1.2rem; }}
  </style>
  <script>
    function speak(el) {{
      if (window._utterance) {{ window.speechSynthesis.cancel(); }}
      let text = el.getAttribute('data-text') || el.textContent;
      text = text.replace(/^["'"]|["'"]$/g, '');
      window._utterance = new SpeechSynthesisUtterance(text);
      window._utterance.lang = 'en-US';
      window._utterance.rate = 0.85;
      window.speechSynthesis.speak(window._utterance);
    }}
  </script>
</head>
<body>

<div class="top-bar">
  <div class="logo"><span>{book.logo_emoji}</span> {book.title} 英文课件</div>
  <nav>
    <a href="{book.chapter_home_path}" class="back-home">🏠 返回目录</a>
    {top_links}
  </nav>
</div>

<div class="container">

  <div class="hero">
    <div class="chapter-badge">{ch['badge_text']}</div>
    <h1>{ch['title']}</h1>
    <p class="subtitle">{subtitle_short} · {ch['pages']}</p>
  </div>

  <!-- Vocabulary -->
  <div class="section-title">
    <span class="icon">📝</span>
    <h2>Vocabulary · 核心词汇</h2>
  </div>
  <div class="vocab-grid">
{vocab_html}
  </div>

  <!-- Phrases -->
  <div class="section-title">
    <span class="icon">🔤</span>
    <h2>Phrases · 常用短语</h2>
  </div>
  <div class="phrases-list">
{phrases_html}
  </div>

  <!-- Sentences -->
  <div class="section-title">
    <span class="icon">💬</span>
    <h2>Sentences · 经典例句</h2>
  </div>
  <table class="sentences-table">
{sentences_html}
  </table>
{dialogues_section}
  <!-- Summary -->
  <div class="summary-box">
    <h3>🌟 {ch['badge']} 小结</h3>
    <p>{ch['summary']}</p>
    <div class="key-points">
      <span>📝 {len(content['vocabulary'])} 个核心单词</span>
      <span>🔤 {len(content['phrases'])} 个常用短语</span>
      <span>💬 {len(content['sentences'])} 个经典例句</span>
      <span>🎭 {dialogue_count} 段经典对白</span>
    </div>
  </div>

  <div class="page-nav">
    {prev_html}
    {next_html}
  </div>

</div>

<div class="footer">
  <p>📚 {book.footer_text} · 英文教学课件 | 使用 PaddleOCR 提取</p>
</div>

</body>
</html>'''

    out_dir = os.path.join(book.output_dir, ch['folder'])
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(html)
    print(f'  OK {ch["folder"]} ({ch["title"]}) — {len(content["vocabulary"])}词 {len(content["phrases"])}短语 {len(content["sentences"])}句 {dialogue_count}对白')


def render_index(book, chapters):
    """渲染章节目录页"""
    items = ''
    for ch in chapters:
        items += f'''    <a href="{ch["folder"]}/index.html" class="toc-item completed">
      <div class="ch-number">{ch['badge_text']}</div>
      <div class="ch-info">
        <div class="ch-title">{ch['title']}</div>
        <div class="ch-pages">{ch['pages']}</div>
      </div>
      <div class="ch-arrow">→</div>
    </a>
'''

    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{book.title} 英文教学课件</title>
  {FONT_LINK}
  <link rel="stylesheet" href="{book.index_css_path}">
  <style>
    .book-header {{
      text-align: center;
      padding: 60px 20px 40px;
      background: {book.gradient};
      color: white;
      border-bottom: var(--border-comic);
      margin: -32px -20px 0;
      position: relative;
    }}
    .book-header::after {{
      content: '';
      position: absolute;
      bottom: 0; left: 0; right: 0; height: 30px;
      background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1200 30'%3E%3Cpath d='M0,15 C150,25 300,5 450,15 C600,25 750,5 900,15 C1050,25 1200,5 1200,10 L1200,30 L0,30 Z' fill='%23FFF8E1'/%3E%3C/svg%3E") no-repeat bottom/cover;
    }}
    .book-header h1 {{
      font-family: 'Bangers', cursive;
      font-size: clamp(2.5rem, 6vw, 4rem);
      margin-bottom: 4px;
      text-shadow: 4px 4px 0 rgba(0,0,0,0.3), 6px 6px 0 rgba(0,0,0,0.15);
      letter-spacing: 0.03em;
    }}
    .book-header .book-sub {{
      font-family: 'Fredoka', sans-serif;
      font-size: 1.2rem;
      opacity: 0.9;
    }}
    .book-header .book-icon {{
      font-size: 4rem;
      margin-bottom: 8px;
      display: block;
      filter: drop-shadow(3px 3px 0 rgba(0,0,0,0.2));
    }}
    .book-header .book-author {{
      font-family: 'Nunito', sans-serif;
      font-size: 0.95rem;
      opacity: 0.75;
      margin-top: 6px;
    }}
    .toc-grid {{
      display: grid;
      gap: 12px;
      margin-top: 32px;
    }}
    .toc-item {{
      display: flex;
      align-items: center;
      background: #fff;
      border: var(--border-comic);
      border-radius: var(--radius-comic);
      box-shadow: var(--shadow-comic);
      padding: 16px 24px;
      text-decoration: none;
      color: var(--dark);
      transition: transform 0.2s;
    }}
    .toc-item:hover {{
      transform: translateX(8px) rotate(-0.5deg);
      box-shadow: var(--shadow-pop);
      background: var(--yellow);
    }}
    .toc-item .ch-number {{
      font-family: 'Bangers', cursive;
      font-size: 1.4rem;
      color: {book.accent_color};
      min-width: 80px;
      letter-spacing: 0.05em;
    }}
    .toc-item .ch-info {{ flex: 1; }}
    .toc-item .ch-info .ch-title {{ font-family: 'Fredoka', sans-serif; font-size: 1.1rem; font-weight: 600; }}
    .toc-item .ch-info .ch-pages {{ font-family: 'Nunito', sans-serif; font-size: 0.85rem; color: #888; }}
    .toc-item .ch-arrow {{ font-family: 'Bangers', cursive; font-size: 1.5rem; color: {book.accent_color}; opacity: 0.5; }}
    .toc-stats {{
      text-align: center;
      margin-top: 28px;
      display: flex;
      justify-content: center;
      gap: 12px;
      flex-wrap: wrap;
    }}
    .toc-stats span {{
      font-family: 'Fredoka', sans-serif;
      font-weight: 600;
      background: #fff;
      border: 2px solid var(--dark);
      border-radius: 99px;
      padding: 8px 18px;
      box-shadow: 3px 3px 0 rgba(0,0,0,0.6);
      font-size: 0.85rem;
    }}
  </style>
</head>
<body>

<div class="top-bar">
  <div class="logo"><span>{book.logo_emoji}</span> {book.title} 英文课件</div>
  <nav>
    <a href="{book.index_home_path}" class="back-home">🏠 返回首页</a>
  </nav>
</div>

<div class="container">
  <div class="book-header">
    <span class="book-icon">{book.emoji}</span>
    <h1>{book.title}</h1>
    <div class="book-sub">{book.subtitle}</div>
    <div class="book-author">by Dav Pilkey</div>
  </div>

  <div class="toc-grid">
{items}  </div>

  <div class="toc-stats">
    <span>📝 核心词汇</span>
    <span>🔤 常用短语</span>
    <span>💬 经典例句</span>
    <span>🎭 经典对白</span>
  </div>
</div>

<div class="footer">
  <p>📚 {book.footer_text} · 英文教学课件 | 使用 PaddleOCR 提取</p>
</div>

</body>
</html>'''

    path = os.path.join(book.output_dir, 'index.html')
    os.makedirs(book.output_dir, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f'  OK 章节目录页已生成 ({book.folder})')


def _page_nav(ch):
    """章节页面底部导航"""
    prev = ch.get('prev')
    next_info = ch.get('next')
    if prev:
        prev_html = f'<a href="../{prev[0]}/index.html">◀ {prev[1]}</a>'
    else:
        prev_html = '<a class="disabled">◀ 首页</a>'
    if next_info:
        next_html = f'<a href="../{next_info[0]}/index.html">{next_info[1]} ▶</a>'
    else:
        next_html = '<a class="disabled">末尾 ▶</a>'
    return prev_html, next_html


def _top_nav(ch):
    """章节页面顶部导航"""
    links = []
    prev = ch.get('prev')
    next_info = ch.get('next')
    if prev:
        links.append(f'<a href="../{prev[0]}/index.html">{prev[1]}</a>')
    if next_info:
        links.append(f'<a href="../{next_info[0]}/index.html">{next_info[1]}</a>')
    return '\n    '.join(links)


def render_book(book, chapters):
    """为整本书生成所有页面"""
    print(f'=== {book.title} 课件生成 ===\n')
    for ch in chapters:
        render_chapter(book, ch)
    render_index(book, chapters)
    print(f'\nDone! {len(chapters)} chapters + index')
