# -*- coding: utf-8 -*-
"""check_header.py — 比较原始 bundle 和 UnityPy 保存后的 bundle 头部。"""
import os
import struct
import UnityPy

HERE = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.dirname(HERE)
BUNDLE_DIR = os.path.join(GAME_ROOT, "JockStudio_Data", "StreamingAssets", "aa", "StandaloneWindows64")
BACKUP_DIR = os.path.join(HERE, "backup", "StandaloneWindows64")

TEST_BUNDLE = "f85864557ed5140c5eb204009bdcc42e.bundle"

def read_bundle_header(path):
    """读取 Unity bundle 头部信息。"""
    with open(path, "rb") as f:
        data = f.read(200)
    # UnityFS header
    if data[:7] != b"UnityFS\x00":
        return {"magic": data[:7], "error": "not UnityFS"}
    ver = struct.unpack(">I", data[7:11])[0]
    # version 6+: player_version (null-terminated), engine_version (null-terminated)
    pos = 11
    # player_version
    pv_end = data.index(b"\x00", pos)
    player_ver = data[pos:pv_end].decode("ascii", errors="replace")
    pos = pv_end + 1
    # engine_version
    ev_end = data.index(b"\x00", pos)
    engine_ver = data[pos:ev_end].decode("ascii", errors="replace")
    pos = ev_end + 1
    # size
    size = struct.unpack(">Q", data[pos:pos+8])[0]
    pos += 8
    # compressed_blocks_info_size
    if ver >= 7:
        header_size = struct.unpack(">I", data[pos:pos+4])[0]
        pos += 4
    else:
        header_size = 0
    # flags
    flags = struct.unpack(">I", data[pos:pos+4])[0]
    return {
        "magic": "UnityFS",
        "version": ver,
        "player_version": player_ver,
        "engine_version": engine_ver,
        "size": size,
        "header_size": header_size,
        "flags": flags,
        "flags_hex": f"0x{flags:08x}",
        "compression": (flags & 0x3f),
        "compression_name": ["none", "lzma", "lz4", "lz4hc"][min(flags & 0x3f, 3)],
        "blocks_info_at_end": bool(flags & 0x80),
        "old_web_plugin_compat": bool(flags & 0x100),
        "block_info_need_padding_at_start": bool(flags & 0x200),
    }

def main():
    orig_path = os.path.join(BACKUP_DIR, TEST_BUNDLE)
    curr_path = os.path.join(BUNDLE_DIR, TEST_BUNDLE)

    print("=== 原始 bundle ===")
    h1 = read_bundle_header(orig_path)
    for k, v in h1.items():
        print(f"  {k}: {v}")
    print(f"  file_size: {os.path.getsize(orig_path)}")

    print("\n=== 当前 (已修改) bundle ===")
    h2 = read_bundle_header(curr_path)
    for k, v in h2.items():
        print(f"  {k}: {v}")
    print(f"  file_size: {os.path.getsize(curr_path)}")

    print("\n=== 差异 ===")
    for k in h1:
        if h1.get(k) != h2.get(k):
            print(f"  {k}: {h1.get(k)} -> {h2.get(k)}")

    # 检查更多 bundle 的压缩格式
    print("\n=== 检查多个 bundle 的压缩格式 ===")
    import random
    files = sorted(f for f in os.listdir(BACKUP_DIR) if f.endswith(".bundle"))
    sample = random.sample(files, min(10, len(files)))
    for fn in sample:
        h = read_bundle_header(os.path.join(BACKUP_DIR, fn))
        print(f"  {fn}: ver={h.get('version')}, comp={h.get('compression_name')}, flags={h.get('flags_hex')}")

if __name__ == "__main__":
    main()
