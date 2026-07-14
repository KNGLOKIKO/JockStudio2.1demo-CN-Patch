# -*- coding: utf-8 -*-
"""验证文本补丁和字体补丁是否都正确应用。"""
import os, json
import UnityPy

HERE = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.dirname(HERE)
BUNDLE_DIR = os.path.join(GAME_ROOT, "JockStudio_Data", "StreamingAssets", "aa", "StandaloneWindows64")

# 检查几个已知的文本补丁 bundle
TEXT_BUNDLES = [
    "f85864557ed5140c5eb204009bdcc42e.bundle",  # 5 条文本
    "fff5c970217c010267b1f597c03676bd.bundle",  # 2 条文本
]

# 检查几个已知的字体补丁 bundle
FONT_BUNDLES = [
    "7bb9e9191e26c01ac11c3c8451c2450c.bundle",  # Heavitas
    "6821f43f798dc599598bc5e6d28fcc89.bundle",  # LTYPEB
]

def check_bundle(path, label):
    fn = os.path.basename(path)
    print(f"\n=== {label}: {fn} ===")
    try:
        env = UnityPy.load(path)
    except Exception as e:
        print(f"  [error] {e}")
        return
    for obj in env.objects:
        if obj.type.name == "Font":
            try:
                d = obj.read()
                fd = getattr(d, "m_FontData", None)
                fl = len(fd) if isinstance(fd, (bytes, bytearray, list)) else 0
                name = getattr(d, "m_Name", "?")
                print(f"  [Font] {name}: m_FontData = {fl} bytes")
            except Exception as e:
                print(f"  [Font error] {e}")
        elif obj.type.name == "MonoBehaviour":
            try:
                tree = obj.read_typetree()
                if not isinstance(tree, dict):
                    continue
                # 检查 TMP m_text / m_Text
                for key in ("m_text", "m_Text"):
                    val = tree.get(key)
                    if isinstance(val, str) and any(ord(c) > 0x4E00 for c in val):
                        print(f"  [TMP text] {key} = {val[:80]}")
                # 检查 Naninovel textMap
                tm = tree.get("textMap")
                if isinstance(tm, dict):
                    vals = tm.get("idToText", {}).get("values", [])
                    cn_vals = [v for v in vals if isinstance(v, str) and any(ord(c) > 0x4E00 for c in v)]
                    if cn_vals:
                        print(f"  [Nani textMap] {len(cn_vals)} 条含中文，例: {cn_vals[0][:80]}")
            except Exception:
                pass

for b in TEXT_BUNDLES:
    p = os.path.join(BUNDLE_DIR, b)
    if os.path.exists(p):
        check_bundle(p, "文本补丁验证")
    else:
        print(f"[skip] {b} 不存在")

for b in FONT_BUNDLES:
    p = os.path.join(BUNDLE_DIR, b)
    if os.path.exists(p):
        check_bundle(p, "字体补丁验证")
    else:
        print(f"[skip] {b} 不存在")

# 检查 data.unity3d 的 Font
DATA_UNITY = os.path.join(GAME_ROOT, "JockStudio_Data", "data.unity3d")
if os.path.exists(DATA_UNITY):
    print(f"\n=== data.unity3d 字体验证 ===")
    try:
        env = UnityPy.load(DATA_UNITY)
        for obj in env.objects:
            if obj.type.name == "Font":
                try:
                    d = obj.read()
                    fd = getattr(d, "m_FontData", None)
                    fl = len(fd) if isinstance(fd, (bytes, bytearray, list)) else 0
                    name = getattr(d, "m_Name", "?")
                    print(f"  [Font] {name}: m_FontData = {fl} bytes")
                except Exception as e:
                    print(f"  [Font error] {e}")
    except Exception as e:
        print(f"  [error] {e}")
