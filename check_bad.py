# -*- coding: utf-8 -*-
"""check_bad.py — 检查出错的 bundle。"""
import os
import UnityPy

HERE = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.dirname(HERE)
BUNDLE_DIR = os.path.join(GAME_ROOT, "JockStudio_Data", "StreamingAssets", "aa", "StandaloneWindows64")

bad = "0893be57ec1e2b824dd64e78e262ffda.bundle"
path = os.path.join(BUNDLE_DIR, bad)
print(f"[*] 检查: {bad}")
print(f"[*] 存在: {os.path.exists(path)}")
if os.path.exists(path):
    print(f"[*] 大小: {os.path.getsize(path)} 字节")
    try:
        env = UnityPy.load(path)
        print(f"[*] 对象数: {len(env.objects)}")
        for obj in env.objects:
            print(f"  - type: {obj.type.name}, path_id: {obj.path_id}")
    except Exception as e:
        print(f"[!] 加载失败: {e}")
