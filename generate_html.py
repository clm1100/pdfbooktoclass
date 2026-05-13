"""
Dog Man 6 课件生成器
- 从 analysis/*.json 读取词汇/短语/例句/对白
- 生成 courseware/*/index.html
用法: python generate_html.py
"""

import json
import os

# Google Fonts 链接（复用 teaching_guide 样式）
FONT_LINK = '<link href="https://fonts.googleapis.com/css2?family=Bangers&family=Fredoka:wght@400;500;600;700&family=Nunito:wght@400;600;700;800&display=swap" rel="stylesheet">'

# 各章节配置
CHAPTERS = [
    ('foreword', '📖 前言', "Foreword: George and Harold's Recap", '第5-12页', '📖 前言',
     'George和Harold回顾了Dog Man的起源——警察与警犬的意外结合。三个新反派"The Fleas"登场了！',
     None, ('chapter01', '① 第1章')),
    ('chapter01', '📖 第1章', 'Two Messages', '第13-28页', '📖 第1章',
     '局长收到神秘专递信却被Dog Man毁了！Petey努力"变好"只坚持了16分钟。新反派"The Fleas"登场。',
     ('foreword', '📖 前言'), ('chapter02', '② 第2章')),
    ('chapter02', '📖 第2章', 'The Sad Guys', '第29-51页', '📖 第2章',
     'Petey努力变好但总是失败，跳蚤们开始行动了！Petey收到爸爸的消息后前去救援。',
     ('chapter01', '① 第1章'), ('chapter03', '③ 第3章')),
    ('chapter03', '📖 第3章', 'Things Get Worse!', '第52-66页', '📖 第3章',
     '三只跳蚤用缩小枪对付Petey的机器人。Dog Man被误会是银行劫匪被捕入狱！一场精彩的误会就此展开。',
     ('chapter02', '② 第2章'), ('chapter04', '④ 第4章')),
    ('chapter04', '📖 第4章', "A Buncha Stuff That Happened Next", '第67-82页', '📖 第4章',
     'Dog Man被判14狗年苦役！朋友们不相信他有罪，开始调查真相。线索越来越多！',
     ('chapter03', '③ 第3章'), ('chapter05', '⑤ 第5章')),
    ('chapter05', '📖 第5章', 'Dog Jail Blues', '第83-92页', '📖 第5章',
     'Dog Man被送进狗监狱。他手上有证据但法官不理会。监狱里其他狗不接纳他，但营救计划在酝酿！',
     ('chapter04', '④ 第4章'), ('chapter06', '⑥ 第6章')),
    ('chapter06', '📖 第6章', 'Even More Stuff Happens!', '第93-112页', '📖 第6章',
     '监狱里Dog Man做苦力——拉雪橇运狗屎上山！Petey和80-HD计划营救他。Petey的笑话时间又到了！',
     ('chapter05', '⑤ 第5章'), ('chapter07', '⑦ 第7章')),
    ('chapter07', '📖 第7章', 'Girl Power!', '第113-121页', '📖 第7章',
     'Yolay、Sarah和Zuzu组成女生侦探组！调查报道+嗅觉追踪，女孩们的力量不容小觑！',
     ('chapter06', '⑥ 第6章'), ('chapter08', '⑧ 第8章')),
    ('chapter08', '📖 第8章', 'Help Is on the Way', '第122-146页', '📖 第8章',
     '女生组追查监狱长不怀好意的证据。监狱里新朋友给Dog Man带来温暖。Petey的蠕虫笑话！',
     ('chapter07', '⑦ 第7章'), ('chapter09', '⑨ 第9章')),
    ('chapter09', '📖 第9章', 'Dog Man: The Major Motion Picture', '第147-170页', '📖 第9章',
     'Dog Man电影上映！跳蚤帮冒充Dog Man抢劫，释放活体喷雾怪物。Petey思考：怎样成为伟大的猫？',
     ('chapter08', '⑧ 第8章'), ('chapter10', '⑩ 第10章')),
    ('chapter10', '📖 第10章', "The Great Cat's Bee", '第171-200页', '📖 第10章',
     'Petey决心成为伟大的猫！黏土怪物Claymation Philly作乱引发火灾，Dog Man勇敢救人！',
     ('chapter09', '⑨ 第9章'), ('chapter11', '⑪ 第11章')),
    ('chapter11', '📖 第11章', 'March of the Misfits', '第201-209页', '📖 第11章',
     '大家庆祝拯救世界。Dog Man因被称为"misfit"难过，但每个人都觉得——接纳自己才是最重要的！',
     ('chapter10', '⑩ 第10章'), ('appendix', '📎 附录')),
    ('appendix', '📎 附录', 'Sarah Hatoff News Blog + How to Draw', '第210-225页', '📎 附录',
     'Sarah Hatoff新闻博客报道火灾后续——七只狗被赦免并找到温暖的家。Dog Man 11预告！',
     ('chapter11', '⑪ 第11章'), None),
]

def make_vocab(v):
    word_text = v['word'].replace('"', '\\"')
    ex_text = v['example'].strip('"').replace('"', '\\"')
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
    phrase_text = p['phrase'].replace('"', '\\"')
    ex_text = p['example'].strip('"').replace('"', '\\"')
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

def make_item(i, s, cls=''):
        eng_text = s['english'].replace('"', '\\"')
        return f'''    <tr><td><div class="num">{i+1}</div></td><td>
      <div class="eng"><span class="audio-btn" data-text="{eng_text}" onclick="speak(this)">🔊</span> {s['english']}</div>
      <div class="cn">{s['chinese']}</div>
    </td></tr>'''

def page_nav(prev, next_info):
    """生成页面底部导航"""
    if prev:
        prev_html = f'<a href="../{prev[0]}/index.html">◀ {prev[1]}</a>'
    else:
        prev_html = '<a class="disabled">◀ 首页</a>'
    if next_info:
        next_html = f'<a href="../{next_info[0]}/index.html">{next_info[1]} ▶</a>'
    else:
        next_html = '<a class="disabled">末尾 ▶</a>'
    return prev_html, next_html

def top_nav(prev, next_info):
    """生成顶部导航链接"""
    links = []
    if prev:
        links.append(f'<a href="../{prev[0]}/index.html">{prev[1]}</a>')
    if next_info:
        links.append(f'<a href="../{next_info[0]}/index.html">{next_info[1]}</a>')
    return '\n    '.join(links)

def render_chapter(folder, badge, ch_title, subtitle, badge_text, summary, prev, next_info):
    base_dir = r'C:\Users\15787\Desktop\book1'
    data_dir = os.path.join(base_dir, 'analysis_dogman6')
    with open(os.path.join(data_dir, f'{folder}_data.json'), 'r', encoding='utf-8') as f:
        data = json.load(f)
    ch = data[folder]
    
    # 加载原文文本（百度OCR提取）
    ocr_text = ''
    ocr_path = os.path.join(base_dir, 'ocr_split_baidu6', f'{folder}.txt')
    if os.path.exists(ocr_path):
        with open(ocr_path, 'r', encoding='utf-8') as f:
            raw = f.read().strip()
        ocr_text = re.sub(r'\n{4,}', '\n\n\n', raw)
        if len(ocr_text) > 8000:
            ocr_text = ocr_text[:8000] + '\n\n... (文本过长，已截断)'

    # 渲染各模块
    vocab_html = '\n'.join(make_vocab(v) for v in ch['vocabulary'])
    phrases_html = '\n'.join(make_phrase(p) for p in ch['phrases'])
    sentences_html = '\n'.join(make_item(i, s) for i, s in enumerate(ch['sentences']))
    
    dialogues = ch.get('dialogues', [])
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

    prev_html, next_html = page_nav(prev, next_info)
    top_links = top_nav(prev, next_info)

    subtitle_short = badge_text.replace('📖 ','').replace('📎 ','')
    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{badge} - {ch_title} - Dog Man 6 英文教学课件</title>
  <link rel="stylesheet" href="../../style.css">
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
  <div class="logo"><span>🐶</span> Dog Man 6 英文课件</div>
  <nav>
    <a href="../index.html" class="back-home">🏠 返回目录</a>
    {top_links}
  </nav>
</div>

<div class="container">

  <div class="hero">
    <div class="chapter-badge">{badge_text}</div>
    <h1>{ch_title}</h1>
    <p class="subtitle">{subtitle_short} · {subtitle}</p>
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
    <h3>🌟 {badge} 小结</h3>
    <p>{summary}</p>
    <div class="key-points">
      <span>📝 {len(ch['vocabulary'])} 个核心单词</span>
      <span>🔤 {len(ch['phrases'])} 个常用短语</span>
      <span>💬 {len(ch['sentences'])} 个经典例句</span>
      <span>🎭 {dialogue_count} 段经典对白</span>
    </div>
  </div>

  <div class="page-nav">
    {prev_html}
    {next_html}
  </div>

</div>

<div class="footer">
  <p>📚 Dog Man: Brawl of the Wild · 英文教学课件 | 使用 PaddleOCR 提取</p>
</div>

</body>
</html>'''

    out_dir = os.path.join(base_dir, 'courseware', folder)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(html)
    print(f'✅ {folder} ({ch_title}) — {len(ch["vocabulary"])}词 {len(ch["phrases"])}短语 {len(ch["sentences"])}句 {dialogue_count}对白')

def render_index():
    base_dir = r'C:\Users\15787\Desktop\book1'
    items = ''
    for folder, badge, ch_title, subtitle, badge_text, summary, prev, next_info in CHAPTERS:
        items += f'''    <a href="{folder}/index.html" class="toc-item completed">
      <div class="ch-number">{badge_text}</div>
      <div class="ch-info">
        <div class="ch-title">{ch_title}</div>
        <div class="ch-pages">{subtitle}</div>
      </div>
      <div class="ch-arrow">→</div>
    </a>
'''
    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Dog Man 6 英文教学课件</title>
  {FONT_LINK}
  <link rel="stylesheet" href="style.css">
  <style>
    .book-header {{
      text-align: center;
      padding: 60px 20px 40px;
      background: linear-gradient(135deg, var(--red) 0%, var(--orange) 50%, var(--purple) 100%);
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
      color: var(--red);
      min-width: 80px;
      letter-spacing: 0.05em;
    }}
    .toc-item .ch-info {{ flex: 1; }}
    .toc-item .ch-info .ch-title {{ font-family: 'Fredoka', sans-serif; font-size: 1.1rem; font-weight: 600; }}
    .toc-item .ch-info .ch-pages {{ font-family: 'Nunito', sans-serif; font-size: 0.85rem; color: #888; }}
    .toc-item .ch-arrow {{ font-family: 'Bangers', cursive; font-size: 1.5rem; color: var(--red); opacity: 0.5; }}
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
  <div class="logo"><span>🐶</span> Dog Man 6 英文课件</div>
  <nav>
    <span style="color:rgba(255,255,255,0.7);font-size:0.9rem;">📚 全部章节</span>
  </nav>
</div>

<div class="container">
  <div class="book-header">
    <span class="book-icon">🐕</span>
    <h1>Dog Man 6</h1>
    <div class="book-sub">Brawl of the Wild</div>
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
  <p>📚 Dog Man: Brawl of the Wild · 英文教学课件 | 使用 PaddleOCR 提取</p>
</div>

</body>
</html>'''
    path = os.path.join(base_dir, 'courseware', 'index.html')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f'✅ 首页已生成')

def main():
    print('=== Dog Man 6 课件生成器 ===\n')
    for folder, badge, ch_title, subtitle, badge_text, summary, prev, next_info in CHAPTERS:
        render_chapter(folder, badge, ch_title, subtitle, badge_text, summary, prev, next_info)
    render_index()
    print(f'\n✅ 全部完成! 共 {len(CHAPTERS)} 个章节')

if __name__ == '__main__':
    main()
