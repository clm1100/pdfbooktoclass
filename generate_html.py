"""
Dog Man 6 课件生成器
- 从 analysis/*.json 读取词汇/短语/例句/对白
- 生成 courseware/*/index.html
用法: python generate_html.py
"""

import json
import os

# 各章节配置
CHAPTERS = [
    # (folder, badge, ch_title, subtitle, badge_text, summary, prev, next)
    ('foreword', '📖 前言', 'Foreword: George and Harold\'s Recap', '第5-12页', '📖 前言',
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
    return f'''    <div class="vocab-card">
      <div class="word">{v['word']}</div>
      <div class="meaning">{v['meaning']}</div>
      <div class="example">{v['example']}</div>
    </div>'''

def make_phrase(p):
    return f'''    <div class="phrase-item">
      <div class="phrase">{p['phrase']}</div>
      <div class="meaning">{p['meaning']}</div>
      <div class="example">{p['example']}</div>
    </div>'''

def make_item(i, s, cls=''):
        return f'''    <tr><td><div class="num">{i+1}</div></td><td>
      <div class="eng">{s['english']}</div>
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
    with open(os.path.join(base_dir, 'analysis', f'{folder}_data.json'), 'r', encoding='utf-8') as f:
        data = json.load(f)
    ch = data[folder]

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
  <link rel="stylesheet" href="../style.css">
  <style>
    .dialogue-icon {{ color: var(--accent); }}
  </style>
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
  <link rel="stylesheet" href="style.css">
  <style>
    .book-header {{
      text-align: center;
      padding: 60px 20px 40px;
      background: linear-gradient(135deg, #ff6b35 0%, #ff8c5a 50%, #ffc857 100%);
      color: white;
      border-radius: 0 0 40px 40px;
      margin: -32px -20px 0;
    }}
    .book-header h1 {{
      font-family: var(--font-display);
      font-size: 2.8rem;
      margin-bottom: 8px;
      text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
    }}
    .book-header .book-sub {{
      font-size: 1.2rem;
      opacity: 0.9;
    }}
    .book-header .book-icon {{
      font-size: 4rem;
      margin-bottom: 16px;
      display: block;
    }}
    .book-header .book-author {{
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
      background: var(--card-bg);
      border-radius: var(--radius);
      padding: 16px 24px;
      box-shadow: var(--shadow);
      text-decoration: none;
      color: var(--text);
      transition: transform 0.2s, box-shadow 0.2s;
      border-left: 5px solid var(--primary);
    }}
    .toc-item:hover {{
      transform: translateX(6px);
      box-shadow: 0 6px 24px rgba(0,0,0,0.12);
    }}
    .toc-item .ch-number {{
      font-family: var(--font-display);
      font-size: 1.3rem;
      font-weight: 700;
      color: var(--primary);
      min-width: 80px;
    }}
    .toc-item .ch-info {{ flex: 1; }}
    .toc-item .ch-info .ch-title {{ font-size: 1.05rem; font-weight: 600; }}
    .toc-item .ch-info .ch-pages {{ font-size: 0.85rem; color: var(--text-light); }}
    .toc-item .ch-arrow {{ font-size: 1.3rem; color: var(--primary); opacity: 0.5; }}
    .toc-item.completed {{ border-left-color: var(--success); }}
    .toc-item.completed .ch-number {{ color: var(--success); }}
    .toc-item.completed .ch-arrow {{ color: var(--success); }}
    .toc-stats {{
      text-align: center;
      margin-top: 24px;
      font-size: 0.9rem;
      color: var(--text-light);
      display: flex;
      justify-content: center;
      gap: 24px;
      flex-wrap: wrap;
    }}
    .toc-stats span {{
      background: var(--card-bg);
      padding: 8px 18px;
      border-radius: 20px;
      box-shadow: var(--shadow);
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
