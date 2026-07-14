# -*- coding: utf-8 -*-
"""batch_test.py — 分批应用补丁，找出导致黑屏的 bundle。
用法: python batch_test.py <start> <end>
  start, end: 要应用的 bundle 索引范围（在排好序的需要修改的 bundle 列表中）
"""
import os
import sys
import json
import shutil
import UnityPy

HERE = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.dirname(HERE)
BUNDLE_DIR = os.path.join(GAME_ROOT, "JockStudio_Data", "StreamingAssets", "aa", "StandaloneWindows64")
BACKUP_DIR = os.path.join(HERE, "backup", "StandaloneWindows64")
TRANS_FILE = os.path.join(HERE, "translations.json")

def main():
    if len(sys.argv) < 3:
        print("用法: python batch_test.py <start> <end>")
        return
    start = int(sys.argv[1])
    end = int(sys.argv[2])

    with open(TRANS_FILE, "r", encoding="utf-8-sig") as f:
        raw = json.load(f)
    trans = {k: v for k, v in raw.items() if isinstance(v, str) and v.strip()}
    print(f"[*] 翻译条目: {len(trans)}")

    # 找出所有需要修改的 bundle
    files = sorted(f for f in os.listdir(BUNDLE_DIR) if f.endswith(".bundle"))
    print(f"[*] 总 bundle 数: {len(files)}")

    # 只处理指定范围
    target_files = files[start:end]
    print(f"[*] 处理范围: [{start}, {end}), 共 {len(target_files)} 个 bundle")

    total_changed = 0
    total_written = 0
    for idx, fn in enumerate(target_files):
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

        if dirty:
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
