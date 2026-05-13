"""
Dog Man 4 课件生成器 — 纯配置，调用统一引擎
用法: python generate_html_dogman4.py
"""
from courseware_engine import BookConfig, render_book

BOOK = BookConfig(
    folder='dogman4',
    number=4,
    title='Dog Man 4',
    subtitle='Dog Man and Cat Kid',
    emoji='🐱',
    logo_emoji='🐱',
    gradient='linear-gradient(135deg, #1565C0 0%, #42A5F5 50%, #7C4DFF 100%)',
    accent_color='#1565C0',
    footer_text='Dog Man: Dog Man and Cat Kid',
    analysis_dir='analysis_dogman4',
    ocr_dir='ocr_split_baidu4',
)

CHAPTERS = [
    dict(folder='foreword', badge='📖 前言', title='Foreword: Behind the Scenes',
         pages='第5-12页', badge_text='📖 前言',
         summary='George和Harold回顾了Dog Man的起源。老师让他们读经典文学《伊甸之东》，他们受到启发要写新的Dog Man故事！',
         prev=None, next=('chapter01', '① 第1章')),
    dict(folder='chapter01', badge='📖 第1章', title='The Kitty Sitter',
         pages='第13-28页', badge_text='📖 第1章',
         summary='局长收到神秘婴儿看护！"SuspicionfLame"女士自称顶级猫咪保姆。Petey努力修理80-HD机器人。Li\'l Petey有了新家！',
         prev=('foreword', '📖 前言'), next=('chapter02', '② 第2章')),
    dict(folder='chapter02', badge='📖 第2章', title='Hollywood Hero',
         pages='第29-44页', badge_text='📖 第2章',
         summary='好莱坞导演Sam Hamilton来拍Dog Man电影！Yolay Caprese作为世界顶级特技演员加入。Dog Man成了Yolay的保镖，但总是搞砸事情。',
         prev=('chapter01', '① 第1章'), next=('chapter03', '③ 第3章')),
    dict(folder='chapter03', badge='📖 第3章', title='The Talk',
         pages='第45-54页', badge_text='📖 第3章',
         summary='Petey跟Li\'l Petey谈心。Petey想教儿子走邪恶之路，但Li\'l Petey拒绝做坏事。父子之间的善恶价值观冲突！',
         prev=('chapter02', '② 第2章'), next=('chapter04', '④ 第4章')),
    dict(folder='chapter04', badge='📖 第4章', title='An Aching Kind of Growing',
         pages='第55-74页', badge_text='📖 第4章',
         summary='Dog Man电影开拍！明星阵容登场。坏蛋们伪装成老奶奶混入片场，准备搞破坏。豪华的机器人场景暗藏危机！',
         prev=('chapter03', '③ 第3章'), next=('chapter05', '⑤ 第5章')),
    dict(folder='chapter05', badge='📖 第5章', title='The Dog-Man',
         pages='第75-88页', badge_text='📖 第5章',
         summary='Dog Man在片场不断搞砸——把大明星绊倒、放屁毁了重要场景。Yolay被炒鱿鱼。如果再发生一件坏事，Dog Man也要被开除！',
         prev=('chapter04', '④ 第4章'), next=('chapter06', '⑥ 第6章')),
    dict(folder='chapter06', badge='📖 第6章', title='The Bark Knight Rises',
         pages='第89-112页', badge_text='📖 第6章',
         summary='Dog Man被赶出片场！Li\'l Petey失踪，Cat Kid求助。Dog Man挖隧道潜入Gassy Behemoth片场，被保安追得到处跑！',
         prev=('chapter05', '⑤ 第5章'), next=('chapter07', '⑦ 第7章')),
    dict(folder='chapter07', badge='📖 第7章', title='A Buncha Stuff That Happened Next',
         pages='第113-146页', badge_text='📖 第7章',
         summary='Cat Kid自称"Cat Kid"！他设下圈套绑架了Yolay。机器人热狗控制器丢失，片场一片混乱。Cat Kid内心的善恶斗争开始了！',
         prev=('chapter06', '⑥ 第6章'), next=('chapter08', '⑧ 第8章')),
    dict(folder='chapter08', badge='📖 第8章', title='Destroy All Weenies',
         pages='第147-170页', badge_text='📖 第8章',
         summary='机器人热狗暴动！英雄小队集结——Supa-Fang、Chief Man和"钱包女士"一起对抗热狗大军。但大家嘲笑他们是史上最蠢超级英雄！',
         prev=('chapter07', '⑦ 第7章'), next=('chapter09', '⑨ 第9章')),
    dict(folder='chapter09', badge='📖 第9章', title='Cannery Grow',
         pages='第171-182页', badge_text='📖 第9章',
         summary='Petey想要超级生长喷雾让怪物变大。他去Cannery Grow商店购买，却被店员的各种会员卡问题折磨得抓狂！',
         prev=('chapter08', '⑧ 第8章'), next=('chapter10', '⑩ 第10章')),
    dict(folder='chapter10', badge='📖 第10章', title='Beast of Eden',
         pages='第183-220页', badge_text='📖 第10章',
         summary='Cat Kid教会80-HD什么是真正的自由——"Thou mayest"（你可以选择）。Solar Panels替换原子电池！80-HD选择做好朋友，一起拯救世界！',
         prev=('chapter09', '⑨ 第9章'), next=('chapter11', '⑪ 第11章')),
    dict(folder='chapter11', badge='📖 第11章', title='Of Rice and Yen',
         pages='第221-225页', badge_text='📖 第11章',
         summary='Petey被抓进猫监狱。他说自己永远不会完美，但Cat Kid告诉他：不必完美，才能变好。三个好朋友在一起快乐地生活！',
         prev=('chapter10', '⑩ 第10章'), next=None),
]

if __name__ == '__main__':
    render_book(BOOK, CHAPTERS)
