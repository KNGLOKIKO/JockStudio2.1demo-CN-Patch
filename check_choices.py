# -*- coding: utf-8 -*-
"""check_choices.py — 检查对话选项（choices）是否被翻译。"""
import os
import json
import UnityPy

HERE = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.dirname(HERE)
BUNDLE_DIR = os.path.join(GAME_ROOT, "JockStudio_Data", "StreamingAssets", "aa", "StandaloneWindows64")
TRANS_FILE = os.path.join(HERE, "translations.json")

def main():
    with open(TRANS_FILE, "r", encoding="utf-8-sig") as f:
        raw = json.load(f)
    trans = {k: v for k, v in raw.items() if isinstance(v, str) and v.strip()}

    # 查找对话选项相关的字段
    choice_fields = set()
    untranslated_choices = []
    total_choices = 0
    translated_choices = 0

    files = sorted(f for f in os.listdir(BUNDLE_DIR) if f.endswith(".bundle"))
    print(f"[*] 扫描 {len(files)} 个 bundle，查找对话选项...")

    for fn in files[:500]:  # 先检查前 500 个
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

            # 递归搜索所有字段
            def search_dict(d, prefix=""):
                nonlocal total_choices, translated_choices
                if not isinstance(d, dict):
                    return
                for k, v in d.items():
                    if isinstance(v, str) and v.strip():
                        # 检查是否是对话选项相关字段
                        if any(kw in k.lower() for kw in ["choice", "option", "branch", "select", "answer", "response", "button", "label", "text"]):
                            choice_fields.add(k)
                            if len(v) > 2 and not v.replace(".", "").replace("…", "").replace("!", "").replace("?", "").isdigit():
                                total_choices += 1
                                if v in trans and trans[v]:
                                    translated_choices += 1
                                elif not any(c >= '\u4e00' for c in v):
                                    untranslated_choices.append((fn, k, v[:80]))
                    elif isinstance(v, dict):
                        search_dict(v, prefix + k + ".")
                    elif isinstance(v, list):
                        for item in v:
                            if isinstance(item, dict):
                                search_dict(item, prefix + k + ".")
                            elif isinstance(item, str) and item.strip():
                                if any(kw in k.lower() for kw in ["choice", "option", "branch", "select", "answer", "response", "button", "label", "text"]):
                                    choice_fields.add(k)
                                    if len(item) > 2:
                                        total_choices += 1
                                        if item in trans and trans[item]:
                                            translated_choices += 1
                                        elif not any(c >= '\u4e00' for c in item):
                                            untranslated_choices.append((fn, k, item[:80]))

            search_dict(tree)

    print(f"\n=== 对话选项字段 ===")
    for f in sorted(choice_fields):
        print(f"  {f}")

    print(f"\n=== 统计 ===")
    print(f"总选项文本: {total_choices}")
    print(f"已翻译: {translated_choices}")
    print(f"未翻译: {len(untranslated_choices)}")

    if untranslated_choices:
        print(f"\n=== 未翻译选项 (前 30) ===")
        for fn, fld, text in untranslated_choices[:30]:
            print(f"  [{fn[:20]}] {fld}: {text}")

if __name__ == "__main__":
    main()
