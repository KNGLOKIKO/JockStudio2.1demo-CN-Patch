# -*- coding: utf-8 -*-
"""test_few.py — 只修改少数几个 bundle，让用户测试游戏能否启动。"""
import os
import json
import shutil
import UnityPy

HERE = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.dirname(HERE)
BUNDLE_DIR = os.path.join(GAME_ROOT, "JockStudio_Data", "StreamingAssets", "aa", "StandaloneWindows64")
BACKUP_DIR = os.path.join(HERE, "backup", "StandaloneWindows64")
TRANS_FILE = os.path.join(HERE, "translations.json")

# 只修改 UI 相关的 bundle（主菜单等）
TEST_BUNDLES = [
    "f85864557ed5140c5eb204009bdcc42e.bundle",  # UI 文本（退出游戏等）
]

def main():
    with open(TRANS_FILE, "r", encoding="utf-8-sig") as f:
        raw = json.load(f)
    trans = {k: v for k, v in raw.items() if isinstance(v, str) and v.strip()}
    print(f"[*] 翻译条目: {len(trans)}")

    for fn in TEST_BUNDLES:
        src = os.path.join(BUNDLE_DIR, fn)
        bak = os.path.join(BACKUP_DIR, fn)

        # 从备份还原
        shutil.copy2(bak, src)
        print(f"[*] 已还原: {fn} ({os.path.getsize(src)} 字节)")

        # 修改
        env = UnityPy.load(src)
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

        if changed == 0:
            print(f"  无需修改")
            continue

        # 保存
        tmp_dir = os.path.join(HERE, "_tmp_test")
        if os.path.exists(tmp_dir):
            shutil.rmtree(tmp_dir)
        os.makedirs(tmp_dir)
        env.save(pack="lz4", out_path=tmp_dir)

        tmp_file = os.path.join(tmp_dir, fn)
        if not os.path.exists(tmp_file):
            print(f"  [!] 保存失败：文件名不匹配")
            print(f"  保存的文件: {os.listdir(tmp_dir)}")
            continue

        # 验证
        try:
            env2 = UnityPy.load(tmp_file)
            print(f"  [+] 验证成功，对象数: {len(env2.objects)}")
        except Exception as e:
            print(f"  [!] 验证失败: {e}")
            continue

        # 替换
        shutil.copy2(tmp_file, src)
        print(f"  [+] 已修改 {changed} 条文本，新大小: {os.path.getsize(src)} 字节")

    print("\n[*] 测试完成。请启动游戏检查是否能正常显示主菜单。")

if __name__ == "__main__":
    main()
