# -*- coding: utf-8 -*-
"""add_extra_translations.py — 添加小游戏 UI 和其他遗漏的翻译。"""
import os
import json

HERE = os.path.dirname(os.path.abspath(__file__))
TRANS_FILE = os.path.join(HERE, "translations.json")

# 需要翻译的额外文本
EXTRA_TRANS = {
    # 小游戏 UI
    "Time's Up": "时间到！",
    "Minigame Complete!": "小游戏完成！",
    "No Lives Left": "没有生命了",
    "Time": "时间",
    "booster": "增益",
    "lives": "生命",
    "Label": "标签",
    "Move Name": "招式名",
    "New Text": "新文本",
    "COMBO": "连击",
    "Climax!": "高潮！",
    "Critical!": "暴击！",
    "Skipping Minigames...": "跳过小游戏...",
    "Top": "上位",
    "Btm": "下位",
    "Couch": "沙发",
    "Bedroom": "卧室",
    "Roles": "角色",
    "Act 1": "第一幕",
    "ACT 1": "第一幕",
    "Film <color=\"black\">results</color>": "影片<color=\"black\">结果</color>",
    "Name": "名字",
    # 其他 UI
    "shift": "Shift",
    "TAB": "Tab",
    "lovense": "Lovense",
    "IO": "IO",
    "Au revoir~": "再见~",
    "Zzzz……": "呼呼呼……",
    "Jocks…": "运动员…",
    "Camera…": "摄像机…",
    "ACTION!": "开拍！",
    "No shit. Took you long enough to figure out.": "废话。你才发现啊。",
    # 泳池场景
    "If you're here to swim I'm afraid you've got the wrong cloths on.": "如果你是来游泳的，恐怕你穿错衣服了。",
    "A-Ack! I'm sorry, I was, uh…": "啊-啊！对不起，我，呃…",
    "The pool's off-limits to non-members during practice hours. And you shouldn't be standing so close without supervision.": "练习时间泳池不对非会员开放。而且你不该没人看管就站这么近。",
    "Uh.. I was actually just on my way to the uh.. to the changing rooms.": "呃.. 我其实正要去.. 去更衣室。",
    "If you say so. Anyway, I need to resume my laps.": "你说了算。总之，我需要继续训练了。",
    "I just have to dive in I guess.": "我猜我只能跳进去了。",
    "Wow the water is just perfect. I see why they would practice here.": "哇，水温刚刚好。我明白他们为什么在这里训练了。",
    "Oh and there's Avan. I better catch up with him.": "哦，Avan 在那里。我最好去追上他。",
    "Look at that speed…! He's like a fish, moving so quickly through the water!": "看那速度…！他像条鱼一样，在水中移动得这么快！",
    "There's no way I'm catching up to him. I might as well wait for him to finish the lap and come back.": "我不可能追上他。不如等他游完一圈回来。",
    # 制作者相关（不翻译但保留）
    "Please read the following terms and conditions carefully before using this visual novel. Your use and continued access of this game constitutes acceptance of these terms.": "请仔细阅读以下使用本视觉小说的条款与条件。您对本游戏的使用和持续访问即表示接受这些条款。",
}

def main():
    # 加载现有翻译
    with open(TRANS_FILE, "r", encoding="utf-8-sig") as f:
        trans = json.load(f)

    added = 0
    updated = 0
    for k, v in EXTRA_TRANS.items():
        if k in trans:
            if not trans[k]:
                trans[k] = v
                added += 1
            elif trans[k] != v:
                trans[k] = v
                updated += 1
        else:
            trans[k] = v
            added += 1

    print(f"[*] 新增: {added}, 更新: {updated}")

    with open(TRANS_FILE, "w", encoding="utf-8") as f:
        json.dump(trans, f, ensure_ascii=False, indent=2)
    print(f"[*] 已保存到 translations.json")

if __name__ == "__main__":
    main()
