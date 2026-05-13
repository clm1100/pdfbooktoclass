"""
AI 辅助教学素材生成

用法:
  python ai_draft_materials.py dogman4 chapter01

输出 analysis_dogman4/chapter01_data_ai_draft.json
人工审核后 rename 为 chapter01_data.json，再运行 generate_html 生成课件。
"""
import json
import os
import sys

BASE = r'C:\Users\15787\Desktop\book1'

SYSTEM_PROMPT = """你是一个英文教学素材编辑。你会收到 Dog Man 儿童漫画书某一章的 OCR 文本。

OCR 文本来自百度 PaddleOCR，是从漫画页面的对话气泡和旁白框中提取的纯文本。因为 OCR 处理漫画字体可能有少量识别错误（比如把 "flame" 识别成 "fLame"），请根据上下文合理推测修正。

请从文本中提取以下四类素材，输出严格 JSON 格式：

1. vocabulary (10-15个): 适合小学生/初中生的中级英文词汇
   格式: {"word": "单词", "meaning": "中文释义(含词性)", "example": "书中原句"}
   注意: word 和 example 中如含双引号，用单引号替代

2. phrases (5-8个): 2-3词的固定搭配、俚语、常用短语
   格式: {"phrase": "短语", "meaning": "中文释义", "example": "书中原句"}

3. sentences (5-8个): 有教学价值的完整英文句子
   格式: {"english": "英文原句", "chinese": "中文翻译"}

4. dialogues (8-15段): 角色之间的对话交换
   格式: {"english": "英文对话", "chinese": "中文翻译"}
   合并同一场景的连续对话气泡，用 em dash (—) 分隔不同说话者

输出格式:
{
  "chapterXX": {
    "title": "Chapter X: 英文标题",
    "pages": "起始页-结束页",
    "vocabulary": [...],
    "phrases": [...],
    "sentences": [...],
    "dialogues": [...]
  }
}

只输出 JSON，不要有其他文字。"""


def build_prompt(ocr_text, chapter_key, chapter_title, pages):
    """构建完整的 prompt"""
    return f"""{SYSTEM_PROMPT}

=== 章节信息 ===
key: {chapter_key}
title: {chapter_title}
pages: {pages}

=== OCR 文本 ===
{ocr_text}
"""


def main():
    if len(sys.argv) < 3:
        print('Usage: python ai_draft_materials.py <book> <chapter>')
        print('Example: python ai_draft_materials.py dogman4 chapter01')
        return

    book = sys.argv[1]
    chapter = sys.argv[2]

    ocr_path = os.path.join(BASE, f'ocr_split_baidu{book[-1]}', f'{chapter}.txt')
    if not os.path.exists(ocr_path):
        print(f'ERROR: {ocr_path} not found')
        return

    with open(ocr_path, 'r', encoding='utf-8') as f:
        ocr_text = f.read()

    # 章节标题映射 (从 BOOKS 配置推断)
    title_hints = {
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
        }
    }
    # Fallback
    ch_title = title_hints.get(book, {}).get(chapter, f'{chapter}')

    prompt = build_prompt(ocr_text, chapter, ch_title, '?')
    out_path = os.path.join(BASE, f'temp_prompt_{book}_{chapter}.txt')
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(prompt)
    print(f'Prompt saved to {out_path}')
    print(f'OCR text: {len(ocr_text)} chars')
    print(f'Prompt total: {len(prompt)} chars')
    print()
    print('Now feed this prompt to an LLM (Claude/GPT), then save the JSON response as:')
    print(f'  {os.path.join(BASE, f"analysis_{book}", f"{chapter}_data_ai_draft.json")}')


if __name__ == '__main__':
    main()
