"""
Dog Man 4 课件生成器
从 analysis_dogman4/*.json 读取数据
生成 courseware/dogman4/*/index.html

用法: python generate_html_dogman4.py
"""

import json
import os

BASE_DIR = r'C:\Users\15787\Desktop\book1'

FONT_LINK = '<link href="https://fonts.googleapis.com/css2?family=Bangers&family=Fredoka:wght@400;500;600;700&family=Nunito:wght@400;600;700;800&display=swap" rel="stylesheet">'

CHAPTERS = [
    ('foreword', '📖 前言', "Foreword: Behind the Scenes", '第5-12页', '📖 前言',
     'George和Harold回顾了Dog Man的起源。老师让他们读经典文学《伊甸之东》，他们受到启发要写新的Dog Man故事！',
     None, ('chapter01', '① 第1章')),
    ('chapter01', '📖 第1章', 'The Kitty Sitter', '第13-28页', '📖 第1章',
     '局长收到神秘婴儿看护！"SuspicionfLame"女士自称顶级猫咪保姆。Petey努力修理80-HD机器人。Li\'l Petey有了新家！',
     ('foreword', '📖 前言'), ('chapter02', '② 第2章')),
    ('chapter02', '📖 第2章', 'Hollywood Hero', '第29-44页', '📖 第2章',
     '好莱坞导演Sam Hamilton来拍Dog Man电影！Yolay Caprese作为世界顶级特技演员加入。Dog Man成了Yolay的保镖，但总是搞砸事情。',
     ('chapter01', '① 第1章'), ('chapter03', '③ 第3章')),
    ('chapter03', '📖 第3章', 'The Talk', '第45-54页', '📖 第3章',
     'Petey跟Li\'l Petey谈心。Petey想教儿子走邪恶之路，但Li\'l Petey拒绝做坏事。父子之间的善恶价值观冲突！',
     ('chapter02', '② 第2章'), ('chapter04', '④ 第4章')),
    ('chapter04', '📖 第4章', 'An Aching Kind of Growing', '第55-74页', '📖 第4章',
     'Dog Man电影开拍！明星阵容登场。坏蛋们伪装成老奶奶混入片场，准备搞破坏。豪华的机器人场景暗藏危机！',
     ('chapter03', '③ 第3章'), ('chapter05', '⑤ 第5章')),
    ('chapter05', '📖 第5章', 'The Dog-Man', '第75-88页', '📖 第5章',
     'Dog Man在片场不断搞砸——把大明星绊倒、放屁毁了重要场景。Yolay被炒鱿鱼。如果再发生一件坏事，Dog Man也要被开除！',
     ('chapter04', '④ 第4章'), ('chapter06', '⑥ 第6章')),
    ('chapter06', '📖 第6章', 'The Bark Knight Rises', '第89-112页', '📖 第6章',
     'Dog Man被赶出片场！Li\'l Petey失踪，Cat Kid求助。Dog Man挖隧道潜入Gassy Behemoth片场，被保安追得到处跑！',
     ('chapter05', '⑤ 第5章'), ('chapter07', '⑦ 第7章')),
    ('chapter07', '📖 第7章', "A Buncha Stuff That Happened Next", '第113-146页', '📖 第7章',
     'Cat Kid自称"Cat Kid"！他设下圈套绑架了Yolay。机器人热狗控制器丢失，片场一片混乱。Cat Kid内心的善恶斗争开始了！',
     ('chapter06', '⑥ 第6章'), ('chapter08', '⑧ 第8章')),
    ('chapter08', '📖 第8章', 'Destroy All Weenies', '第147-170页', '📖 第8章',
     '机器人热狗暴动！英雄小队集结——Supa-Fang、Chief Man和"钱包女士"一起对抗热狗大军。但大家嘲笑他们是史上最蠢超级英雄！',
     ('chapter07', '⑦ 第7章'), ('chapter09', '⑨ 第9章')),
    ('chapter09', '📖 第9章', 'Cannery Grow', '第171-182页', '📖 第9章',
     'Petey想要超级生长喷雾让怪物变大。他去Cannery Grow商店购买，却被店员的各种会员卡问题折磨得抓狂！',
     ('chapter08', '⑧ 第8章'), ('chapter10', '⑩ 第10章')),
    ('chapter10', '📖 第10章', 'Beast of Eden', '第183-220页', '📖 第10章',
     'Cat Kid教会80-HD什么是真正的自由——"Thou mayest"（你可以选择）。Solar Panels替换原子电池！80-HD选择做好朋友，一起拯救世界！',
     ('chapter09', '⑨ 第9章'), ('chapter11', '⑪ 第11章')),
    ('chapter11', '📖 第11章', 'Of Rice and Yen', '第221-225页', '📖 第11章',
     'Petey被抓进猫监狱。他说自己永远不会完美，但Cat Kid告诉他：不必完美，才能变好。三个好朋友在一起快乐地生活！',
     ('chapter10', '⑩ 第10章'), None),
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
    links = []
    if prev:
        links.append(f'<a href="../{prev[0]}/index.html">{prev[1]}</a>')
    if next_info:
        links.append(f'<a href="../{next_info[0]}/index.html">{next_info[1]}</a>')
    return '\n    '.join(links)

def render_chapter(folder, badge, ch_title, subtitle, badge_text, summary, prev, next_info):
    json_path = os.path.join(BASE_DIR, 'analysis_dogman4', f'{folder}_data.json')
    if not os.path.exists(json_path):
        print(f'⚠️ {json_path} 不存在，跳过')
        return
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    ch = data[folder]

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
  <title>{badge} - {ch_title} - Dog Man 4 英文教学课件</title>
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
  <div class="logo"><span>🐱</span> Dog Man 4 英文课件</div>
  <nav>
    <a href="../../index.html" class="back-home">🏠 返回首页</a>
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
  <p>📚 Dog Man: Dog Man and Cat Kid · 英文教学课件 | 使用 PaddleOCR 提取</p>
</div>

</body>
</html>'''

    out_dir = os.path.join(BASE_DIR, 'courseware', 'dogman4', folder)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(html)
    print(f'[OK] {folder} ({ch_title}) — {len(ch["vocabulary"])}词 {len(ch["phrases"])}短语 {len(ch["sentences"])}句 {dialogue_count}对白')

def render_index():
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
  <title>Dog Man 4 英文教学课件</title>
  {FONT_LINK}
  <link rel="stylesheet" href="../style.css">
  <style>
    .book-header {{
      text-align: center;
      padding: 60px 20px 40px;
      background: linear-gradient(135deg, #1565C0 0%, #42A5F5 50%, #7C4DFF 100%);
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
      color: #1565C0;
      min-width: 80px;
      letter-spacing: 0.05em;
    }}
    .toc-item .ch-info {{ flex: 1; }}
    .toc-item .ch-info .ch-title {{ font-family: 'Fredoka', sans-serif; font-size: 1.1rem; font-weight: 600; }}
    .toc-item .ch-info .ch-pages {{ font-family: 'Nunito', sans-serif; font-size: 0.85rem; color: #888; }}
    .toc-item .ch-arrow {{ font-family: 'Bangers', cursive; font-size: 1.5rem; color: #1565C0; opacity: 0.5; }}
  </style>
</head>
<body>

<div class="top-bar">
  <div class="logo"><span>🐱</span> Dog Man 4 英文课件</div>
  <nav>
    <a href="../../index.html" class="back-home">🏠 返回首页</a>
  </nav>
</div>

<div class="container">
  <div class="book-header">
    <span class="book-icon">🐱</span>
    <h1>Dog Man 4</h1>
    <div class="book-sub">Dog Man and Cat Kid</div>
    <div class="book-author">by Dav Pilkey</div>
  </div>

  <div class="toc-grid">
{items}  </div>

</div>

<div class="footer">
  <p>📚 Dog Man: Dog Man and Cat Kid · 英文教学课件 | 使用 PaddleOCR 提取</p>
</div>

</body>
</html>'''
    path = os.path.join(BASE_DIR, 'courseware', 'dogman4', 'index.html')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f'[OK] 首页已生成 (dogman4)')


def main():
    print('=== Dog Man 4 课件生成器 ===\n')
    for folder, badge, ch_title, subtitle, badge_text, summary, prev, next_info in CHAPTERS:
        render_chapter(folder, badge, ch_title, subtitle, badge_text, summary, prev, next_info)
    render_index()
    print(f'\n[OK] 全部完成! 共 {len(CHAPTERS)} 个章节')

if __name__ == '__main__':
    main()
