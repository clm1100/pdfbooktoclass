"""
Dog Man 4 全章对白提取
从baidu JSONL markdown提取每章文本，识别对话交换，输出对话候选
"""
import json
import os
import re

BASE = r'C:\Users\15787\Desktop\book1'

# 每章的页范围 (0-indexed)
CHAPTER_PAGES = {
    'foreword': (4, 11),
    'chapter01': (12, 27),
    'chapter02': (28, 43),
    'chapter03': (44, 53),
    'chapter04': (54, 73),
    'chapter05': (74, 87),
    'chapter06': (88, 111),
    'chapter07': (112, 145),
    'chapter08': (146, 169),
    'chapter09': (170, 181),
    'chapter10': (182, 219),
    'chapter11': (220, 224),
}

def load_baidu_pages():
    """加载baidu JSONL，返回每页的markdown文本列表"""
    path = os.path.join(BASE, 'baidu', 'Dog_Man_4_by_PaddleOCR-VL-1.5.json')
    with open(path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    pages = []
    for line in lines:
        batch = json.loads(line)
        layouts = batch['result']['layoutParsingResults']
        for layout in layouts:
            md = layout.get('markdown', {})
            text = md.get('text', '') if isinstance(md, dict) else str(md)
            pages.append(text)
    return pages


def clean_text(text):
    """清理markdown文本，移除HTML和markdown标记"""
    # 移除图片标签
    text = re.sub(r'<div[^>]*>.*?</div>', '', text)
    text = re.sub(r'!\[.*?\]\(.*?\)', '', text)
    text = re.sub(r'<img[^>]*>', '', text)
    # 移除多余空白
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    return lines


def extract_dialogues_from_lines(lines):
    """
    从文本行中提取对话交换。
    合并连续的行为对话组，识别问-答/陈述-反应模式。
    """
    # 跳过纯拟声词和单字
    noise = {'clank', 'bonk', 'pow', 'bam', 'whap', 'zoom', 'zoooo',
             'zoooooo', 'crash', 'thump', 'smash', 'wham', 'fwoosh',
             'slam', 'pew', 'krak', 'flick', 'sniff', 'click', 'ratch',
             'ring', 'ka-klik', 'munch', 'chomp', 'slurp', 'gulp',
             'woof', 'meow', 'bark', 'hiss', 'growl', 'snarl',
             'dog', 'man', 'bye', 'yeah', 'hooray', 'ok', 'hmmm',
             'interesting', 'thanks', 'see', 'look', 'hey',
             'hmm', 'uh', 'um', 'ah', 'oh', 'no', 'yes',
             'chapter', 'foreword', 'appendix', 'the end'}

    # 合并行
    sentences = []
    i = 0
    while i < len(lines):
        line = lines[i]
        low = line.strip("'\".,!?… ").lower()
        if low in noise or len(low) <= 1:
            i += 1
            continue

        # 合并被分割的短语（不以大写开头且前一行有内容）
        if sentences and not line[0].isupper() and len(line) > 2:
            sentences[-1] = sentences[-1] + ' ' + line
            i += 1
            continue

        sentences.append(line)
        i += 1

    # 提取有对话特征的句子（含问号、感叹号、引号、或为完整陈述句）
    dialogues = []
    for s in sentences:
        s = s.strip()
        if len(s) < 5:
            continue
        # 有标点特征的更可能是对话
        if any(c in s for c in '?!'):
            dialogues.append(s)
        elif len(s.split()) >= 4:
            dialogues.append(s)

    # 分组：连续的对话行组成交换
    groups = []
    current = []
    for d in dialogues:
        if current and len(d.split()) < 3 and len(current[-1].split()) < 3:
            current[-1] = current[-1] + ' ' + d
        else:
            current.append(d)

    # 合并连续短行
    merged = []
    for s in current:
        s = re.sub(r'\s+', ' ', s).strip()
        if merged and len(s.split()) <= 3:
            merged[-1] = merged[-1] + ' ' + s
        else:
            merged.append(s)

    return merged


def main():
    print('=== Dog Man 4 全章对白提取 ===\n')
    pages = load_baidu_pages()
    print(f'共加载 {len(pages)} 页')

    all_dialogues = {}

    for chapter, (start, end) in CHAPTER_PAGES.items():
        print(f'\n## {chapter} (p{start+1}-{end+1})')

        chapter_lines = []
        for p_idx in range(start, min(end + 1, len(pages))):
            chapter_lines.extend(clean_text(pages[p_idx]))

        dialogues = extract_dialogues_from_lines(chapter_lines)
        print(f'  提取 {len(dialogues)} 条对话候选')

        # 去重（移除几乎相同的行）
        unique = []
        seen = set()
        for d in dialogues:
            norm = d.lower().strip('"\'.!? ')
            if norm not in seen and len(norm) > 10:
                seen.add(norm)
                unique.append(d)

        print(f'  去重后: {len(unique)} 条')
        for i, d in enumerate(unique[:10]):
            print(f'    [{i+1}] {d[:100]}')

        all_dialogues[chapter] = unique

    # 保存为候选文件供人工审核
    out_path = os.path.join(BASE, 'dialogue_candidates_dogman4.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(all_dialogues, f, ensure_ascii=False, indent=2)
    print(f'\n✅ 已保存候选到 {out_path}')

if __name__ == '__main__':
    main()
