# -*- coding: utf-8 -*-
"""check_format.py — 查看 bundle 的原始字节格式。"""
import os
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.dirname(HERE)
BUNDLE_DIR = os.path.join(GAME_ROOT, "JockStudio_Data", "StreamingAssets", "aa", "StandaloneWindows64")
BACKUP_DIR = os.path.join(HERE, "backup", "StandaloneWindows64")

TEST_BUNDLE = "f85864557ed5140c5eb204009bdcc42e.bundle"

def hex_dump(data, n=64):
    """前 n 字节的 hex dump。"""
    result = []
    for i in range(0, min(n, len(data)), 16):
        chunk = data[i:i+16]
        hex_part = " ".join(f"{b:02x}" for b in chunk)
        ascii_part = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
        result.append(f"  {i:04x}: {hex_part:<48s} {ascii_part}")
    return "\n".join(result)

def main():
    orig_path = os.path.join(BACKUP_DIR, TEST_BUNDLE)
    curr_path = os.path.join(BUNDLE_DIR, TEST_BUNDLE)

    with open(orig_path, "rb") as f:
        orig_data = f.read()
    with open(curr_path, "rb") as f:
        curr_data = f.read()

    print(f"=== 原始 bundle ({len(orig_data)} 字节) ===")
    print(hex_dump(orig_data, 80))
    print(f"\n前 20 字节 ASCII: {orig_data[:20]}")

    print(f"\n=== 修改后 bundle ({len(curr_data)} 字节) ===")
    print(hex_dump(curr_data, 80))
    print(f"\n前 20 字节 ASCII: {curr_data[:20]}")

    # 检查是否是 UnityFS
    if orig_data[:7] == b"UnityFS":
        print(f"\n[+] 原始: UnityFS 格式, version={struct.unpack('>I', orig_data[7:11])[0]}")
        # null-terminated player_version
        pos = 11
        pv_end = orig_data.index(b"\x00", pos)
        print(f"  player_version: {orig_data[pos:pv_end]}")
        pos = pv_end + 1
        ev_end = orig_data.index(b"\x00", pos)
        print(f"  engine_version: {orig_data[pos:ev_end]}")
        pos = ev_end + 1
        size = struct.unpack(">Q", orig_data[pos:pos+8])[0]
        print(f"  size: {size}")
        pos += 8
        # version 7+ has header_size
        ver = struct.unpack(">I", orig_data[7:11])[0]
        if ver >= 7:
            header_size = struct.unpack(">I", orig_data[pos:pos+4])[0]
            print(f"  header_size: {header_size}")
            pos += 4
        flags = struct.unpack(">I", orig_data[pos:pos+4])[0]
        print(f"  flags: 0x{flags:08x}")
        print(f"  compression: {flags & 0x3f}")
        comp_names = {0: "none", 1: "lzma", 2: "lz4", 3: "lz4hc"}
        print(f"  compression_name: {comp_names.get(flags & 0x3f, 'unknown')}")

    if curr_data[:7] == b"UnityFS":
        print(f"\n[+] 修改后: UnityFS 格式, version={struct.unpack('>I', curr_data[7:11])[0]}")
        pos = 11
        pv_end = curr_data.index(b"\x00", pos)
        print(f"  player_version: {curr_data[pos:pv_end]}")
        pos = pv_end + 1
        ev_end = curr_data.index(b"\x00", pos)
        print(f"  engine_version: {curr_data[pos:ev_end]}")
        pos = ev_end + 1
        size = struct.unpack(">Q", curr_data[pos:pos+8])[0]
        print(f"  size: {size}")
        pos += 8
        ver = struct.unpack(">I", curr_data[7:11])[0]
        if ver >= 7:
            header_size = struct.unpack(">I", curr_data[pos:pos+4])[0]
            print(f"  header_size: {header_size}")
            pos += 4
        flags = struct.unpack(">I", curr_data[pos:pos+4])[0]
        print(f"  flags: 0x{flags:08x}")
        print(f"  compression: {flags & 0x3f}")
        comp_names = {0: "none", 1: "lzma", 2: "lz4", 3: "lz4hc"}
        print(f"  compression_name: {comp_names.get(flags & 0x3f, 'unknown')}")

    # 检查多个 bundle
    print("\n=== 检查多个原始 bundle 的格式 ===")
    files = sorted(f for f in os.listdir(BACKUP_DIR) if f.endswith(".bundle"))[:10]
    for fn in files:
        with open(os.path.join(BACKUP_DIR, fn), "rb") as f:
            data = f.read(50)
        if data[:7] == b"UnityFS":
            ver = struct.unpack(">I", data[7:11])[0]
            # 找 flags
            pos = 11
            pv_end = data.index(b"\x00", pos)
            pos = pv_end + 1
            ev_end = data.index(b"\x00", pos)
            pos = ev_end + 1
            pos += 8  # size
            if ver >= 7:
                pos += 4  # header_size
            flags = struct.unpack(">I", data[pos:pos+4])[0]
            comp = flags & 0x3f
            print(f"  {fn}: ver={ver}, comp={comp}({comp_names.get(comp,'?')}), flags=0x{flags:08x}")
        else:
            print(f"  {fn}: 非UnityFS格式, 前8字节={data[:8]}")

if __name__ == "__main__":
    main()
