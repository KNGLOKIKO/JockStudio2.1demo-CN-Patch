# -*- coding: utf-8 -*-
"""
Jock Studio 汉化补丁 - 文本写回工具
=====================================
读取 translations.json（{ 原文: 中文翻译 }），把非空翻译写回游戏 bundle：
  - 对话：textMap.idToText.values[i]
  - UI   ：TMP m_text / m_Text

特性：
  - 首次修改某个 bundle 前自动备份到 backup/ （可重复运行，不会覆盖备份）
  - 只重写确实被改动的 bundle
  - 支持 --dry-run 预览
  - 支持 --restore 一键还原（从 backup/ 恢复）
"""
import os
import sys
import json
import shutil
import argparse

import UnityPy

# ---------- 路径 ----------
HERE = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.dirname(HERE)
BUNDLE_DIR = os.path.join(GAME_ROOT, "JockStudio_Data", "StreamingAssets", "aa", "StandaloneWindows64")
BACKUP_DIR = os.path.join(HERE, "backup", "StandaloneWindows64")
TRANS_FILE = os.path.join(HERE, "translations.json")


def load_translations():
    if not os.path.exists(TRANS_FILE):
        print(f"[!] 找不到 {TRANS_FILE}，请先运行 extract.py")
        sys.exit(1)
    with open(TRANS_FILE, "r", encoding="utf-8-sig") as f:
        raw = json.load(f)
    # 只保留有非空翻译的条目
    trans = {k: v for k, v in raw.items() if isinstance(v, str) and v.strip()}
    print(f"[*] 已加载翻译：{len(trans)} / {len(raw)} 条（仅统计已填写中文的）")
    return trans


def backup_bundle(fn):
    src = os.path.join(BUNDLE_DIR, fn)
    dst = os.path.join(BACKUP_DIR, fn)
    if not os.path.exists(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
        return True  # 新建备份
    return False  # 已有备份


def patch_bundle(fn, trans):
    """对一个 bundle 应用翻译，返回 (改动条数, 是否已写回)。"""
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

        # --- 对话 ---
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

        # --- UI ---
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
        backup_bundle(fn)  # 写回前确保有备份
        # 用每个 bundle 独立的临时目录避免文件锁定
        tmp_dir = os.path.join(HERE, "_tmp_out")
        os.makedirs(tmp_dir, exist_ok=True)
        tmp_file = os.path.join(tmp_dir, fn)
        # 清理可能残留的同名文件
        if os.path.exists(tmp_file):
            try:
                os.remove(tmp_file)
            except PermissionError:
                # 文件被锁定，跳过此 bundle
                return changed, False
        env.save(pack="lz4", out_path=tmp_dir)
        if not os.path.exists(tmp_file):
            print(f"  [!] {fn}: 保存后文件名不匹配，跳过")
            return changed, False
        # 验证保存的文件能否被 UnityPy 重新加载
        try:
            with open(tmp_file, "rb") as f:
                saved_data = f.read()
            env2 = UnityPy.load(saved_data)
            _ = len(env2.objects)  # 触发实际解析
        except Exception as e:
            print(f"  [!] {fn}: 保存后验证失败: {e}，跳过")
            try:
                os.remove(tmp_file)
            except Exception:
                pass
            return changed, False
        # 原子写入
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
            # os.replace 失败，用 shutil.copy2 作为 fallback
            try:
                shutil.copy2(tmp_path, path)
                os.remove(tmp_path)
            except Exception as e:
                print(f"  [!] {fn}: 写入失败: {e}")
                if os.path.exists(tmp_path):
                    try:
                        os.remove(tmp_path)
                    except Exception:
                        pass
                return changed, False
    return changed, dirty


def cmd_patch(trans, dry_run=False):
    files = sorted(f for f in os.listdir(BUNDLE_DIR) if f.endswith(".bundle"))
    print(f"[*] {'预览' if dry_run else '写回'}模式，扫描 {len(files)} 个 bundle ...")
    total_changed = 0
    written = 0
    for i, fn in enumerate(files):
        # dry_run 也走 patch_bundle 但不写回？为简单起见 dry_run 仍调用，只是跳过保存
        # 这里直接调用 patch_bundle（写回）。dry_run 用单独逻辑。
        if dry_run:
            n, _ = dry_run_bundle(fn, trans)
            if n:
                print(f"  [预览] {fn}: 将改动 {n} 条")
            total_changed += n
        else:
            try:
                n, wrote = patch_bundle(fn, trans)
            except Exception as e:
                print(f"  [!] {fn} 出错: {e}")
                continue
            if wrote:
                written += 1
                total_changed += n
                print(f"  [写回] {fn}: {n} 条")
        if (i + 1) % 1000 == 0:
            print(f"  ... {i+1}/{len(files)}")
    print(f"\n[+] 完成。改动 {total_changed} 条文本，写回 {written} 个 bundle。")
    if not dry_run:
        print(f"    备份目录: {BACKUP_DIR}")
        print(f"    还原命令: python apply_patch.py --restore")


def dry_run_bundle(fn, trans):
    path = os.path.join(BUNDLE_DIR, fn)
    env = UnityPy.load(path)
    changed = 0
    for obj in env.objects:
        if obj.type.name != "MonoBehaviour":
            continue
        try:
            tree = obj.read_typetree()
        except Exception:
            continue
        if not isinstance(tree, dict):
            continue
        tm = tree.get("textMap")
        if isinstance(tm, dict):
            idt = tm.get("idToText")
            if isinstance(idt, dict) and isinstance(idt.get("values"), list):
                for v in idt["values"]:
                    if isinstance(v, str) and v in trans and trans[v] != v:
                        changed += 1
        for fld in ("m_text", "m_Text"):
            v = tree.get(fld)
            if isinstance(v, str) and v in trans and trans[v] != v:
                changed += 1
    return changed, False


def cmd_restore():
    if not os.path.isdir(BACKUP_DIR):
        print(f"[!] 没有备份目录: {BACKUP_DIR}，无法还原。")
        return
    files = [f for f in os.listdir(BACKUP_DIR) if f.endswith(".bundle")]
    print(f"[*] 从备份还原 {len(files)} 个 bundle ...")
    n = 0
    for fn in files:
        src = os.path.join(BACKUP_DIR, fn)
        dst = os.path.join(BUNDLE_DIR, fn)
        shutil.copy2(src, dst)
        n += 1
    print(f"[+] 已还原 {n} 个 bundle。")


def main():
    ap = argparse.ArgumentParser(description="Jock Studio 汉化补丁写回工具")
    ap.add_argument("--dry-run", action="store_true", help="只预览不写回")
    ap.add_argument("--restore", action="store_true", help="从备份还原原始 bundle")
    args = ap.parse_args()

    if args.restore:
        cmd_restore()
        return

    trans = load_translations()
    if not trans:
        print("[!] translations.json 里没有任何已填写的翻译，无事可做。")
        print("    请编辑 translations.json，把需要翻译的条目后面的 \"\" 填上中文。")
        return
    cmd_patch(trans, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
