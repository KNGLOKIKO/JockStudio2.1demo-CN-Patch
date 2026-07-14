# -*- coding: utf-8 -*-
"""batch_translate_1.py — 第 1 批翻译（短文本前 100 条）。
保留 Unity 富文本标签（<i>, <color>, <voffset>, <cspace>, <size> 等）。
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
TPATH = os.path.join(HERE, "translations.json")

# 翻译词典：原文 -> 中文
TRANS = {
    "If you say so. Anyway, I need to resume my laps.": "你说了算。总之，我得继续游泳了。",
    "<i>I just have to dive in I guess.</i>": "<i>我想我只能跳进去了。</i>",
    "Ace": "Ace",
    "Yuuto": "Yuuto",
    "Leo": "Leo",
    "Derek": "Derek",
    "Bryce": "Bryce",
    "Zayne": "Zayne",
    "Avan": "Avan",
    "B": "B",
    "A": "A",
    "F": "F",
    "D<voffset=0.2em><size=60%>+</size></voffset>": "D<voffset=0.2em><size=60%>+</size></voffset>",
    "C<voffset=0.2em><size=60%>-</size></voffset>": "C<voffset=0.2em><size=60%>-</size></voffset>",
    "A<voffset=0.2em><size=60%>+</size></voffset>": "A<voffset=0.2em><size=60%>+</size></voffset>",
    "G.P<cspace=0.1em>.A.</cspace>": "G.P<cspace=0.1em>.A.</cspace>",
    "Select <color=\"black\">outfits</color>": "选择<color=\"black\">服装</color>",
    "Th-That's weird… Did I wake up BEFORE my alarm?": "这……好奇怪……我难道在闹钟响之前就醒了？",
    "Hold on… What's this message from Jacques?": "等等……Jacques 发来的这条消息是什么？",
    "Oh yeah… I still need to decide on that.": "哦对……我还需要决定那件事。",
    "I guess that's easier said than done…": "我觉得说起来容易做起来难……",
    "Okay, enough killing time. I should head to class.": "好了，不能再磨蹭了。我该去上课了。",
    "I better get dressed and head out!": "我得赶紧穿好衣服出门了！",
    "Y-Yuuto… I don't think what you're doing is safe…": "Yuuto……我觉得你这样做不太安全……",
    "What did he say…?": "他说了什么……？",
    "I… don't think that's how it works, my dude.": "我……觉得不是那样的，兄弟。",
    "Aww, but moooom! I was gonna do it!": "哎，但是妈——！我本来就要去做了！",
    "Boo, that woulda been interesting.": "切，那本来会很有趣的。",
    "A-Ahh… hey, g-guys?": "啊——……嘿，各……各位？",
    "Ahh, Ace! You made it!": "啊，Ace！你来了！",
    "Oof, you startled me…!": "呜，你吓到我了……！",
    "Nah, it's okay! We actually just got here too!": "没事！其实我们也刚到！",
    "H-Hey, I won't break that easy! I think…": "嘿——嘿，我不会那么容易坏的！大概……",
    "Cut it out, you two.": "你们两个，别闹了。",
    "Tch, whatever.": "啧，随便吧。",
    "I think you're fine, Leo~": "我觉得你挺好的，Leo～",
    "Duh! What else would we be here for?!": "废话！不然我们来这里干嘛？！",
    "*gulp* I-I'm kinda scared of your routine, then…": "*吞口水* 那……我有点害怕你们的训练了……",
    "That's not how training works, stupid…": "训练不是那样练的，笨蛋……",
    "Huh? What's your favorite type of fitness, Yuuto?": "嗯？你最喜欢什么类型的健身，Yuuto？",
    "Oh no…": "糟糕……",
    "Oh shii, here we go again…": "哦豁，又来了……",
    "FITNESSDICK IN YOUR MOUTH! HAH GOTTEM!": "健身老二塞你嘴里！哈抓到了！",
    "*groans*": "*呻吟*",
    "Hehe~": "嘿嘿～",
    "Ack! N-No, I haven't, because…": "啊！不——不是，我还没，因为……",
    "I don't wanna disappoint anyone.": "我不想让任何人失望。",
    "I want everyone.": "我全都要。",
    "I wanna make sure it's worth it.": "我想确保这是值得的。",
    "My magic eight ball said ask later.": "我的魔法八号球说晚点再问。",
    "I want it to be special.": "我想让它特别一点。",
    "I'm not ready yet.": "我还没准备好。",
    "I really don't wanna disappoint anyone.": "我真的不想让任何人失望。",
    "Y-You're sounding a little too greedy there…": "你——你听起来有点太贪心了……",
    "It better be. Just know you can't back out now.": "最好是。记住你现在可不能反悔了。",
    "All hail the magic eight ball!": "魔法八号球万岁！",
    "I… really want it to be special.": "我……真的想让它特别一点。",
    "I just need a little more time… if it's alright.": "我只是需要多一点时间……如果可以的话。",
    "I agree.": "我同意。",
    "But you do have experience being a perv!": "但你确实有当变态的经验！",
    "Wh-What does that have to do with this…?": "这……这跟这有什么关系……？",
    "Yeah! You can pick out poses that look sexy, hehe!": "对！你可以挑出看起来性感的姿势，嘿嘿！",
    "*gulp* I-I guess I can give it a shot…?": "*吞口水* 我……我想我可以试试……？",
    "Prez, if you wouldn't mind?": "社长，如果不介意的话？",
    "Stop calling me that.": "别那样叫我。",
    "*ehem* Anyway, follow me.": "*咳咳* 总之，跟我来。",
    "Welcome to our private locker room.": "欢迎来到我们的私人更衣室。",
    "W-Wait… This is just for us?!": "等——等等……这是只给我们用的？！",
    "Gotta hand it to you, Prez, you outdid yourself!": "不得不服你，社长，你太厉害了！",
    "*sigh* Didn't I just tell you not to call me that?": "*叹气* 我不是刚说了别那样叫我吗？",
    "*giggles* He has presidential authority, you know.": "*咯咯笑* 他可是有社长权威的哦。",
    "Last warning, Jacques.": "最后一次警告，Jacques。",
    "Yeah, exactly. It's a win-win!": "对，没错。双赢！",
    "Haha, honest as ever.": "哈哈，还是一如既往地诚实。",
    "Guess he got over all that bitchin' from before.": "看来他已经克服了之前那些抱怨了。",
    "Ack, you're right…": "啊，你说得对……",
    "*gulps*": "*吞口水*",
    "A-Ack…! S-Sorry, I can't help it…!": "啊——！对……对不起，我忍不住……！",
    "I like the way it feels between my cheeks ~": "我喜欢它在我两瓣之间的感觉～",
    "Yeah yeah blah blah lecture blah blah.": "是是是，废话废话说教废话废话。",
    "HELICOPTER, HELICOPTER!": "直升机，直升机！",
    "F-Fine… But not cause you said to, got it?!": "行——行吧……但不是因为你说了才做的，懂了吗？！",
    "*chuckles* Sure.": "*轻笑* 好啊。",
    "Haha! Halfway is still admitting it, Ace.": "哈哈！半承认也是承认，Ace。",
    "And he's also halfway hard!": "而且他也半硬了！",
    "*chuckles* This isn't helping your case, Ace.": "*轻笑* 这可帮不了你，Ace。",
    "Yeah, there's a little something for everybody…": "是啊，这里每个人都能找到一点自己喜欢的……",
    "But if you had to pick a favorite…": "但如果你必须选一个最喜欢的……",
    "Gamer twink": "游戏男孩",
    "Stupid, sexy, spandex": "愚蠢，性感，紧身衣",
    "Gym bro": "健身兄弟",
    "Stealth mode": "隐身模式",
    "Grey sweatpants season": "灰色运动裤季节",
    "Coach-hello": "教练你好",
    "You can keep your thoughts to yourself, you know…": "你可以把你的想法留给自己，你知道的……",
    "Cut it out, you creep! Stop peeking in my shirt!": "住手，你这个变态！别往我衣服里看！",
    "If it was up to me, I'd wear mesh everything!": "如果由我决定，我会全穿网纱的！",
    "GAH! I got carried away…!": "啊！我得意忘形了……！",
    "When are you not?": "你什么时候不是这样？",
    "And it didn't disappoint.": "果然没让人失望。",
}

def main():
    with open(TPATH, "r", encoding="utf-8-sig") as f:
        data = json.load(f)
    before = sum(1 for v in data.values() if v)
    applied = 0
    not_found = 0
    # 构建规范化引号的反向映射：规范化后的原文 -> 实际键
    norm_map = {}
    for k in data:
        norm = k.replace("'", "'").replace("'", "'").replace(""", '"').replace(""", '"')
        norm_map[norm] = k
    for src, dst in TRANS.items():
        # 先直接匹配
        if src in data and not data[src]:
            data[src] = dst
            applied += 1
            continue
        # 再用规范化引号匹配
        norm_src = src.replace("'", "'").replace("'", "'").replace(""", '"').replace(""", '"')
        if norm_src in norm_map:
            actual_key = norm_map[norm_src]
            if not data[actual_key]:
                data[actual_key] = dst
                applied += 1
                continue
        not_found += 1
        if not_found <= 5:
            print(f"  [warn] 未找到: {repr(src[:60])}")
    with open(TPATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    after = sum(1 for v in data.values() if v)
    print(f"[batch 1] 应用: {applied}, 未找到: {not_found}")
    print(f"[batch 1] 进度: {before} -> {after}/{len(data)}")

if __name__ == "__main__":
    main()
