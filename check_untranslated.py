# -*- coding: utf-8 -*-
"""check_untranslated.py — 检查游戏中还有哪些文本未被翻译。"""
import os
import json
import UnityPy
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.dirname(HERE)
BUNDLE_DIR = os.path.join(GAME_ROOT, "JockStudio_Data", "StreamingAssets", "aa", "StandaloneWindows64")
DATA_UNITY = os.path.join(GAME_ROOT, "JockStudio_Data", "data.unity3d")
TRANS_FILE = os.path.join(HERE, "translations.json")

# 排除的大 bundle
EXCLUDE = {
    "1e2cbafc91135f75685f5867be5bdd3d.bundle",
    "6d75cc069c82a2a63918342bb74414ba.bundle",
    "76b1c1a7a36ac1b123948642d99bcf73.bundle",
    "910ed6d761c2d72cb54259ffad97d906.bundle",
    "ef83848627b1b9c93a73a43c41a42189.bundle",
}

def main():
    # 加载翻译表
    with open(TRANS_FILE, "r", encoding="utf-8-sig") as f:
        raw = json.load(f)
    trans = {k: v for k, v in raw.items() if isinstance(v, str) and v.strip()}
    print(f"[*] 翻译表: {len(trans)} 条已翻译")

    # 收集游戏中所有文本
    untranslated = []  # [(bundle, field, text)]
    total_texts = 0
    translated_texts = 0

    files = sorted(f for f in os.listdir(BUNDLE_DIR) if f.endswith(".bundle"))
    print(f"[*] 扫描 {len(files)} 个 bundle...")

    for idx, fn in enumerate(files):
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

            # 对话文本
            tm = tree.get("textMap")
            if isinstance(tm, dict):
                idt = tm.get("idToText")
                if isinstance(idt, dict) and isinstance(idt.get("values"), list):
                    for v in idt["values"]:
                        if isinstance(v, str) and v.strip():
                            total_texts += 1
                            if v in trans and trans[v]:
                                translated_texts += 1
                            else:
                                # 检查是否已经是中文
                                if not any(c >= '\u4e00' for c in v):
                                    untranslated.append((fn, "dialogue", v[:80]))

            # UI 文本
            for fld in ("m_text", "m_Text"):
                v = tree.get(fld)
                if isinstance(v, str) and v.strip():
                    total_texts += 1
                    if v in trans and trans[v]:
                        translated_texts += 1
                    else:
                        if not any(c >= '\u4e00' for c in v):
                            untranslated.append((fn, fld, v[:80]))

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
                        if v in trans and trans[v]:
                            translated_texts += 1
                        else:
                            if not any(c >= '\u4e00' for c in v):
                                untranslated.append(("data.unity3d", fld, v[:80]))
        except Exception:
            pass

    print(f"\n=== 统计 ===")
    print(f"总文本数: {total_texts}")
    print(f"已翻译: {translated_texts}")
    print(f"未翻译: {total_texts - translated_texts}")
    print(f"覆盖率: {translated_texts/total_texts*100:.1f}%")

    print(f"\n=== 未翻译文本 (前 50) ===")
    for fn, fld, text in untranslated[:50]:
        print(f"  [{fn}] {fld}: {text}")

    # 按类型统计
    print(f"\n=== 按字段统计 ===")
    fld_counter = Counter(fld for _, fld, _ in untranslated)
    for fld, cnt in fld_counter.most_common():
        print(f"  {fld}: {cnt}")

    # 保存未翻译列表
    with open(os.path.join(HERE, "_untranslated.json"), "w", encoding="utf-8") as f:
        json.dump([{"bundle": fn, "field": fld, "text": text}
                   for fn, fld, text in untranslated], f, ensure_ascii=False, indent=2)
    print(f"\n[*] 已保存到 _untranslated.json ({len(untranslated)} 条)")

if __name__ == "__main__":
    main()
