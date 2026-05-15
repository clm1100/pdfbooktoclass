"""
Book-to-Courseware HTML Renderer
================================
Generates interactive HTML courseware from structured chapter materials JSON.

Usage (within run_python):
    exec(open("render_html.py").read())
    render_courseware(book_config, chapters_data, output_dir)
"""
import json
import os

# ═══════════════════════════════════════════════════════
# CSS Template — Comic-style responsive theme
# ═══════════════════════════════════════════════════════

STYLE_CSS = """
:root {
  --primary: #1565C0;
  --secondary: #FF6F00;
  --accent: #E91E63;
  --red: #E53935;
  --orange: #FF6F00;
  --purple: #7B1FA2;
  --green: #43A047;
  --bg: #FAFAFA;
  --card-bg: #FFFFFF;
  --text: #212121;
  --text-light: #757575;
  --shadow: 0 2px 8px rgba(0,0,0,0.1);
  --radius: 12px;
}

* { box-sizing: border-box; margin: 0; padding: 0; }

body {
  font-family: 'Nunito', 'PingFang SC', 'Microsoft YaHei', sans-serif;
  background: var(--bg);
  color: var(--text);
  line-height: 1.6;
  padding: 0;
}

/* Top Bar */
.top-bar {
  background: white;
  padding: 12px 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  box-shadow: var(--shadow);
  position: sticky;
  top: 0;
  z-index: 100;
}
.top-bar .logo {
  font-size: 1.2rem;
  font-weight: 700;
  color: var(--primary);
}
.top-bar nav a {
  margin-left: 16px;
  text-decoration: none;
  color: var(--primary);
  font-weight: 600;
  font-size: 0.9rem;
}
.top-bar nav a:hover { text-decoration: underline; }

/* Container */
.container {
  max-width: 900px;
  margin: 0 auto;
  padding: 24px 16px;
}

/* Hero Section */
.hero {
  text-align: center;
  padding: 48px 24px;
  background: linear-gradient(135deg, var(--primary) 0%, var(--purple) 100%);
  border-radius: var(--radius);
  color: white;
  margin-bottom: 32px;
}
.hero h1 {
  font-size: clamp(1.8rem, 4vw, 2.8rem);
  margin-bottom: 8px;
}
.hero .subtitle {
  font-size: 1.1rem;
  opacity: 0.9;
}
.hero .chapter-badge {
  display: inline-block;
  background: rgba(255,255,255,0.2);
  padding: 6px 16px;
  border-radius: 20px;
  margin-bottom: 12px;
  font-size: 0.9rem;
}

/* Section Titles */
.section-title {
  display: flex;
  align-items: center;
  gap: 12px;
  margin: 32px 0 16px;
  padding-bottom: 8px;
  border-bottom: 3px solid var(--primary);
}
.section-title .icon { font-size: 1.5rem; }
.section-title h2 {
  font-size: 1.3rem;
  color: var(--primary);
}

/* Vocabulary Cards */
.vocab-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
  margin-bottom: 24px;
}
.vocab-card {
  background: var(--card-bg);
  border-radius: var(--radius);
  padding: 16px;
  box-shadow: var(--shadow);
  border-left: 4px solid var(--primary);
  transition: transform 0.2s;
}
.vocab-card:hover { transform: translateY(-2px); }
.vocab-card .word {
  font-size: 1.2rem;
  font-weight: 700;
  color: var(--primary);
  margin-bottom: 4px;
}
.vocab-card .meaning {
  color: var(--text);
  font-size: 0.95rem;
  margin-bottom: 8px;
}
.vocab-card .example {
  color: var(--text-light);
  font-size: 0.85rem;
  font-style: italic;
  border-top: 1px solid #eee;
  padding-top: 8px;
}

/* Phrase Items */
.phrase-list { margin-bottom: 24px; }
.phrase-item {
  background: var(--card-bg);
  border-radius: var(--radius);
  padding: 14px 16px;
  margin-bottom: 10px;
  box-shadow: var(--shadow);
  border-left: 4px solid var(--orange);
}
.phrase-item .phrase {
  font-weight: 700;
  color: var(--orange);
  font-size: 1.05rem;
}
.phrase-item .meaning {
  font-size: 0.9rem;
  margin: 4px 0;
}
.phrase-item .example {
  color: var(--text-light);
  font-size: 0.85rem;
  font-style: italic;
}

/* Sentences Table */
.sentences-table {
  width: 100%;
  border-collapse: separate;
  border-spacing: 0 8px;
  margin-bottom: 24px;
}
.sentences-table tr {
  background: var(--card-bg);
  box-shadow: var(--shadow);
  border-radius: var(--radius);
}
.sentences-table td {
  padding: 12px 16px;
  vertical-align: top;
}
.sentences-table td:first-child {
  width: 40px;
  text-align: center;
  border-radius: var(--radius) 0 0 var(--radius);
}
.sentences-table td:last-child {
  border-radius: 0 var(--radius) var(--radius) 0;
}
.sentences-table .num {
  background: var(--green);
  color: white;
  width: 28px;
  height: 28px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.8rem;
  font-weight: 700;
}
.sentences-table .eng {
  font-size: 1rem;
  margin-bottom: 4px;
}
.sentences-table .cn {
  color: var(--text-light);
  font-size: 0.85rem;
}

/* Audio Button */
.audio-btn {
  cursor: pointer;
  display: inline-block;
  font-size: 1.1rem;
  margin-right: 4px;
  transition: transform 0.2s;
  user-select: none;
  vertical-align: middle;
}
.audio-btn:hover { transform: scale(1.3); }
.audio-btn-sm { font-size: 0.85rem; }

/* Chapter Navigation */
.chapter-nav {
  display: flex;
  justify-content: space-between;
  margin-top: 40px;
  padding-top: 20px;
  border-top: 2px solid #eee;
}
.chapter-nav a {
  text-decoration: none;
  color: var(--primary);
  font-weight: 600;
  padding: 8px 16px;
  border-radius: 8px;
  background: white;
  box-shadow: var(--shadow);
  transition: background 0.2s;
}
.chapter-nav a:hover { background: #E3F2FD; }

/* Index Page Cards */
.chapter-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 16px;
}
.chapter-card {
  background: var(--card-bg);
  border-radius: var(--radius);
  padding: 20px;
  box-shadow: var(--shadow);
  text-decoration: none;
  color: var(--text);
  transition: transform 0.2s, box-shadow 0.2s;
  display: block;
}
.chapter-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 6px 20px rgba(0,0,0,0.15);
}
.chapter-card .card-badge {
  font-size: 0.8rem;
  color: var(--primary);
  font-weight: 600;
  margin-bottom: 4px;
}
.chapter-card .card-title {
  font-size: 1.1rem;
  font-weight: 700;
  margin-bottom: 8px;
}
.chapter-card .card-summary {
  font-size: 0.85rem;
  color: var(--text-light);
}
.chapter-card .card-meta {
  font-size: 0.75rem;
  color: var(--text-light);
  margin-top: 8px;
  border-top: 1px solid #eee;
  padding-top: 8px;
}

/* Footer */
.footer {
  text-align: center;
  padding: 24px;
  color: var(--text-light);
  font-size: 0.8rem;
  margin-top: 40px;
}

/* Responsive */
@media (max-width: 600px) {
  .container { padding: 12px 8px; }
  .vocab-grid { grid-template-columns: 1fr; }
  .chapter-grid { grid-template-columns: 1fr; }
  .top-bar { padding: 8px 12px; }
  .top-bar nav a { margin-left: 8px; font-size: 0.8rem; }
}
"""

# ═══════════════════════════════════════════════════════
# TTS Script (Web Speech API)
# ═══════════════════════════════════════════════════════

TTS_SCRIPT = """
<script>
function speak(el) {
  if (window._utterance) { window.speechSynthesis.cancel(); }
  let text = el.getAttribute('data-text') || el.textContent;
  text = text.replace(/^["'"]|["'"]$/g, '');
  window._utterance = new SpeechSynthesisUtterance(text);
  window._utterance.lang = 'en-US';
  window._utterance.rate = 0.85;
  window.speechSynthesis.speak(window._utterance);
}
</script>
"""

# ═══════════════════════════════════════════════════════
# Helper functions
# ═══════════════════════════════════════════════════════

def _esc(text):
    """Escape text for HTML attributes"""
    return text.replace('"', '&quot;').replace('<', '&lt;').replace('>', '&gt;')


def _make_vocab_html(vocab_list):
    """Render vocabulary cards"""
    cards = []
    for v in vocab_list:
        word_text = _esc(v['word'])
        ex_text = _esc(v.get('example', ''))
        cards.append(f'''<div class="vocab-card">
      <div class="word">
        <span class="audio-btn" data-text="{word_text}" onclick="speak(this)">🔊</span>
        {v['word'].lower()}
      </div>
      <div class="meaning">{v['meaning']}</div>
      <div class="example">
        <span class="audio-btn audio-btn-sm" data-text="{ex_text}" onclick="speak(this)">🔊</span>
        {v.get('example', '')}
      </div>
    </div>''')
    return '\n'.join(cards)


def _make_phrase_html(phrase_list):
    """Render phrase items"""
    items = []
    for p in phrase_list:
        phrase_text = _esc(p['phrase'])
        ex_text = _esc(p.get('example', ''))
        items.append(f'''<div class="phrase-item">
      <div class="phrase">
        <span class="audio-btn" data-text="{phrase_text}" onclick="speak(this)">🔊</span>
        {p['phrase'].lower()}
      </div>
      <div class="meaning">{p['meaning']}</div>
      <div class="example">
        <span class="audio-btn audio-btn-sm" data-text="{ex_text}" onclick="speak(this)">🔊</span>
        {p.get('example', '')}
      </div>
    </div>''')
    return '\n'.join(items)


def _make_sentence_html(sentence_list):
    """Render sentence table"""
    rows = []
    for i, s in enumerate(sentence_list):
        eng_text = _esc(s['english'])
        rows.append(f'''<tr><td><div class="num">{i+1}</div></td><td>
      <div class="eng"><span class="audio-btn" data-text="{eng_text}" onclick="speak(this)">🔊</span> {s['english']}</div>
      <div class="cn">{s['chinese']}</div>
    </td></tr>''')
    return '\n'.join(rows)


# ═══════════════════════════════════════════════════════
# Main rendering functions
# ═══════════════════════════════════════════════════════

def render_index(book_config, chapters, output_dir):
    """Generate the book landing page (index.html)"""
    chapter_cards = []
    for ch in chapters:
        folder = ch['folder']
        vocab_count = len(ch.get('data', {}).get('vocabulary', []))
        phrase_count = len(ch.get('data', {}).get('phrases', []))
        sentence_count = len(ch.get('data', {}).get('sentences', []))
        dialogue_count = len(ch.get('data', {}).get('dialogues', []))
        total = vocab_count + phrase_count + sentence_count + dialogue_count

        chapter_cards.append(f'''<a href="{folder}/index.html" class="chapter-card">
      <div class="card-badge">{ch.get('badge', f'📖 {folder}')}</div>
      <div class="card-title">{ch['title']}</div>
      <div class="card-summary">{ch.get('summary', '')}</div>
      <div class="card-meta">📝 {vocab_count} 词汇 · 💬 {phrase_count} 短语 · 📖 {sentence_count} 句子 · 🎭 {dialogue_count} 对白</div>
    </a>''')

    cards_html = '\n'.join(chapter_cards)

    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{book_config['title']} — 英文教学课件</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
<div class="top-bar">
  <div class="logo">{book_config.get('emoji', '📚')} {book_config['title']} 英文课件</div>
</div>

<div class="container">
  <div class="hero">
    <h1>{book_config.get('emoji', '📚')} {book_config['title']}</h1>
    <p class="subtitle">{book_config.get('subtitle', 'English Teaching Courseware')}</p>
    <p class="subtitle" style="margin-top:8px;font-size:0.9rem;opacity:0.8;">共 {len(chapters)} 章 · 适合{book_config.get('level_label', '小学生')}</p>
  </div>

  <div class="section-title">
    <span class="icon">📑</span>
    <h2>章节目录</h2>
  </div>

  <div class="chapter-grid">
    {cards_html}
  </div>
</div>

<div class="footer">
  Generated by Book-to-Courseware Skill · Amazon Quick
</div>
</body>
</html>'''

    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(html)


def render_chapter(book_config, chapter, chapters, output_dir):
    """Generate a single chapter page"""
    folder = chapter['folder']
    data = chapter.get('data', {})

    vocab_html = _make_vocab_html(data.get('vocabulary', []))
    phrases_html = _make_phrase_html(data.get('phrases', []))
    sentences_html = _make_sentence_html(data.get('sentences', []))
    dialogues_html = _make_sentence_html(data.get('dialogues', []))

    # Navigation
    ch_idx = next((i for i, c in enumerate(chapters) if c['folder'] == folder), 0)
    prev_link = ''
    next_link = ''
    if ch_idx > 0:
        prev = chapters[ch_idx - 1]
        prev_link = f'<a href="../{prev["folder"]}/index.html">← {prev["title"]}</a>'
    if ch_idx < len(chapters) - 1:
        nxt = chapters[ch_idx + 1]
        next_link = f'<a href="../{nxt["folder"]}/index.html">{nxt["title"]} →</a>'

    dialogues_section = ''
    if data.get('dialogues'):
        dialogues_section = f'''
  <div class="section-title">
    <span class="icon">🎭</span>
    <h2>Dialogues · 经典对白</h2>
  </div>
  <table class="sentences-table">
    {dialogues_html}
  </table>'''

    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{chapter['title']} — {book_config['title']} 英文教学课件</title>
  <link rel="stylesheet" href="../style.css">
  {TTS_SCRIPT}
</head>
<body>
<div class="top-bar">
  <div class="logo">{book_config.get('emoji', '📚')} {book_config['title']} 英文课件</div>
  <nav>
    <a href="../index.html">🏠 返回目录</a>
  </nav>
</div>

<div class="container">
  <div class="hero">
    <div class="chapter-badge">{chapter.get('badge', folder)}</div>
    <h1>{chapter['title']}</h1>
    <p class="subtitle">{chapter.get('summary', '')}</p>
  </div>

  <div class="section-title">
    <span class="icon">📝</span>
    <h2>Vocabulary · 核心词汇</h2>
  </div>
  <div class="vocab-grid">
    {vocab_html}
  </div>

  <div class="section-title">
    <span class="icon">💬</span>
    <h2>Phrases · 常用短语</h2>
  </div>
  <div class="phrase-list">
    {phrases_html}
  </div>

  <div class="section-title">
    <span class="icon">📖</span>
    <h2>Sentences · 经典例句</h2>
  </div>
  <table class="sentences-table">
    {sentences_html}
  </table>

  {dialogues_section}

  <div class="chapter-nav">
    {prev_link}
    {next_link}
  </div>
</div>

<div class="footer">
  Generated by Book-to-Courseware Skill · Amazon Quick
</div>
</body>
</html>'''

    ch_dir = os.path.join(output_dir, folder)
    os.makedirs(ch_dir, exist_ok=True)
    with open(os.path.join(ch_dir, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(html)


def render_courseware(book_config, chapters, output_dir):
    """
    Main entry point — generate complete courseware.

    Args:
        book_config: dict with keys: title, subtitle, emoji, level_label
        chapters: list of dicts, each with: folder, title, badge, summary, data
                  where data = {vocabulary: [...], phrases: [...], sentences: [...], dialogues: [...]}
        output_dir: path to write output files
    """
    os.makedirs(output_dir, exist_ok=True)

    # Write CSS
    with open(os.path.join(output_dir, 'style.css'), 'w', encoding='utf-8') as f:
        f.write(STYLE_CSS)

    # Render index
    render_index(book_config, chapters, output_dir)

    # Render each chapter
    for ch in chapters:
        render_chapter(book_config, ch, chapters, output_dir)

    print(f"✅ Courseware generated: {output_dir}")
    print(f"   - index.html + {len(chapters)} chapter pages")
    print(f"   - style.css")

    return output_dir
