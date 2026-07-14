# -*- coding: utf-8 -*-
"""check_sizes.py — 检查所有需要修改的 bundle 保存后的大小差异。"""
import os
import json
import UnityPy

HERE = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.dirname(HERE)
BUNDLE_DIR = os.path.join(GAME_ROOT, "JockStudio_Data", "StreamingAssets", "aa", "StandaloneWindows64")
BACKUP_DIR = os.path.join(HERE, "backup", "StandaloneWindows64")
TRANS_FILE = os.path.join(HERE, "translations.json")

def main():
    with open(TRANS_FILE, "r", encoding="utf-8-sig") as f:
        raw = json.load(f)
    trans = {k: v for k, v in raw.items() if isinstance(v, str) and v.strip()}

    files = sorted(f for f in os.listdir(BACKUP_DIR) if f.endswith(".bundle"))
    print(f"[*] 检查 {len(files)} 个 bundle...")

    suspicious = []
    modified = []

    for idx, fn in enumerate(files):
        bak_path = os.path.join(BACKUP_DIR, fn)
        orig_size = os.path.getsize(bak_path)

        env = UnityPy.load(bak_path)
        changed = 0
        dirty = False

        for obj in env.objects:
            if obj.type.name != "MonoBehaviour":
                continue
            try:
                tree = obj.read_typetree()
            except Exception:
                continue
            if not isinstance(tree, dict):
                continue
            local_changed = False
            tm = tree.get("textMap")
            if isinstance(tm, dict):
                idt = tm.get("idToText")
                if isinstance(idt, dict) and isinstance(idt.get("values"), list):
                    vals = idt["values"]
                    for i, v in enumerate(vals):
                        if isinstance(v, str) and v in trans:
                            new = trans[v]
                            if new != v:
                                vals[i] = new
                                changed += 1
                                local_changed = True
            for fld in ("m_text", "m_Text"):
                v = tree.get(fld)
                if isinstance(v, str) and v in trans:
                    new = trans[v]
                    if new != v:
                        tree[fld] = new
                        changed += 1
                        local_changed = True
            if local_changed:
                obj.save_typetree(tree)
                dirty = True

        if not dirty:
            continue

        # 保存到内存
        tmp_dir = os.path.join(HERE, "_tmp_check")
        os.makedirs(tmp_dir, exist_ok=True)
        tmp_file = os.path.join(tmp_dir, fn)
        if os.path.exists(tmp_file):
            os.remove(tmp_file)
        env.save(pack="lz4", out_path=tmp_dir)

        if not os.path.exists(tmp_file):
            # 文件名不匹配
            saved_files = os.listdir(tmp_dir)
            if saved_files:
                tmp_file = os.path.join(tmp_dir, saved_files[0])
            else:
                continue

        new_size = os.path.getsize(tmp_file)
        os.remove(tmp_file)

        size_diff = new_size - orig_size
        size_ratio = new_size / orig_size if orig_size > 0 else 0

        modified.append((idx, fn, orig_size, new_size, size_diff, size_ratio, changed))

        # 标记可疑的 bundle
        # 1. 大小变化超过 50%
        # 2. 大小变化超过 100KB
        # 3. 新文件比原文件小（通常不应该）
        if abs(size_ratio - 1.0) > 0.5 or abs(size_diff) > 100000 or new_size < orig_size * 0.5:
            suspicious.append((idx, fn, orig_size, new_size, size_diff, size_ratio, changed))

    print(f"\n[*] 需要修改的 bundle: {len(modified)}")
    print(f"[*] 可疑的 bundle: {len(suspicious)}")

    if suspicious:
        print("\n=== 可疑的 bundle ===")
        for idx, fn, orig, new, diff, ratio, ch in suspicious:
            print(f"  [{idx}] {fn}: {orig} -> {new} (diff={diff}, ratio={ratio:.2f}, changed={ch})")

    # 也打印所有被修改的 bundle 的大小变化
    print(f"\n=== 所有被修改的 bundle (前 20) ===")
    for idx, fn, orig, new, diff, ratio, ch in modified[:20]:
        print(f"  [{idx}] {fn}: {orig} -> {new} (diff={diff}, ratio={ratio:.2f}, changed={ch})")

    # 保存需要修改的 bundle 列表
    with open(os.path.join(HERE, "_modified_list.json"), "w", encoding="utf-8") as f:
        json.dump([{"idx": idx, "fn": fn, "orig": orig, "new": new, "diff": diff, "changed": ch}
                   for idx, fn, orig, new, diff, ratio, ch in modified], f, ensure_ascii=False, indent=2)
    print(f"\n[*] 已保存列表到 _modified_list.json")

if __name__ == "__main__":
    main()
