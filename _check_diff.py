# -*- coding: utf-8 -*-
"""检查 backup 和 game 目录中 bundle 文件是否一致。"""
import os
import hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
bd = os.path.join(HERE, "backup", "StandaloneWindows64")
gd = os.path.join(HERE, "..", "JockStudio_Data", "StreamingAssets", "aa", "StandaloneWindows64")
gd = os.path.normpath(gd)

same = 0
diff = 0
diff_files = []

for f in os.listdir(bd):
    if not f.endswith(".bundle"):
        continue
    src = os.path.join(bd, f)
    dst = os.path.join(gd, f)
    if not os.path.exists(dst):
        continue
    h1 = hashlib.md5(open(src, "rb").read()).hexdigest()
    h2 = hashlib.md5(open(dst, "rb").read()).hexdigest()
    if h1 == h2:
        same += 1
    else:
        diff += 1
        diff_files.append(f)

print(f"same={same}, diff={diff}")
if diff_files:
    print(f"\n差异文件 (前 10):")
    for f in diff_files[:10]:
        print(f"  {f}")
