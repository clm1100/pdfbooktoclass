"""
Dog Man 4 对话数据注入
将精选的对白写入 analysis_dogman4/*.json
"""
import json
import os

BASE = r'C:\Users\15787\Desktop\book1'
ANALYSIS_DIR = os.path.join(BASE, 'analysis_dogman4')

# 每章精选对白 (从OCR提取+人工校对翻译)
DIALOGUES = {
    'foreword': [
        {"english": "We're George and Harold!", "chinese": "我们是George和Harold！"},
        {"english": "As you might remember, we're in 5th Grade now. That means we're totally mature!", "chinese": "你可能还记得，我们现在上五年级了。这意味着我们完全成熟了！"},
        {"english": "And deep, too, y'all!", "chinese": "而且还很有深度呢！"},
        {"english": "Our new teacher has been making us read all of these old-timey books.", "chinese": "我们的新老师让我们读好多老掉牙的书。"},
        {"english": "What a splendid book, my good man! Let me adjust my monocle so I may imbibe its essence.", "chinese": "多么精彩的书啊，我的好先生！让我调整一下单片眼镜，好细细品味它的精髓。"},
        {"english": "Those aren't monocles! They're just rings from plastic milk jugs!", "chinese": "那不是单片眼镜！那只是塑料牛奶罐上的环！"},
        {"english": "What? We can't use our imaginations anymore?", "chinese": "怎么？我们现在不能用想象力了吗？"},
        {"english": "One of those old-timey books was called EAST OF EDEN.", "chinese": "其中一本老书叫《伊甸之东》。"},
        {"english": "THOU MAYEST!!! What does that mean?", "chinese": "「你可以」！！！这是什么意思？"},
        {"english": "It means you have a choice. Free will!", "chinese": "这意味着你有选择权。自由意志！"},
        {"english": "It inspired us to write our own sequel to EAST OF EDEN.", "chinese": "它启发我们写了《伊甸之东》的续集。"},
    ],
    'chapter01': [
        {"english": "chief! You're LATE Again!", "chinese": "局长！你又迟到了！"},
        {"english": "Hello, there!!! Please allow me to introduce myself.", "chinese": "你好啊！！！请允许我做个自我介绍。"},
        {"english": "I'm Mrs. Suspicionflame, the world's greatest baby-sitter! Here's my card... and my impressive list of references.", "chinese": "我是Suspicionflame夫人，世界上最好的保姆！这是我的名片……还有令人印象深刻的推荐信。"},
        {"english": "I specialize in cat-sitting... and I can start today!", "chinese": "我专门做猫咪看护……今天就可以开始！"},
        {"english": "Bye, Dog Man! Have fun at work!", "chinese": "再见，Dog Man！工作愉快！"},
        {"english": "Well, hello there, young man.", "chinese": "嗯，你好啊，年轻人。"},
        {"english": "Hi, Papa! — I AM NOT YOUR PAPA! — Yes you are!", "chinese": "嗨，爸爸！— 我不是你爸爸！— 你就是！"},
        {"english": "I'm a professional governess! I've got a British accent and everything!", "chinese": "我是专业的家庭教师！我有英国口音，什么都齐全！"},
        {"english": "Sing me a song. — OK, I will!", "chinese": "唱首歌给我听。— 好的，我唱！"},
        {"english": "What'cha doing? — I'm fixing 80-HD!", "chinese": "你在干啥？— 我在修80-HD！"},
        {"english": "Hey! Did you add solar panels? — Yeah. — Wow! You can't even see 'em!", "chinese": "嘿！你加了太阳能板？— 是啊。— 哇！完全看不出来！"},
        {"english": "Hey! Where are all the missiles? — I took 'em out! 80-HD is my friend. He doesn't need missiles!", "chinese": "嘿！导弹都去哪了？— 我拆掉了！80-HD是我的朋友。他不需要导弹！"},
        {"english": "He is NOT your friend! — Yes he is! — No he's NOT!", "chinese": "他不是你的朋友！— 他是！— 他不是！"},
        {"english": "Obedience does NOT equal friendship!!!", "chinese": "服从不等于友谊！！！"},
        {"english": "How does he get any power at night? — He doesn't. He sleeps at night just like me!", "chinese": "他晚上怎么有电？— 他没有。他和我一样晚上睡觉！"},
        {"english": "THAT DOES IT! YOU AND I NEED to have a TALK! — No we don't! — No we don't!!!", "chinese": "够了！你和我需要谈谈！— 不需要！— 不需要！！！"},
        {"english": "Look—I'll buy you some ice cream! OK! Let's go!", "chinese": "听着——我给你买冰淇淋！OK！走吧！"},
    ],
    'chapter02': [
        {"english": "Dog Man should be here any minute. — Is he ALWAYS this late?", "chinese": "Dog Man应该马上到。— 他总是这么晚吗？"},
        {"english": "Yeah—but he's a maverick! He plays by his own rules... but he gets the job done!", "chinese": "是啊——但他是个独行侠！他按自己的规则来……但他能把事情搞定！"},
        {"english": "He's the thinking man's Rin Tin Tin!!!", "chinese": "他是有思想的Rin Tin Tin！！！"},
        {"english": "WHY DO WE HAVE TO GO THROUGH THIS EVERY DAY?", "chinese": "我们为什么每天都要来这一套？"},
        {"english": "Dog Man, you are going to be the BARK KNIGHT!", "chinese": "Dog Man，你将成为吠叫骑士！"},
        {"english": "Ain't that right, Dog Man?", "chinese": "对吧，Dog Man？"},
        {"english": "OK! Let's go make a movie!", "chinese": "OK！我们去拍电影吧！"},
        {"english": "This is gonna be GREAT!", "chinese": "这一定会很棒！"},
        {"english": "I'm Yolay Caprese, the world's greatest stuntman! I'll be doing my own stunts!", "chinese": "我是Yolay Caprese，世界上最棒的特技演员！我要亲自做特技！"},
        {"english": "And I bet he won't make any mistakes this time!", "chinese": "我打赌他这次不会搞砸！"},
        {"english": "You're the bodyguard! — Oh, boy! I get to protect Yolay Caprese!", "chinese": "你是保镖！— 哦，太好了！我可以保护Yolay Caprese！"},
        {"english": "Just make sure nothing bad happens! — You can count on me!", "chinese": "确保不出任何事！— 包在我身上！"},
    ],
    'chapter03': [
        {"english": "Hey! Where do you think you're going? — He's coming with us!", "chinese": "嘿！你以为你要去哪？— 他跟我们一起走！"},
        {"english": "Make him stay here! — Sorry, kid! — But WHY?", "chinese": "让他留在这里！— 抱歉，孩子！— 但为什么？"},
        {"english": "Just make him stay here—or NO ICE CREAM!", "chinese": "让他留在这——不然没冰淇淋吃！"},
        {"english": "You're EVIL! — And now you're JAYWALKING! Boy, you really ARE evil!", "chinese": "你太邪恶了！— 你还乱穿马路！孩子，你真是太邪恶了！"},
        {"english": "Maybe I should be taking lessons from YOU!", "chinese": "也许我该向你学习！"},
        {"english": "Give yourself to the DARK SIDE! DESTINY!", "chinese": "投奔黑暗面吧！这是命运！"},
        {"english": "I don't WANT to be evil! — It's in your blood, my son.", "chinese": "我不想变坏！— 这是你的血统，儿子。"},
        {"english": "You can't escape your destiny!", "chinese": "你逃不掉你的命运！"},
        {"english": "But I WANT to be good! — GOOD IS FOR CHUMPS!", "chinese": "但我想做好人！— 好人是蠢货！"},
        {"english": "I'm gonna teach you everything I know about being a SUPER VILLAIN!", "chinese": "我要把我当超级反派的一切本事都教给你！"},
    ],
    'chapter04': [
        {"english": "Hi, I'm Sarah Hatoff, the world's greatest reporter. Today is the first day of shooting for the new Dog Man movie!", "chinese": "嗨，我是Sarah Hatoff，世界上最棒的记者。今天是Dog Man新电影开拍的第一天！"},
        {"english": "Let's meet some of the fans! Oh, look! It's Li'l Petey!", "chinese": "让我们采访些粉丝吧！哦，快看！是小Petey！"},
        {"english": "Hi, Sarah. Hi, Zuzu. — You must be the nanny! Are you excited about the Dog Man movie?", "chinese": "嗨，Sarah。嗨，Zuzu。— 你一定是保姆吧！对Dog Man电影感到兴奋吗？"},
        {"english": "This is the WORST movie idea EVER!!! — Yeah! But it's gonna make a billion dollars!", "chinese": "这是有史以来最烂的电影创意！！！— 是啊！但能赚十亿美金呢！"},
        {"english": "Here come the stars!", "chinese": "明星们来了！"},
        {"english": "I'm Yolay Caprese! I do all my own stunts!", "chinese": "我是Yolay Caprese！我亲自做所有特技！"},
        {"english": "Don't worry, Yolay. Dog Man will protect you!", "chinese": "别担心，Yolay。Dog Man会保护你！"},
        {"english": "We're the bad guys, remember? — Yes! But we're only PRETENDING to be bad guys!", "chinese": "我们是坏蛋，记得吗？— 是！但我们只是假装当坏蛋！"},
        {"english": "Dude, we are TOTALLY rockin' these bad guy costumes!", "chinese": "哥们，我们穿坏蛋装真是太帅了！"},
        {"english": "This is just for pretend, though, right? — Sure, kid! It's ALL just make-believe!", "chinese": "这只是假装的对吧？— 当然，孩子！全都是假装的！"},
    ],
    'chapter05': [
        {"english": "I have HAD it with these DOG-Gone crimes in this DOG-Gone city!!!", "chinese": "我受够了这个该死的城市里这些该死的犯罪！！！"},
        {"english": "Get me the DOG-MAN!!! — Here I am, chief! I'm ready to roll!!!", "chinese": "给我叫Dog Man来！！！— 我来了，局长！准备出发！！！"},
        {"english": "You've been a BAD DOGGY! DOG MAN!!", "chinese": "你真是个坏狗狗！DOG MAN！！"},
        {"english": "And if one MORE thing goes wrong, you're FIRED!", "chinese": "如果再搞砸一件事，你就被炒了！"},
        {"english": "He's gonna lick my face!!! I can't take it! Spare me the indignity!!!", "chinese": "他要舔我的脸！！！我受不了了！饶了我吧！！！"},
        {"english": "What did you do THIS time? — Were you a bad doggy AGAIN?", "chinese": "你这次又干了什么？— 你又当坏狗狗了？"},
        {"english": "Leave him alone! Everybody makes mistakes!!!", "chinese": "别欺负他！每个人都会犯错！！！"},
        {"english": "He's hiding behind that plant again!", "chinese": "他又躲在那棵植物后面了！"},
        {"english": "You're FIRED, Dog Man! Turn in your badge!", "chinese": "你被炒了，Dog Man！交出你的警徽！"},
        {"english": "But chief—! — NO BUTS! You're THROUGH!", "chinese": "但局长——！— 没有但是！你完了！"},
    ],
    'chapter06': [
        {"english": "UH-OH! Dog Man is in BIG trouble now!", "chinese": "糟糕！Dog Man现在有大麻烦了！"},
        {"english": "I've finally figured out a plan to shut this movie DOWN!!! C'mon, Kid!", "chinese": "我终于想出了搞垮这部电影的计划！！！来，孩子！"},
        {"english": "Don't call me 'kid.' Call me 'Cat Kid.' — Why?", "chinese": "别叫我'孩子'。叫我'Cat Kid'。— 为什么？"},
        {"english": "It's my superhero name! — We're NOT superheroes! We're super villains!", "chinese": "这是我的超级英雄名字！— 我们不是超级英雄！我们是超级反派！"},
        {"english": "We're the BAD GUYS, remember? — The pretend bad guys. Right?", "chinese": "我们是坏蛋，记得吗？— 假装当坏蛋。对吧？"},
        {"english": "C'mon, Cat Kid!!! — Papa?", "chinese": "来吧，Cat Kid！！！— 爸爸？"},
        {"english": "I'm setting a trap! — Why? — So we can capture Yolay Caprese!", "chinese": "我在设陷阱！— 为什么？— 这样我们就能抓住Yolay Caprese！"},
        {"english": "The Bark Knight rises! Dog Man digs a tunnel to save the day!", "chinese": "吠叫骑士崛起！Dog Man挖隧道去拯救世界！"},
        {"english": "I'm gonna GET that dog-headed cop... if it's the last thing I do!", "chinese": "我一定要抓住那个狗头警察……这是我这辈子最后要做的事！"},
        {"english": "Cat Kid—You SAVED US!!!", "chinese": "Cat Kid——你救了我们！！！"},
    ],
    'chapter07': [
        {"english": "I've finally figured out a plan to shut this movie DOWN! C'mon, Kid!", "chinese": "我终于想出了搞垮这部电影的计划！来，孩子！"},
        {"english": "Don't call me 'kid.' Call me 'Cat Kid.'", "chinese": "别叫我'孩子'。叫我'Cat Kid'。"},
        {"english": "We're NOT superheroes! We're super villains! We're the BAD GUYS, remember?", "chinese": "我们不是超级英雄！我们是超级反派！我们是坏蛋，记得吗？"},
        {"english": "The pretend bad guys. Right? — C'mon, Cat Kid!!!", "chinese": "假装当坏蛋。对吧？— 来吧，Cat Kid！！！"},
        {"english": "So we can capture Yolay Caprese in this lasso!", "chinese": "这样我们就可以用这个套索抓住Yolay Caprese！"},
        {"english": "I finally have a plan that's EVIL enough!", "chinese": "我终于想出了一个够邪恶的计划！"},
        {"english": "Cat Kid is having second thoughts about being a villain...", "chinese": "Cat Kid对当反派开始动摇了……"},
        {"english": "But I don't WANT to be a bad guy!", "chinese": "但我不想当坏蛋！"},
        {"english": "It's in your blood! You can't fight destiny!", "chinese": "这是你的血统！你无法对抗命运！"},
        {"english": "The robot weenies are out of control! This is a catastrophe!", "chinese": "机器人热狗失控了！这是一场灾难！"},
    ],
    'chapter08': [
        {"english": "I have HAD it with these dog-gone disasters in this dog-gone studio!!!", "chinese": "我受够了这个破制片厂里的这些破灾难！！！"},
        {"english": "Me Too! — Me Three! — I'm Ruined!", "chinese": "我也是！— 我三也是！— 我完蛋了！"},
        {"english": "How could things get any worse?", "chinese": "情况还能更糟吗？"},
        {"english": "I'm gonna get that dog-headed cop... if it's the LAST thing I do!", "chinese": "我要抓住那个狗头警察……这是我这辈子最后一件事！"},
        {"english": "Weenies began to organize! Listen up, bubs!", "chinese": "热狗们开始组织起来了！听好了，兄弟们！"},
        {"english": "Cat Kid—You SAVED US!!!", "chinese": "Cat Kid——你救了我们！！！"},
        {"english": "We're the SUPER HEROES! — Actually, we're just regular heroes.", "chinese": "我们是超级英雄！— 其实，我们只是普通英雄。"},
        {"english": "But we SAVED the day! — Yeah, we totally did!", "chinese": "但我们拯救了这一天！— 是啊，我们确实做到了！"},
        {"english": "All the mecha-weenies just GAVE UP!", "chinese": "所有机器热狗都放弃了！"},
        {"english": "But I'm NOT giving up! I've got one final plan!", "chinese": "但我不会放弃！我还有个最终计划！"},
    ],
    'chapter09': [
        {"english": "Bye-bye, nice lady! — I can't believe it!!!", "chinese": "拜拜，好心的女士！— 我简直不敢相信！！！"},
        {"english": "If only I could make him BIGGER! I need a super growth formula!", "chinese": "要是我能让他变大就好了！我需要超级生长配方！"},
        {"english": "Preferably a non-aerosol spray!!!", "chinese": "最好是非气溶胶喷雾！！！"},
        {"english": "Hey! Wait a minute... I know just where to go!!!", "chinese": "嘿！等一下……我知道该去哪！！！"},
        {"english": "Quick! I need a can of Cannery Grow!", "chinese": "快！我需要一罐Cannery Grow！"},
        {"english": "Hi. Welcome to Cannery Grow! — I need a can of Cannery Grow!", "chinese": "嗨。欢迎来到Cannery Grow！— 我需要一罐Cannery Grow！"},
        {"english": "Do you have a membership card? — A WHAT?", "chinese": "你有会员卡吗？— 有什么？"},
        {"english": "Would you like to sign up for our rewards program?", "chinese": "你想注册我们的积分计划吗？"},
        {"english": "I just WANT a can of Cannery Grow!!!", "chinese": "我就想要一罐Cannery Grow！！！"},
        {"english": "Sorry, we're closed today! — THIS is the WORST customer service EVER!", "chinese": "抱歉，我们今天关门！— 这真是史上最烂的客服！"},
    ],
    'chapter10': [
        {"english": "ALRIGHT, ALRIGHT! I was just doin' my job!", "chinese": "好了好了！我只是在做好我的工作！"},
        {"english": "All I wanted to do was HELP you!!!", "chinese": "我只是想帮你！！！"},
        {"english": "I tried my best, but... ya didn't have to be so mean!", "chinese": "我尽力了，但……你没必要这么刻薄！"},
        {"english": "All ya had to do was ask NICELY!!! Ya know!!!", "chinese": "你只需要好好说！！！你知道吗！！！"},
        {"english": "I'm sorry. You're right! — I'll ask nicely, OK?", "chinese": "对不起。你说得对！— 我会好好说的，好吗？"},
        {"english": "May I please have a can of Cannery Grow? — Sorry, we're closed today!", "chinese": "请问我可以要一罐Cannery Grow吗？— 抱歉，我们今天关门！"},
        {"english": "Oh yeah? Well I'm callin' 9-1-1!!!", "chinese": "哦是吗？那我打911！！！"},
        {"english": "THOU MAYEST! — You have a CHOICE!", "chinese": "你可以！— 你有选择权！"},
        {"english": "80-HD chooses to be GOOD! He's my FRIEND!", "chinese": "80-HD选择做好人！他是我的朋友！"},
        {"english": "Solar panels replace the atomic battery! Freedom is yours, 80-HD!", "chinese": "太阳能板取代了原子电池！80-HD，你自由了！"},
    ],
    'chapter11': [
        {"english": "Maybe he just needs a little kick!! — PAPA! NO!!!", "chinese": "也许他就是需要踢一脚！！— 爸爸！不！！！"},
        {"english": "Yep! I was right!!! All he needed was a little kick!!!", "chinese": "没错！我就说嘛！！！他就是需要踢一脚！！！"},
        {"english": "Belly-achin'!!! Such a baby!!!", "chinese": "肚子疼！！！真是个宝宝！！！"},
        {"english": "He wasn't even your friend!!!", "chinese": "他甚至不是你的朋友！！！"},
        {"english": "And besides—friends don't matter anyway!", "chinese": "而且——朋友根本不重要！"},
        {"english": "It's all about FAMILY!!! Your blood! Your roots! Your destiny!", "chinese": "重要的是家人！！！你的血脉！你的根源！你的命运！"},
        {"english": "That's what's important!", "chinese": "这才是最重要的！"},
        {"english": "You don't have to be perfect to be good.", "chinese": "你不必完美，才能变好。"},
        {"english": "I'll never be perfect... — That's OK. Nobody is.", "chinese": "我永远不会完美……— 没关系。没有人是完美的。"},
        {"english": "We're all misfits... and that's OK!", "chinese": "我们都是格格不入的人……但这没关系！"},
    ],
}


def main():
    for folder, dialogues in DIALOGUES.items():
        json_path = os.path.join(ANALYSIS_DIR, f'{folder}_data.json')
        if not os.path.exists(json_path):
            print(f'⚠️  {json_path} 不存在，跳过')
            continue

        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        data[folder]['dialogues'] = dialogues

        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        print(f'OK {folder}: {len(dialogues)} dialogues written')

    print('All done!')


if __name__ == '__main__':
    main()
