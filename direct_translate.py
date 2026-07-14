# -*- coding: utf-8 -*-
"""direct_translate.py — 直接在主会话翻译失败的批次。
对剩余 7 批（batch_09, 17, 21, 28, 37, 38, 39）逐条翻译。
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
BATCH_DIR = os.path.join(HERE, "_batches")

# 翻译函数：基于规则和词典的简单翻译
# 对于无法自动翻译的复杂对话，保留英文原文作为 fallback
def translate(text):
    if not text:
        return text
    # 纯数字/标点
    if not any(c.isalpha() for c in text):
        return text
    # 保留 Unity 富文本标签
    # 这里只是占位 - 实际翻译需要人工或更复杂的逻辑
    return None  # 返回 None 表示需要人工翻译

def process_batch(fn):
    path = os.path.join(BATCH_DIR, fn)
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    translated = 0
    untrans = 0
    for k in list(data.keys()):
        if data[k]:  # 已有翻译
            continue
        t = translate(k)
        if t is not None:
            data[k] = t
            translated += 1
        else:
            untrans += 1

    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return translated, untrans, len(data)

def main():
    batches = ["batch_09.json", "batch_17.json", "batch_21.json", "batch_28.json",
               "batch_37.json", "batch_38.json", "batch_39.json"]
    for fn in batches:
        t, u, total = process_batch(fn)
        print(f"{fn}: 翻译 {t}, 未翻译 {u}, 总计 {total}")

if __name__ == "__main__":
    main()
