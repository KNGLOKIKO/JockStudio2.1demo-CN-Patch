# -*- coding: utf-8 -*-
"""check_real.py — 检查真正需要翻译但未翻译的文本。"""
import os
import json
import re
import UnityPy

HERE = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.dirname(HERE)
BUNDLE_DIR = os.path.join(GAME_ROOT, "JockStudio_Data", "StreamingAssets", "aa", "StandaloneWindows64")
DATA_UNITY = os.path.join(GAME_ROOT, "JockStudio_Data", "data.unity3d")

def is_translatable(text):
    """判断文本是否需要翻译（排除纯数字、纯标点、时间格式等）。"""
    if not text or not text.strip():
        return False
    # 已经是中文
    if any(c >= '\u4e00' for c in text):
        return False
    # 纯数字
    if re.match(r'^[\d\s.]+$', text):
        return False
    # 纯标点
    if re.match(r'^[\W\s]+$', text, re.UNICODE) and not any(c.isalpha() for c in text):
        return False
    # 时间格式 (5 PM, 10 AM)
    if re.match(r'^\d+\s*[AP]M$', text):
        return False
    # 太短的单字符
    if len(text.strip()) == 1 and not text.strip().isalpha():
        return False
    return True

def main():
    untranslated = []
    total_texts = 0
    translated_texts = 0

    files = sorted(f for f in os.listdir(BUNDLE_DIR) if f.endswith(".bundle"))
    print(f"[*] 扫描 {len(files)} 个 bundle...")

    for fn in files:
        path = os.path.join(BUNDLE_DIR, fn)
        try:
            env = UnityPy.load(path)
        except Exception:
            continue

        for obj in env.objects:
            if obj.type.name != "MonoBehaviour":
                continue
            try:
                tree = obj.read_typetree()
            except Exception:
                continue
            if not isinstance(tree, dict):
                continue

            texts = []
            tm = tree.get("textMap")
            if isinstance(tm, dict):
                idt = tm.get("idToText")
                if isinstance(idt, dict) and isinstance(idt.get("values"), list):
                    texts.extend(idt["values"])
            for fld in ("m_text", "m_Text"):
                v = tree.get(fld)
                if isinstance(v, str):
                    texts.append(v)

            for v in texts:
                if isinstance(v, str) and v.strip():
                    total_texts += 1
                    if any(c >= '\u4e00' for c in v):
                        translated_texts += 1
                    elif is_translatable(v):
                        untranslated.append((fn, v[:100]))

    # 也检查 data.unity3d
    if os.path.exists(DATA_UNITY):
        try:
            env = UnityPy.load(DATA_UNITY)
            for obj in env.objects:
                if obj.type.name != "MonoBehaviour":
                    continue
                try:
                    tree = obj.read_typetree()
                except Exception:
                    continue
                if not isinstance(tree, dict):
                    continue
                for fld in ("m_text", "m_Text"):
                    v = tree.get(fld)
                    if isinstance(v, str) and v.strip():
                        total_texts += 1
                        if any(c >= '\u4e00' for c in v):
                            translated_texts += 1
                        elif is_translatable(v):
                            untranslated.append(("data.unity3d", v[:100]))
        except Exception:
            pass

    print(f"\n=== 统计 ===")
    print(f"总文本数: {total_texts}")
    print(f"已翻译(含中文): {translated_texts}")
    print(f"未翻译(需要翻译): {len(untranslated)}")
    if total_texts > 0:
        print(f"翻译覆盖率: {translated_texts/total_texts*100:.1f}%")

    print(f"\n=== 未翻译文本 (全部) ===")
    for fn, text in untranslated:
        print(f"  [{fn[:20]}] {text}")

    with open(os.path.join(HERE, "_untranslated_real.json"), "w", encoding="utf-8") as f:
        json.dump([{"bundle": fn, "text": text} for fn, text in untranslated],
                  f, ensure_ascii=False, indent=2)
    print(f"\n[*] 已保存到 _untranslated_real.json")

if __name__ == "__main__":
    main()
