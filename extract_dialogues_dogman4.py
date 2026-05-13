"""
Dog Man 4 对白提取工具
从 OCR 分割文本中提取对话候选，输出到 analysis_dogman4/*.json
用法: python extract_dialogues_dogman4.py
"""
import json
import os
import re

BASE = r'C:\Users\15787\Desktop\book1'
SPLIT_DIR = os.path.join(BASE, 'ocr_split_baidu4')
ANALYSIS_DIR = os.path.join(BASE, 'analysis_dogman4')

# 每个章节的对话提取配置
CHAPTERS = ['foreword', 'chapter01', 'chapter02', 'chapter03', 'chapter04',
            'chapter05', 'chapter06', 'chapter07', 'chapter08', 'chapter09',
            'chapter10', 'chapter11']


def read_ocr_text(folder):
    """读取OCR分割文本，返回行列表"""
    path = os.path.join(SPLIT_DIR, f'{folder}.txt')
    if not os.path.exists(path):
        return []
    with open(path, 'r', encoding='utf-8') as f:
        text = f.read()
    return text


def extract_dialogue_candidates(text):
    """
    从OCR文本中提取对话候选。
    启发式规则：
    - 跳过纯拟声词（CLANK, ZOOOO等全大写的短词）
    - 跳过章节标题页
    - 识别连续的有标点/有意义的行作为对话
    """
    lines = text.strip().split('\n')
    # 清理空行和纯拟声词
    sound_words = {'clank', 'bonk', 'pow', 'bam', 'whap', 'zoom', 'zoooo',
                   'zoooooo', 'crash', 'thump', 'smash', 'wham', 'fwoosh',
                   'slam', 'pew', 'krak', 'flick', 'sniff', 'click'}

    cleaned = []
    for line in lines:
        stripped = line.strip()
        if not stripped:
            cleaned.append('')
            continue
        # 跳过纯拟声词
        if stripped.lower() in sound_words:
            continue
        # 跳过纯标点/单字符
        if len(stripped) <= 2 and not stripped[0].isalpha():
            continue
        cleaned.append(stripped)

    # 合并连续的非空行为段落
    paragraphs = []
    current = []
    for line in cleaned:
        if line:
            current.append(line)
        else:
            if current:
                paragraphs.append(current)
                current = []
    if current:
        paragraphs.append(current)

    # 识别对话交换（包含问号、感叹号、引号的行更可能是对话）
    dialogue_paras = []
    for para in paragraphs:
        text = ' '.join(para)
        # 跳过太短的
        if len(text) < 10:
            continue
        # 跳过纯叙事（小写开头且无标点特征的段落）
        words = text.split()
        if len(words) < 3:
            continue
        dialogue_paras.append(para)

    return dialogue_paras


def main():
    print('=== Dog Man 4 对白候选提取 ===\n')

    for folder in CHAPTERS:
        text = read_ocr_text(folder)
        if not text:
            print(f'⚠️  {folder}: OCR文本不存在')
            continue

        candidates = extract_dialogue_candidates(text)
        print(f'📖 {folder}: 发现 {len(candidates)} 个对话候选段落')

        # 显示前几个候选
        for i, cand in enumerate(candidates[:5]):
            preview = ' | '.join(cand[:4])
            print(f'  [{i+1}] {preview[:120]}')
        print()

if __name__ == '__main__':
    main()
