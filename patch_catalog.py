# -*- coding: utf-8 -*-
"""patch_catalog.py — 修改 catalog.bin，将所有 bundle 的 hash 和 CRC 设为 0，禁用校验。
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

import re
import struct
import hashlib
import shutil
import argparse

HERE = os.path.dirname(os.path.abspath(__file__))

def get_game_root():
    """获取游戏路径，支持 --game 参数和环境变量。"""
    # 命令行参数
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--game", default=None)
    args, _ = parser.parse_known_args()
    if args.game:
        return args.game
    # 环境变量
    env = os.environ.get("JOCK_GAME_PATH")
    if env:
        return env
    # 默认: 补丁目录的父目录
    return os.path.dirname(HERE)

GAME_ROOT = get_game_root()
CATALOG_DIR = os.path.join(GAME_ROOT, "JockStudio_Data", "StreamingAssets", "aa")
CATALOG_BIN = os.path.join(CATALOG_DIR, "catalog.bin")
CATALOG_HASH = os.path.join(CATALOG_DIR, "catalog.hash")
BACKUP_DIR = os.path.join(HERE, "backup", "catalog")

def main():
    # 备份 catalog
    os.makedirs(BACKUP_DIR, exist_ok=True)
    cat_bak = os.path.join(BACKUP_DIR, "catalog.bin")
    hash_bak = os.path.join(BACKUP_DIR, "catalog.hash")
    if not os.path.exists(cat_bak):
        shutil.copy2(CATALOG_BIN, cat_bak)
        shutil.copy2(CATALOG_HASH, hash_bak)
        print("[*] 已备份 catalog.bin 和 catalog.hash")
    else:
        # 从备份还原
        shutil.copy2(cat_bak, CATALOG_BIN)
        shutil.copy2(hash_bak, CATALOG_HASH)
        print("[*] 已从备份还原 catalog")

    # 读取 catalog
    with open(CATALOG_BIN, "rb") as f:
        data = bytearray(f.read())
    print(f"[*] catalog.bin 大小: {len(data)} 字节")

    # 方法: 找到所有 bundle 名 (hash格式的文件名.bundle) 并在其附近找到 hash 字符串和 CRC
    # bundle 名格式: 32位hex.bundle
    # 在 bundle 路径之后, 有 16字节GUID, 4字节长度(0x20), 32字节hash字符串
    # 然后是若干 4字节字段, 其中包含 CRC

    patched = 0
    # 匹配 pattern: GUID(16bytes) + 0x20000000 + 32-char hex hash + offsets + CRC
    # 用正则找到所有 16字节GUID + 0x20000000 的位置
    # GUID 是 bundle 名的前 16 字节的 hex 值, 例如 0afaee0aeb479c45abb7ff859a2842c1

    # 先找到所有 bundle 名
    bundle_pattern = re.compile(rb'([0-9a-f]{32})\.bundle')
    matches = list(bundle_pattern.finditer(data))
    print(f"[*] 找到 {len(matches)} 个 bundle 引用")

    for m in matches:
        bundle_name = m.group(1).decode()  # 32-char hex
        guid_bytes = bytes.fromhex(bundle_name)

        # 在 bundle 名之后查找 GUID + 0x20000000 + hash 模式
        search_start = m.end()
        # GUID 可能在路径字符串之后
        guid_pos = data.find(guid_bytes, search_start, search_start + 500)
        if guid_pos == -1:
            continue

        # GUID 之后应该是 0x20000000 (长度 = 32)
        len_pos = guid_pos + 16
        if len_pos + 4 > len(data):
            continue
        hash_len = struct.unpack_from("<I", data, len_pos)[0]
        if hash_len != 0x20:  # 32
            continue

        # hash 字符串位置
        hash_pos = len_pos + 4
        hash_end = hash_pos + 32
        if hash_end > len(data):
            continue

        old_hash = data[hash_pos:hash_end].decode('ascii', errors='replace')
        # 验证是 hex 字符串
        if not all(c in '0123456789abcdef' for c in old_hash):
            continue

        # CRC 位置: hash 字符串之后有若干 4 字节 offset 字段
        # 从 hex dump 分析: hash_str + offset + offset + CRC + size + ...
        # CRC 在 hash_str 之后第 8 字节 (跳过 2 个 4字节 offset)
        crc_pos = hash_end + 8  # 跳过 2 个 offset
        if crc_pos + 4 > len(data):
            continue
        old_crc = struct.unpack_from("<I", data, crc_pos)[0]

        # 将 hash 字符串设为全 0
        data[hash_pos:hash_end] = b'0' * 32
        # 将 CRC 设为 0
        struct.pack_into("<I", data, crc_pos, 0)

        patched += 1

    print(f"[*] 已修补 {patched} 个 bundle 的 hash 和 CRC")

    # 写回 catalog.bin
    with open(CATALOG_BIN, "wb") as f:
        f.write(data)

    # 更新 catalog.hash (MD5 of catalog.bin)
    new_hash = hashlib.md5(data).hexdigest()
    with open(CATALOG_HASH, "wb") as f:
        f.write(new_hash.encode('ascii'))
    print(f"[*] 已更新 catalog.hash: {new_hash}")
    print(f"[*] 完成! 请测试游戏。")

if __name__ == "__main__":
    main()
