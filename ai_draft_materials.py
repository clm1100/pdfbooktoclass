"""
AI 辅助教学素材生成 — 调用本地 mmx CLI 自动提取

用法:
  python ai_draft_materials.py dogman2 chapter03
  python ai_draft_materials.py dogman2 --all    (批量处理全书)

依赖: mmx CLI (npm install -g mmx-cli && mmx auth login)
"""
import json
import os
import re
import subprocess
import sys
import tempfile

BASE = r'C:\Users\15787\Desktop\book1'

SYSTEM_PROMPT = """You are an English teaching material editor. You receive OCR text from a Dog Man children's comic book chapter.

The OCR text comes from PaddleOCR, extracted from speech bubbles and narration boxes. Comic fonts may cause minor OCR errors (e.g. "fLame" for "flame") — infer corrections from context.

Extract the following four categories and output ONLY valid JSON (no markdown fences, no extra text):

1. vocabulary (8-15 items): mid-level English words suitable for elementary/middle school students
   Format: {"word": "word", "meaning": "Chinese definition with part of speech", "example": "quote from the text"}
   Use single quotes in word and example if double quotes are needed.

2. phrases (4-8 items): 2-3 word collocations, slang, common expressions
   Format: {"phrase": "phrase", "meaning": "Chinese meaning", "example": "quote from text"}

3. sentences (4-8 items): complete English sentences with teaching value
   Format: {"english": "original English", "chinese": "Chinese translation"}

4. dialogues (5-15 items): character dialogue exchanges
   Format: {"english": "dialogue in English", "chinese": "Chinese translation"}
   Merge consecutive speech bubbles from the same scene. Separate different speakers with an em dash (—).

Output format:
{
  "chapter_key": {
    "title": "Chapter X: English Title",
    "pages": "page range",
    "vocabulary": [...],
    "phrases": [...],
    "sentences": [...],
    "dialogues": [...]
  }
}
"""

# Chapter title mapping for all books
TITLES = {
    'dogman4': {
        'foreword': 'Foreword: Behind the Scenes',
        'chapter01': 'Chapter 1: The Kitty Sitter',
        'chapter02': 'Chapter 2: Hollywood Hero',
        'chapter03': 'Chapter 3: The Talk',
        'chapter04': 'Chapter 4: An Aching Kind of Growing',
        'chapter05': 'Chapter 5: The Dog-Man',
        'chapter06': 'Chapter 6: The Bark Knight Rises',
        'chapter07': 'Chapter 7: A Buncha Stuff That Happened Next',
        'chapter08': 'Chapter 8: Destroy All Weenies',
        'chapter09': 'Chapter 9: Cannery Grow',
        'chapter10': 'Chapter 10: Beast of Eden',
        'chapter11': 'Chapter 11: Of Rice and Yen',
    },
    'dogman6': {
        'foreword': "Foreword: George and Harold's Recap",
        'chapter01': 'Chapter 1: Two Messages',
        'chapter02': 'Chapter 2: The Sad Guys',
        'chapter03': 'Chapter 3: Things Get Worse!',
        'chapter04': 'Chapter 4: A Buncha Stuff That Happened Next',
        'chapter05': 'Chapter 5: Dog Jail Blues',
        'chapter06': 'Chapter 6: Even More Stuff Happens!',
        'chapter07': 'Chapter 7: Girl Power!',
        'chapter08': 'Chapter 8: Help Is on the Way',
        'chapter09': 'Chapter 9: Dog Man: The Major Motion Picture',
        'chapter10': "Chapter 10: The Great Cat's Bee",
        'chapter11': 'Chapter 11: March of the Misfits',
        'appendix': 'Appendix: Sarah Hatoff News Blog + How to Draw',
    },
    'dogman1': {
        'foreword': 'Foreword: Behind the Scenes',
        'chapter01': 'Chapter 1: A Hero is Unleashed (Part 1)',
        'chapter02': 'Chapter 2: A Hero is Unleashed (Part 2)',
        'chapter03': 'Chapter 3: Robo Chief and the Mayor',
        'chapter04': 'Chapter 4: Invisible Petey',
        'chapter05': 'Chapter 5: Bonus Comic - Book Em Dog Man (Part 1)',
        'chapter06': 'Chapter 6: Bonus Comic (Part 2)',
        'chapter07': 'Chapter 7: Bonus Comic (Part 3)',
        'chapter08': 'Chapter 8: How to Draw',
        'chapter09': 'Chapter 9: End Matter',
    },
    'dogman2': {
        'foreword': 'Foreword: Dog Man: Our Story Thus Far',
        'chapter01': 'Chapter 1: The Secret Meeting',
        'chapter02': 'Chapter 2: Penelopes Pets',
        'chapter03': 'Chapter 3: Happy Birthday, Chief',
        'chapter04': 'Chapter 4: The Big Robbery',
        'chapter05': 'Chapter 5: Peteys Big Escape',
        'chapter06': 'Chapter 6: A Buncha Stuff That Happened Next',
        'chapter07': 'Chapter 7: Big Fight',
        'chapter08': 'Chapter 8: Flat Cat Fever',
        'chapter09': 'Chapter 9: The Mysterious Stranger Returns',
        'chapter10': 'Chapter 10: An Ice Ending',
        'epilogue': 'Epilogue + Epi-Epilogue',
        'bonus': 'Bonus Comic: Dog Man and the Wrath of Petey + How to Draw',
    },
}


def call_mmx(system_prompt, user_message):
    """调用 mmx text chat，返回解析后的 JSON"""
    mmx_cmd = r'C:\nvm4w\nodejs\mmx.cmd'
    # 写入临时文件，Windows 不支持 stdin pipe
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_message}
    ]
    tmp = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8')
    json.dump(messages, tmp, ensure_ascii=False)
    tmp.close()
    try:
        result = subprocess.run(
            [mmx_cmd, 'text', 'chat', '--messages-file', tmp.name],
            capture_output=True, text=True, timeout=180, encoding='utf-8'
        )
    finally:
        os.unlink(tmp.name)
    if result.returncode != 0:
        print(f'ERROR: mmx failed: {result.stderr[:200]}')
        return None

    # mmx 输出单个 JSON
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError:
        print(f'ERROR: invalid JSON from mmx: {result.stdout[:200]}')
        return None

    # 提取 text content
    text = ''
    for item in data.get('content', []):
        if item.get('type') == 'text':
            text += item['text']

    if not text:
        print('ERROR: no text in response')
        return None

    # 去掉 markdown 代码围栏
    text = re.sub(r'^```(?:json)?\s*\n?', '', text.strip())
    text = re.sub(r'\n?```\s*$', '', text)

    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        print(f'ERROR: invalid JSON in response: {e}')
        print(f'Response: {text[:500]}')
        return None


def process_chapter(book, chapter):
    """为单章生成素材"""
    ocr_path = os.path.join(BASE, f'ocr_split_baidu{book[-1]}', f'{chapter}.txt')
    if not os.path.exists(ocr_path):
        print(f'ERROR: {ocr_path} not found')
        return False

    with open(ocr_path, 'r', encoding='utf-8') as f:
        ocr_text = f.read()

    ch_title = TITLES.get(book, {}).get(chapter, chapter)

    user_msg = f"""Chapter key: {chapter}
Chapter title: {ch_title}

=== OCR Text to Process ===
{ocr_text}
"""

    print(f'  OCR: {len(ocr_text)} chars, calling mmx...')
    data = call_mmx(SYSTEM_PROMPT, user_msg)
    if not data:
        return False

    # 提取嵌套的章节数据
    if chapter in data:
        content = data[chapter]
    else:
        key = list(data.keys())[0]
        content = data[key]

    # 设置标题和页码
    content['title'] = ch_title
    if 'pages' not in content or content['pages'] in ('?', 'page range'):
        content['pages'] = '?'

    v = len(content.get('vocabulary', []))
    p = len(content.get('phrases', []))
    s = len(content.get('sentences', []))
    d = len(content.get('dialogues', []))
    print(f'  Generated: {v}词 {p}短语 {s}句 {d}对白')

    out_path = os.path.join(BASE, f'analysis_{book}', f'{chapter}_data.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump({chapter: content}, f, ensure_ascii=False, indent=2)
    print(f'  Saved: {out_path}')

    # 达标检查
    if v < 8 or p < 4 or s < 4 or d < 5:
        print(f'  WARNING: below minimum (8/4/4/5), consider re-run or manual fix')
    return True


def list_chapters(book):
    """列出某本书的所有章节"""
    ocr_dir = os.path.join(BASE, f'ocr_split_baidu{book[-1]}')
    if not os.path.exists(ocr_dir):
        return []
    return sorted(f.rstrip('.txt') for f in os.listdir(ocr_dir) if f.endswith('.txt'))


def main():
    if len(sys.argv) < 2:
        print('Usage: python ai_draft_materials.py <book> [chapter|--all]')
        print('Example: python ai_draft_materials.py dogman2 chapter03')
        print('         python ai_draft_materials.py dogman2 --all')
        return

    book = sys.argv[1]

    if len(sys.argv) > 2 and sys.argv[2] == '--all':
        chapters = list_chapters(book)
        if not chapters:
            print(f'No OCR files found for {book}')
            return
        print(f'=== Batch processing {book}: {len(chapters)} chapters ===')
        ok = 0
        for ch in chapters:
            print(f'\n--- {ch} ---')
            if process_chapter(book, ch):
                ok += 1
        print(f'\nDone: {ok}/{len(chapters)} succeeded')
    elif len(sys.argv) > 2:
        chapter = sys.argv[2]
        if chapter not in list_chapters(book):
            print(f'WARNING: {chapter} not in OCR directory, trying anyway...')
        process_chapter(book, chapter)
    else:
        print(f'Chapters available for {book}:')
        for ch in list_chapters(book):
            print(f'  {ch}')
        print(f'\nRun with --all to process all chapters')


if __name__ == '__main__':
    main()
