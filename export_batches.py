# -*- coding: utf-8 -*-
"""export_batches.py — 导出未翻译文本到多个批次文件。"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
TPATH = os.path.join(HERE, "translations.json")
BATCH_DIR = os.path.join(HERE, "_batches")

def main():
    with open(TPATH, "r", encoding="utf-8-sig") as f:
        data = json.load(f)
    untrans = [(k, v) for k, v in data.items() if not v]
    print(f"未翻译: {len(untrans)}")

    os.makedirs(BATCH_DIR, exist_ok=True)
    # 每批 200 条
    batch_size = 200
    n_batches = (len(untrans) + batch_size - 1) // batch_size
    for i in range(n_batches):
        start = i * batch_size
        end = min(start + batch_size, len(untrans))
        batch = {k: "" for k, v in untrans[start:end]}
        fname = f"batch_{i+1:02d}.json"
        with open(os.path.join(BATCH_DIR, fname), "w", encoding="utf-8") as f:
            json.dump(batch, f, ensure_ascii=False, indent=2)
    print(f"已导出 {n_batches} 个批次到 {BATCH_DIR}/")
    print(f"每个批次 {batch_size} 条")

if __name__ == "__main__":
    main()
