# -*- coding: utf-8 -*-
"""
Jock Studio 汉化补丁 - 文本抽取工具
=====================================
扫描游戏所有 bundle，把需要翻译的文本抽取到 translations.json：
  - 对话文本：MonoBehaviour.textMap.idToText.values[]
  - UI 文本 ：TextMeshPro 的 m_text / m_Text

输出：
  translations.json   去重后的翻译字典 { 原文: "" } —— 在引号内填中文即可
  context.json        每条原文的出现位置（便于定位/校对）
  stats.txt           统计信息
"""
import os
import re
import json
from collections import OrderedDict

import UnityPy

# ---------- 路径 ----------
HERE = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.dirname(HERE)
DATA_ROOT = os.path.join(GAME_ROOT, "JockStudio_Data", "StreamingAssets", "aa")
BUNDLE_DIR = os.path.join(DATA_ROOT, "StandaloneWindows64")

TRANS_FILE = os.path.join(HERE, "translations.json")
CONTEXT_FILE = os.path.join(HERE, "context.json")
STATS_FILE = os.path.join(HERE, "stats.txt")


def is_translatable(s):
    """是否为需要翻译的非空文本。"""
    if not isinstance(s, str):
        return False
    s = s.strip()
    if not s:
        return False
    # 纯数字/标点/符号不需要
    if not re.search(r"[A-Za-z]", s):
        return False
    return True


def walk_strings(node):
    """递归收集 (路径, 字符串值)。"""
    out = []
    if isinstance(node, str):
        out.append(("", node))
    elif isinstance(node, dict):
        for k, v in node.items():
            for p, s in walk_strings(v):
                out.append((f".{k}{p}", s))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            for p, s in walk_strings(v):
                out.append((f"[{i}]{p}", s))
    return out


def main():
    if not os.path.isdir(BUNDLE_DIR):
        print(f"[!] 找不到 bundle 目录: {BUNDLE_DIR}")
        return

    files = sorted(f for f in os.listdir(BUNDLE_DIR) if f.endswith(".bundle"))
    print(f"[*] 扫描 {len(files)} 个 bundle ...")

    # 去重字典：原文 -> 翻译(空)
    trans = OrderedDict()
    # 上下文：原文 -> [位置...]
    context = {}
    dialogue_count = 0
    ui_count = 0
    bundle_touched = set()

    def add_text(original, where):
        if not is_translatable(original):
            return
        if original not in trans:
            trans[original] = ""
            context[original] = []
        context[original].append(where)
        return original

    for i, fn in enumerate(files):
        path = os.path.join(BUNDLE_DIR, fn)
        try:
            env = UnityPy.load(path)
        except Exception as e:
            continue
        touched = False
        for obj in env.objects:
            if obj.type.name != "MonoBehaviour":
                continue
            try:
                tree = obj.read_typetree()
            except Exception:
                continue
            if not isinstance(tree, dict):
                continue
            pid = obj.path_id
            name = tree.get("m_Name", "") or ""

            # --- 对话：textMap.idToText ---
            tm = tree.get("textMap")
            if isinstance(tm, dict):
                idt = tm.get("idToText")
                if isinstance(idt, dict):
                    keys = idt.get("keys", []) or []
                    vals = idt.get("values", []) or []
                    for idx, val in enumerate(vals):
                        key = keys[idx] if idx < len(keys) else ""
                        if add_text(val, {"kind": "dialogue", "bundle": fn,
                                          "path_id": pid, "index": idx, "key": key,
                                          "scenario": name}):
                            dialogue_count += 1
                            touched = True

            # --- UI 文本：TMP m_text / m_Text ---
            for fld in ("m_text", "m_Text"):
                v = tree.get(fld)
                if isinstance(v, str) and v.strip():
                    if add_text(v, {"kind": "ui", "bundle": fn, "path_id": pid,
                                    "field": fld, "name": name}):
                        ui_count += 1
                        touched = True

        if touched:
            bundle_touched.add(fn)
        if (i + 1) % 500 == 0:
            print(f"  ... {i+1}/{len(files)}")

    # 写 translations.json
    with open(TRANS_FILE, "w", encoding="utf-8") as f:
        json.dump(trans, f, ensure_ascii=False, indent=2)
    # 写 context.json
    with open(CONTEXT_FILE, "w", encoding="utf-8") as f:
        json.dump(context, f, ensure_ascii=False, indent=2)

    stats = (
        f"Jock Studio 汉化补丁 - 抽取统计\n"
        f"================================\n"
        f"bundle 总数         : {len(files)}\n"
        f"含可翻译文本的 bundle: {len(bundle_touched)}\n"
        f"对话文本条数(含重复) : {dialogue_count}\n"
        f"UI 文本条数(含重复)  : {ui_count}\n"
        f"去重后唯一字符串     : {len(trans)}\n"
        f"\n输出文件:\n"
        f"  {TRANS_FILE}\n"
        f"  {CONTEXT_FILE}\n"
    )
    with open(STATS_FILE, "w", encoding="utf-8") as f:
        f.write(stats)

    print("\n" + stats)
    print("[+] 完成。请编辑 translations.json，在每条原文后的 \"\" 内填入中文翻译，")
    print("    然后运行 apply_patch.py 写回游戏。")


if __name__ == "__main__":
    main()
