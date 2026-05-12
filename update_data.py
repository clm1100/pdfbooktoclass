import json, os

# 百度OCR优化后的数据 - 更新示例文本
improvements = {
    "chapter02": {
        "vocab_fixes": {
            "difference": "There's a difference!!!",
            "neighborhood": "We're bustin' up crime in your neighborhood!!!",
            "freedom": "We fight for freedom — that's our duty.",
            "duty": "We fight for freedom — that's our duty.",
            "adjustment": "I made some adjustments to my kitty scooter.",
            "relief": "Oh good! That's a relief!!!",
            "visit": "Well, come with me. You've got visitors.",
            "pointless": "It's pointless to try to change.",
            "understand": "Look, you're just a kid. You don't understand.",
            "bad": "But I'm bad. I'm a bad cat.",
            "try": "I tried. I really tried."
        },
        "phrase_fixes": {
            "shake your booty": "So everybody shake your booty!",
            "come up with": "What have you been working on?",
            "give up": "Papa, you can't give up so easy!",
            "try to change": "It's pointless to try to change.",
            "new message": "YOU HAVE ONE NEW MESSAGE."
        },
        "sentence_fixes": {
            0: ("I said I was trying to be good, not nice! There's a difference!!!", "我说了我在努力变好，不是变友善！这是有区别的！！！"),
            1: ("We fight for freedom — that's our duty.", "我们为自由而战——这是我们的责任。"),
            2: ("I made some adjustments to my kitty scooter. Now it's a Cat Hog!!!", "我对我的猫咪踏板车做了一些调整。现在它是Cat Hog了！"),
            3: ("Oh good! That's a relief!!!", "哦太好了！那我就放心了！！！"),
            4: ("Papa, you can't give up so easy!", "爸爸，你不能这么轻易就放弃！"),
            5: ("But I'm bad. I'm a bad cat.", "但我很坏。我是一只坏猫。"),
            6: ("It's pointless to try to change.", "努力改变是毫无意义的。"),
            7: ("Look, kid, I just can't do it.", "听着，孩子，我做不到。")
        }
    },
    "chapter06": {
        "sentence_fixes": {
            3: ("Once a week, I collect all the dog poop from the jail... and then you guys pull it up the mountain.", "每周一次，我收集监狱里所有的狗屎……然后你们把它拉上山。"),
            5: ("That goes against every law I've sworn to uphold!!!", "这违背了我宣誓维护的每一条法律！！！")
        }
    },
    "chapter08": {
        "sentence_fixes": {
            0: ("Pretty please with sugar on top and whipped cream and those little chocolate sprinkles!!!", "求求你嘛，加上糖和奶油还有那些小巧克力屑！！！"),
            3: ("Making up jokes is not helpful!!!", "编笑话一点帮助都没有！！！"),
            5: ("They turned their backs on you when you needed them most!!!", "当你最需要他们的时候，他们背弃了你！！！")
        }
    },
    "chapter10": {
        "sentence_fixes": {
            1: ("Because you should always strive to be a great cat!!!", "因为你应该始终努力成为一只伟大的猫！！！"),
            4: ("This fire is out of control!!!", "火势失控了！！！"),
            5: ("Wow! Dog Man's voluminous vomit saved us all!!!", "哇！Dog Man的大量呕吐物救了大家！！！")
        }
    },
    "chapter11": {
        "sentence_fixes": {
            2: ("Don't feel bad, Dog Man. I've never told anybody this... but I feel like a misfit, too.", "别难过，Dog Man。我从未告诉过任何人……但我也觉得自己不合群。"),
            4: ("But deep down inside, I'm a total weirdo!", "但在内心深处，我是个彻头彻尾的怪人！"),
            5: ("I only pretend to be perfect.", "我只是假装完美而已。"),
            6: ("Don't worry, Dog Man. Everybody feels like a misfit!!!", "别担心，Dog Man。每个人都觉得自己不合群！！！")
        }
    },
    "appendix": {
        "sentence_fixes": {
            0: ("The Supa Buddies kept everybody safe during last night's tragic fire.", "超级伙伴们在昨晚的悲惨火灾中保护了所有人的安全。"),
            3: ("The new book will be called DOG MAN 11!!! You heard it here first, folks!", "新书将叫做《Dog Man 11》！！！各位，你们是最先听到这个消息的！")
        }
    }
}

data_dir = r'C:\Users\15787\Desktop\book1\analysis'
chapters = ['chapter02', 'chapter03', 'chapter04', 'chapter05', 'chapter06', 
            'chapter07', 'chapter08', 'chapter09', 'chapter10', 'chapter11', 'appendix']

for ch in chapters:
    path = os.path.join(data_dir, f'{ch}_data.json')
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    key = list(data.keys())[0]
    ch_data = data[key]
    
    fixes = improvements.get(ch, {})
    
    # 更新句子
    sf = fixes.get('sentence_fixes', {})
    for idx, (eng, cn) in sf.items():
        if idx < len(ch_data['sentences']):
            ch_data['sentences'][idx]['english'] = eng
            ch_data['sentences'][idx]['chinese'] = cn
    
    # 更新词汇示例
    vf = fixes.get('vocab_fixes', {})
    for v in ch_data['vocabulary']:
        word = v['word'].lower()
        if word in vf:
            v['example'] = f'"{vf[word]}"'
        # 添加词性标注
        if not v['meaning'].startswith(('n.', 'v.', 'adj.', 'adv.', 'prep.', 'conj.', 'pron.', 'interj.')):
            # 简单加个空格保持格式
            pass
    
    # 更新短语示例
    pf = fixes.get('phrase_fixes', {})
    for p in ch_data['phrases']:
        if p['phrase'] in pf:
            p['example'] = f'"{pf[p["phrase"]]}"'
    
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f'✅ {ch} 已更新')

print('全部更新完成!')
