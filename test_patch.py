# -*- coding: utf-8 -*-
"""test_patch.py — 测试单个 bundle 修改是否正常。
只修改一个 bundle，验证保存后的文件能否被 UnityPy 重新加载。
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

# 选一个小 bundle 测试 (f85864557ed5140c5eb204009bdcc42e.bundle - 13 条文本)
TEST_BUNDLE = "f85864557ed5140c5eb204009bdcc42e.bundle"

def main():
    # 加载翻译
    with open(TRANS_FILE, "r", encoding="utf-8-sig") as f:
        raw = json.load(f)
    trans = {k: v for k, v in raw.items() if isinstance(v, str) and v.strip()}
    print(f"[*] 翻译条目: {len(trans)}")

    src_path = os.path.join(BUNDLE_DIR, TEST_BUNDLE)
    bak_path = os.path.join(BACKUP_DIR, TEST_BUNDLE)

    # 确保有备份
    if not os.path.exists(bak_path):
        print(f"[!] 备份不存在: {bak_path}")
        return

    # 先从备份还原（确保是干净状态）
    shutil.copy2(bak_path, src_path)
    orig_size = os.path.getsize(src_path)
    print(f"[*] 原始大小: {orig_size} 字节")

    # 读取并修改
    env = UnityPy.load(src_path)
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

    print(f"[*] 修改了 {changed} 条文本")

    # 保存
    tmp_dir = os.path.join(HERE, "_tmp_test")
    if os.path.exists(tmp_dir):
        shutil.rmtree(tmp_dir)
    os.makedirs(tmp_dir)

    # 方法1: env.save
    print("[*] 尝试保存...")
    env.save(pack="lz4", out_path=tmp_dir)

    # 查看输出
    saved_files = os.listdir(tmp_dir)
    print(f"[*] 保存的文件: {saved_files}")

    if not saved_files:
        print("[!] 没有保存任何文件！")
        return

    # 检查保存的文件
    for fn in saved_files:
        saved_path = os.path.join(tmp_dir, fn)
        saved_size = os.path.getsize(saved_path)
        print(f"[*] 保存文件: {fn}, 大小: {saved_size} 字节")

        # 尝试重新加载
        try:
            env2 = UnityPy.load(saved_path)
            obj_count = len(env2.objects)
            print(f"[+] 重新加载成功，对象数: {obj_count}")

            # 验证文本是否真的写入了
            for obj in env2.objects:
                if obj.type.name != "MonoBehaviour":
                    continue
                try:
                    tree2 = obj.read_typetree()
                except Exception:
                    continue
                if not isinstance(tree2, dict):
                    continue
                for fld in ("m_text", "m_Text"):
                    v = tree2.get(fld)
                    if isinstance(v, str) and any(c >= '\u4e00' for c in v):
                        print(f"[+] 验证成功: {fld} = {v[:50]}")
        except Exception as e:
            print(f"[!] 重新加载失败: {e}")

    # 替换原文件
    if TEST_BUNDLE in saved_files:
        shutil.copy2(os.path.join(tmp_dir, TEST_BUNDLE), src_path)
        new_size = os.path.getsize(src_path)
        print(f"[*] 已替换原文件，新大小: {new_size} 字节")
    else:
        print(f"[!] 保存的文件名不匹配！期望: {TEST_BUNDLE}, 实际: {saved_files}")

if __name__ == "__main__":
    main()
