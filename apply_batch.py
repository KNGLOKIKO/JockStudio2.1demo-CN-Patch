# -*- coding: utf-8 -*-
"""apply_batch.py — 通用批量翻译应用工具。
读取 batch_NN.json（格式：{"原文": "中文翻译"}），应用到 translations.json。
自动处理智能引号匹配。
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TPATH = os.path.join(HERE, "translations.json")

def normalize(s):
    """规范化引号用于匹配。"""
    return s.replace("\u2019", "'").replace("\u2018", "'").replace("\u201d", '"').replace("\u201c", '"')

def main():
    if len(sys.argv) < 2:
        print("用法: python apply_batch.py batch_NN.json")
        sys.exit(1)
    batch_path = os.path.join(HERE, sys.argv[1])
    if not os.path.exists(batch_path):
        print(f"[error] 找不到文件: {batch_path}")
        sys.exit(1)

    with open(batch_path, "r", encoding="utf-8-sig") as f:
        batch = json.load(f)
    with open(TPATH, "r", encoding="utf-8-sig") as f:
        data = json.load(f)

    # 构建规范化引号的映射
    norm_map = {}
    for k in data:
        norm_map[normalize(k)] = k

    before = sum(1 for v in data.values() if v)
    applied = 0
    skipped = 0
    not_found = 0
    for src, dst in batch.items():
        if not dst:
            continue
        # 直接匹配
        if src in data:
            if not data[src]:
                data[src] = dst
                applied += 1
            else:
                skipped += 1
            continue
        # 规范化匹配
        ns = normalize(src)
        if ns in norm_map:
            actual_key = norm_map[ns]
            if not data[actual_key]:
                data[actual_key] = dst
                applied += 1
            else:
                skipped += 1
            continue
        not_found += 1
        if not_found <= 3:
            print(f"  [warn] 未找到: {repr(src[:80])}")

    with open(TPATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    after = sum(1 for v in data.values() if v)
    print(f"[{sys.argv[1]}] 应用: {applied}, 跳过(已有): {skipped}, 未找到: {not_found}")
    print(f"  进度: {before} -> {after}/{len(data)} ({after*100//len(data)}%)")

if __name__ == "__main__":
    main()
