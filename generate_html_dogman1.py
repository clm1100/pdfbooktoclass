"""
Dog Man 1 课件生成器 — 纯配置，调用统一引擎
用法: python generate_html_dogman1.py
"""
from courseware_engine import BookConfig, render_book

BOOK = BookConfig(
    folder='dogman1',
    number=1,
    title='Dog Man 1',
    subtitle='Dog Man',
    emoji='🐶',
    logo_emoji='🐶',
    gradient='linear-gradient(135deg, #E53935 0%, #FF7043 50%, #D32F2F 100%)',
    accent_color='#E53935',
    footer_text='Dog Man',
    analysis_dir='analysis_dogman1',
    ocr_dir='ocr_split_baidu1',
)

CHAPTERS = [
    dict(folder='foreword', badge='📖 前言', title='Foreword: Behind the Scenes',
         pages='第10-21页', badge_text='📖 前言',
         summary='George和Harold讲述他们如何在幼儿园相遇，开始一起画漫画。他们的第一个Dog Man漫画诞生记！',
         prev=None, next=('chapter01', '第1章')),
    dict(folder='chapter01', badge='📖 第1章', title='Chapter 1: A Hero is Unleashed (Part 1)',
         pages='第22-71页', badge_text='📖 第1章',
         summary='Dog Man的起源故事——警犬Greg和警察Knight的意外结合。新英雄诞生！Petey首次登场，用鞭炮和吸尘器搞破坏。',
         prev=('foreword', '前言'), next=('chapter02', '第2章')),
    dict(folder='chapter02', badge='📖 第2章', title='A Hero is Unleashed (Part 2)',
         pages='第72-97页', badge_text='📖 第2章',
         summary='Dog Man与Petey的最终对决！吸尘器吸入大海，海啸将Petey冲走。Dog Man成为城市英雄！',
         prev=('chapter01', '第1章'), next=('chapter03', '第3章')),
    dict(folder='chapter03', badge='📖 第3章', title='Robo Chief and the Mayor',
         pages='第98-157页', badge_text='📖 第3章',
         summary='市长登场！她用机器局长取代了Chief。Dog Man因为坏习惯惹恼了所有人。邪恶市长和她的机器人统治城市！',
         prev=('chapter02', '第2章'), next=('chapter04', '第4章')),
    dict(folder='chapter04', badge='📖 第4章', title='Invisible Petey',
         pages='第158-225页', badge_text='📖 第4章',
         summary='隐形Petey大闹城市！他用隐身喷雾戏弄黑心商店的顾客。Dog Man用水和鼻子追踪他，最终颁奖典礼上揭露市长阴谋！',
         prev=('chapter03', '第3章'), next=('chapter05', '第5章')),
    dict(folder='chapter05', badge='📖 第5章', title='Bonus Comic: Book Em Dog Man (Part 1)',
         pages='第226-291页', badge_text='📖 第5章',
         summary='一年级附赠漫画！Petey发明了Word-B-Gone 2009让所有书变成空白。全世界变傻了——没人能阅读！',
         prev=('chapter04', '第4章'), next=('chapter06', '第6章')),
    dict(folder='chapter06', badge='📖 第6章', title='Bonus Comic (Part 2)',
         pages='第292-357页', badge_text='📖 第6章',
         summary='Dog Man在没书的世界里变傻了。Petey成了世界上最聪明的人——但聪明也带来了孤独。',
         prev=('chapter05', '第5章'), next=('chapter07', '第7章')),
    dict(folder='chapter07', badge='📖 第7章', title='Bonus Comic (Part 3)',
         pages='第358-425页', badge_text='📖 第7章',
         summary='Dog Man努力破解"谁在局长办公室拉屎"的谜案。Petey意识到读书的重要性，故事迎来了温暖的结局。',
         prev=('chapter06', '第6章'), next=('chapter08', '第8章')),
    dict(folder='chapter08', badge='📖 第8章', title='How to Draw',
         pages='第426-459页', badge_text='📖 第8章',
         summary='Dav Pilkey教你怎么画Dog Man、Petey和其他角色！一步一步的绘画教程。',
         prev=('chapter07', '第7章'), next=('chapter09', '第9章')),
    dict(folder='chapter09', badge='📖 第9章', title='End Matter',
         pages='第460-491页', badge_text='📖 第9章',
         summary='书的结尾部分——预告、作者简介、以及更多关于Dog Man系列的信息。',
         prev=('chapter08', '第8章'), next=None),
]

if __name__ == '__main__':
    render_book(BOOK, CHAPTERS)
