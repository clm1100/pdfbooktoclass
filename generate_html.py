import json
import os

# HTML模板
HTML_TEMPLATE = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title} - Dog Man 6 英文教学课件</title>
  <link rel="stylesheet" href="../style.css">
</head>
<body>

<div class="top-bar">
  <div class="logo"><span>🐶</span> Dog Man 6 英文课件</div>
  <nav>
    <a href="../index.html" class="back-home">🏠 返回目录</a>
    {nav_links}
  </nav>
</div>

<div class="container">

  <div class="hero">
    <div class="chapter-badge">{badge}</div>
    <h1>{ch_title}</h1>
    <p class="subtitle">{subtitle}</p>
  </div>

  <div class="section-title">
    <span class="icon">📝</span>
    <h2>Vocabulary · 核心词汇</h2>
  </div>
  <div class="vocab-grid">
{vocab_html}
  </div>

  <div class="section-title">
    <span class="icon">🔤</span>
    <h2>Phrases · 常用短语</h2>
  </div>
  <div class="phrases-list">
{phrases_html}
  </div>

  <div class="section-title">
    <span class="icon">💬</span>
    <h2>Sentences · 经典例句</h2>
  </div>
  <table class="sentences-table">
{sentences_html}
  </table>

  <div class="summary-box">
    <h3>🌟 {ch_title} 小结</h3>
    <p>{summary}</p>
    <div class="key-points">
      <span>📝 {vocab_count} 个核心单词</span>
      <span>🔤 {phrase_count} 个常用短语</span>
      <span>💬 {sent_count} 个经典例句</span>
    </div>
  </div>

</div>

<div class="footer">
  <p>📚 Dog Man: Brawl of the Wild · 英文教学课件 | 使用 Tesseract OCR 提取</p>
</div>

</body>
</html>'''

def make_vocab(v):
    return f'''    <div class="vocab-card">
      <div class="word">{v['word']}</div>
      <div class="meaning">{v['meaning']}</div>
      <div class="example">"{v['example']}"</div>
    </div>'''

def make_phrase(p):
    return f'''    <div class="phrase-item">
      <div class="phrase">{p['phrase']}</div>
      <div class="meaning">{p['meaning']}</div>
      <div class="example">"{p['example']}"</div>
    </div>'''

def make_sentence(i, s):
    return f'''    <tr><td><div class="num">{i+1}</div></td><td>
      <div class="eng">"{s['english']}"</div>
      <div class="cn">{s['chinese']}</div>
    </td></tr>'''

chapters = [
    ('chapter02', 'Chapter 2', 'The Sad Guys', '第29-51页', '📖 第2章', 
     'Petey努力变好但总是失败，而"跳蚤们"开始行动了！Petey收到了爸爸的消息后前去救援。与此同时，Dog Man和他的朋友们也在打击犯罪的路上。',
     ['../chapter01/index.html', '① 第1章']),
    ('chapter03', 'Chapter 3', 'Things Get Worse!', '第52-66页', '📖 第3章',
     '三只邪恶的跳蚤用缩小枪对付Petey的巨型机器人。Dog Man被发现有一大笔钱，被误会是银行劫匪而被逮捕入狱！一场精彩的误会就此展开。',
     ['../chapter02/index.html', '② 第2章']),
    ('chapter04', 'Chapter 4', "A Buncha Stuff That Happened Next", '第67-82页', '📖 第4章',
     'Dog Man被判14狗年苦役，被关进监狱！但他的朋友们不相信他有罪，开始调查真相。服装店失窃案、监控录像——线索越来越多！',
     ['../chapter03/index.html', '③ 第3章']),
    ('chapter05', 'Chapter 5', 'Dog Jail Blues', '第83-92页', '📖 第5章',
     'Dog Man被送进狗监狱。他虽然拿着证据证明自己清白，但法官不理会。在监狱里，其他狗都不接纳他，但营救计划正在酝酿中！',
     ['../chapter04/index.html', '④ 第4章']),
    ('chapter06', 'Chapter 6', 'Even More Stuff Happens!', '第93-112页', '📖 第6章',
     '监狱里的Dog Man被安排做苦力——拉雪橇运送狗屎上山！Petey和80-HD计划营救Dog Man，但同时还要对付守监狱长。Petey的笑话时间又到了！',
     ['../chapter05/index.html', '⑤ 第5章']),
    ('chapter07', 'Chapter 7', 'Girl Power!', '第113-121页', '📖 第7章',
     'Yolay、Sarah和Zuzu组成了女生侦探组！她们用调查报道技巧和Zuzu的嗅觉追踪Dog-headed罪犯的线索。女孩们的力量不容小觑！',
     ['../chapter06/index.html', '⑥ 第6章']),
    ('chapter08', 'Chapter 8', 'Help Is on the Way', '第122-146页', '📖 第8章',
     '女生组追查到了监狱长不怀好意的证据。监狱里Dog Man被其他狗排斥，但新朋友们给了他温暖。Petey继续讲笑话——"蠕虫"笑话来了！',
     ['../chapter07/index.html', '⑦ 第7章']),
    ('chapter09', 'Chapter 9', 'Dog Man: The Major Motion Picture', '第147-170页', '📖 第9章',
     'Dog Man电影上映了！但"跳蚤帮"冒充Dog Man抢劫，还释放了活体喷雾怪物。大家齐心协力抓住强盗，而Petey也在思考：怎样才能成为一只伟大的猫？',
     ['../chapter08/index.html', '⑧ 第8章']),
    ('chapter10', 'Chapter 10', "The Great Cat's Bee", '第171-200页', '📖 第10章',
     'Petey决心努力成为一只伟大的猫！一个黏土怪物Claymation Philly活了过来，引发了火灾和灾难。Dog Man勇敢救出被困群众，他的"大量呕吐物"竟然救了所有人！',
     ['../chapter09/index.html', '⑨ 第9章']),
    ('chapter11', 'Chapter 11', 'March of the Misfits', '第201-209页', '📖 第11章',
     '大家团结在一起，庆祝又一次拯救了世界。但Dog Man因为被叫作"misfit"而难过。然而每个人都说出了心里话——其实大家都觉得自己是不合群的人！接纳自己才是最重要的。',
     ['../chapter10/index.html', '⑩ 第10章']),
    ('appendix', 'Appendix', 'Sarah Hatoff News Blog + How to Draw', '第210-225页', '📎 附录',
     'Sarah Hatoff新闻博客报道了火灾后续——"跳蚤们"失踪了，七只监狱的狗被赦免并找到了温暖的家。还有下一本Dog Man 11的预告！最后是How to Draw绘画教程。',
     ['../chapter11/index.html', '⑪ 第11章']),
]

base_dir = r'C:\Users\15787\Desktop\book1\courseware'

for folder, badge, ch_title, subtitle, badge_text, summary, nav in chapters:
    data_path = os.path.join(r'C:\Users\15787\Desktop\book1\analysis', f'{folder}_data.json')
    with open(data_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    ch_data = data[folder]
    
    vocab_html = '\n'.join(make_vocab(v) for v in ch_data['vocabulary'])
    phrases_html = '\n'.join(make_phrase(p) for p in ch_data['phrases'])
    sentences_html = '\n'.join(make_sentence(i, s) for i, s in enumerate(ch_data['sentences']))
    
    nav_links = f'\n    <a href="{nav[0]}">{nav[1]}</a>'
    
    html = HTML_TEMPLATE.format(
        title=f'{badge} - {ch_title}',
        badge=badge_text,
        ch_title=ch_title,
        subtitle=f'{badge_text.replace("📖 ","").replace("📎 ","")} · {subtitle}',
        vocab_html=vocab_html,
        phrases_html=phrases_html,
        sentences_html=sentences_html,
        vocab_count=len(ch_data['vocabulary']),
        phrase_count=len(ch_data['phrases']),
        sent_count=len(ch_data['sentences']),
        summary=summary,
        nav_links=nav_links
    )
    
    out_dir = os.path.join(base_dir, folder)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(html)
    print(f'✅ {folder} ({ch_title}) 已生成')

print('\n全部生成完成!')
