# -*- coding: utf-8 -*-
"""apply_half.py — 只修改指定索引范围的 bundle。
用法: python apply_half.py <start_idx> <end_idx>
索引基于 _modified_list.json 中的顺序。
"""
import os
import sys
import json
import shutil
import UnityPy

HERE = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.dirname(HERE)
BUNDLE_DIR = os.path.join(GAME_ROOT, "JockStudio_Data", "StreamingAssets", "aa", "StandaloneWindows64")
TRANS_FILE = os.path.join(HERE, "translations.json")

def main():
    if len(sys.argv) < 3:
        print("用法: python apply_half.py <start_idx> <end_idx>")
        return
    start = int(sys.argv[1])
    end = int(sys.argv[2])

    with open(TRANS_FILE, "r", encoding="utf-8-sig") as f:
        raw = json.load(f)
    trans = {k: v for k, v in raw.items() if isinstance(v, str) and v.strip()}

    with open(os.path.join(HERE, "_modified_list.json"), "r", encoding="utf-8") as f:
        mod_list = json.load(f)

    target = mod_list[start:end]
    print(f"[*] 翻译条目: {len(trans)}")
    print(f"[*] 处理范围: [{start}, {end}), 共 {len(target)} 个 bundle")

    total_changed = 0
    total_written = 0

    for item in target:
        fn = item["fn"]
        path = os.path.join(BUNDLE_DIR, fn)
        env = UnityPy.load(path)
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
            obj_changed = 0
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
                                obj_changed += 1
            for fld in ("m_text", "m_Text"):
                v = tree.get(fld)
                if isinstance(v, str) and v in trans:
                    new = trans[v]
                    if new != v:
                        tree[fld] = new
                        obj_changed += 1
            if obj_changed > 0:
                try:
                    obj.save_typetree(tree)
                    changed += obj_changed
                    dirty = True
                except Exception:
                    pass

        if not dirty:
            continue

        tmp_dir = os.path.join(HERE, "_tmp_out")
        os.makedirs(tmp_dir, exist_ok=True)
        tmp_file = os.path.join(tmp_dir, fn)
        if os.path.exists(tmp_file):
            try:
                os.remove(tmp_file)
            except PermissionError:
                continue
        env.save(pack="lz4", out_path=tmp_dir)
        if not os.path.exists(tmp_file):
            continue
        try:
            with open(tmp_file, "rb") as f:
                saved_data = f.read()
            env2 = UnityPy.load(saved_data)
            _ = len(env2.objects)
        except Exception as e:
            print(f"  [!] {fn}: 验证失败: {e}")
            try:
                os.remove(tmp_file)
            except Exception:
                pass
            continue
        tmp_path = path + ".tmp"
        with open(tmp_path, "wb") as f:
            f.write(saved_data)
        try:
            os.remove(tmp_file)
        except Exception:
            pass
        try:
            os.replace(tmp_path, path)
        except PermissionError:
            try:
                shutil.copy2(tmp_path, path)
                os.remove(tmp_path)
            except Exception:
                pass
        total_written += 1
        total_changed += changed

    print(f"\n[*] 完成: 修改了 {total_changed} 条文本，写入了 {total_written} 个 bundle")
    print(f"[*] 请启动游戏测试。")

if __name__ == "__main__":
    main()
