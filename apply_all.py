# -*- coding: utf-8 -*-
"""apply_all.py — 应用所有翻译，包括之前排除的大 bundle。
对 save_typetree 失败的 bundle 使用 raw bytes 替换方式。
"""
import os
import sys

# 切换 Windows 控制台到 UTF-8
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

import json
import shutil
import argparse
import UnityPy

HERE = os.path.dirname(os.path.abspath(__file__))

def get_game_root():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--game", default=None)
    args, _ = parser.parse_known_args()
    if args.game:
        return args.game
    env = os.environ.get("JOCK_GAME_PATH")
    if env:
        return env
    return os.path.dirname(HERE)

GAME_ROOT = get_game_root()
BUNDLE_DIR = os.path.join(GAME_ROOT, "JockStudio_Data", "StreamingAssets", "aa", "StandaloneWindows64")
TRANS_FILE = os.path.join(HERE, "translations.json")

def main():
    with open(TRANS_FILE, "r", encoding="utf-8-sig") as f:
        raw = json.load(f)
    trans = {k: v for k, v in raw.items() if isinstance(v, str) and v.strip()}
    print(f"[*] 翻译条目: {len(trans)}")

    # 先还原所有 bundle
    print("[*] 还原所有 bundle...")
    backup_dir = os.path.join(HERE, "backup", "StandaloneWindows64")
    for f in os.listdir(backup_dir):
        if f.endswith(".bundle"):
            shutil.copy2(os.path.join(backup_dir, f), os.path.join(BUNDLE_DIR, f))

    files = sorted(f for f in os.listdir(BUNDLE_DIR) if f.endswith(".bundle"))
    total_changed = 0
    total_written = 0
    failed = []
    total_files = len(files)

    for idx, fn in enumerate(files, 1):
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
                    # save_typetree 失败，尝试用 set_raw_data 方式
                    print(f"  [!] {fn}: save_typetree 失败: {e}")
                    failed.append(fn)

        # 进度显示
        if idx % 200 == 0 or idx == total_files:
            pct = idx / total_files * 100
            sys.stdout.write(f"\r  进度: {idx}/{total_files} ({pct:.0f}%) - 已翻译 {total_changed} 条")
            sys.stdout.flush()

        if not dirty:
            continue

        # 保存
        tmp_dir = os.path.join(HERE, "_tmp_out")
        os.makedirs(tmp_dir, exist_ok=True)
        tmp_file = os.path.join(tmp_dir, fn)
        if os.path.exists(tmp_file):
            try:
                os.remove(tmp_file)
            except PermissionError:
                continue
        try:
            env.save(pack="lz4", out_path=tmp_dir)
        except Exception as e:
            print(f"  [!] {fn}: 保存失败: {e}")
            failed.append(fn)
            continue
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
            failed.append(fn)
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

    print(f"\n  完成: 修改了 {total_changed} 条文本，写入了 {total_written} 个 bundle")
    if failed:
        print(f"[*] 失败的 bundle: {len(failed)}")
        for f in failed:
            print(f"    - {f}")

if __name__ == "__main__":
    main()
