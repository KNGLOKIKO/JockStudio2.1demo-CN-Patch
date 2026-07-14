# -*- coding: utf-8 -*-
"""apply_exclude_big.py — 应用补丁但排除大 bundle。"""
import os
import json
import shutil
import UnityPy

HERE = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.dirname(HERE)
BUNDLE_DIR = os.path.join(GAME_ROOT, "JockStudio_Data", "StreamingAssets", "aa", "StandaloneWindows64")
BACKUP_DIR = os.path.join(HERE, "backup", "StandaloneWindows64")
TRANS_FILE = os.path.join(HERE, "translations.json")

# 排除的大 bundle（75MB+，可能包含纹理/音频）
EXCLUDE = {
    "1e2cbafc91135f75685f5867be5bdd3d.bundle",
    "6d75cc069c82a2a63918342bb74414ba.bundle",
    "76b1c1a7a36ac1b123948642d99bcf73.bundle",
    "910ed6d761c2d72cb54259ffad97d906.bundle",
    "ef83848627b1b9c93a73a43c41a42189.bundle",
}

def main():
    with open(TRANS_FILE, "r", encoding="utf-8-sig") as f:
        raw = json.load(f)
    trans = {k: v for k, v in raw.items() if isinstance(v, str) and v.strip()}
    print(f"[*] 翻译条目: {len(trans)}")
    print(f"[*] 排除 {len(EXCLUDE)} 个大 bundle")

    files = sorted(f for f in os.listdir(BUNDLE_DIR) if f.endswith(".bundle"))
    total_changed = 0
    total_written = 0

    for fn in files:
        if fn in EXCLUDE:
            continue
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
                except Exception as e:
                    print(f"  [!] {fn}: save_typetree 失败: {e}，跳过此对象")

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
    print(f"[*] 排除了 {len(EXCLUDE)} 个大 bundle")
    print(f"[*] 请启动游戏测试。")

if __name__ == "__main__":
    main()
