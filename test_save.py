# -*- coding: utf-8 -*-
"""test_save.py — 测试不同的 UnityPy 保存方式，找到正确的压缩参数。"""
import os
import struct
import shutil
import UnityPy

HERE = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.dirname(HERE)
BUNDLE_DIR = os.path.join(GAME_ROOT, "JockStudio_Data", "StreamingAssets", "aa", "StandaloneWindows64")
BACKUP_DIR = os.path.join(HERE, "backup", "StandaloneWindows64")

TEST_BUNDLE = "f85864557ed5140c5eb204009bdcc42e.bundle"

def read_flags(path):
    """从 bundle 文件读取 flags 字段。"""
    with open(path, "rb") as f:
        data = f.read(100)
    # 找到 engine_version 后的 null terminator
    # "UnityFS\0" (8) + version (4) + player_version (\0) + engine_version (\0) + size (8) + comp_size (4) + uncomp_size (4) + flags (4)
    pos = 12  # after "UnityFS\0" + version
    # player_version
    pos = data.index(b"\x00", pos) + 1
    # engine_version
    pos = data.index(b"\x00", pos) + 1
    # size (8 bytes)
    pos += 8
    # compressed_blocks_info_size (4 bytes)
    comp_size = struct.unpack(">I", data[pos:pos+4])[0]
    pos += 4
    # uncompressed_blocks_info_size (4 bytes)
    uncomp_size = struct.unpack(">I", data[pos:pos+4])[0]
    pos += 4
    # flags (4 bytes)
    flags = struct.unpack(">I", data[pos:pos+4])[0]
    return {
        "flags": flags,
        "flags_hex": f"0x{flags:08x}",
        "compression": flags & 0x3f,
        "comp_blocks_info_size": comp_size,
        "uncomp_blocks_info_size": uncomp_size,
    }

def test_save(pack_type):
    """测试用指定的 pack 类型保存 bundle。"""
    bak_path = os.path.join(BACKUP_DIR, TEST_BUNDLE)
    tmp_dir = os.path.join(HERE, f"_tmp_{pack_type}")
    if os.path.exists(tmp_dir):
        shutil.rmtree(tmp_dir)
    os.makedirs(tmp_dir)

    # 从备份加载
    env = UnityPy.load(bak_path)

    # 修改一个文本
    for obj in env.objects:
        if obj.type.name != "MonoBehaviour":
            continue
        try:
            tree = obj.read_typetree()
        except Exception:
            continue
        if not isinstance(tree, dict):
            continue
        for fld in ("m_text", "m_Text"):
            v = tree.get(fld)
            if isinstance(v, str) and v == "Exit Game":
                tree[fld] = "退出游戏"
                obj.save_typetree(tree)
                break

    # 保存
    try:
        env.save(pack=pack_type, out_path=tmp_dir)
    except Exception as e:
        print(f"  [!] pack={pack_type} 保存失败: {e}")
        return

    saved_file = os.path.join(tmp_dir, TEST_BUNDLE)
    if not os.path.exists(saved_file):
        saved_files = os.listdir(tmp_dir)
        print(f"  [!] pack={pack_type} 文件名不匹配: {saved_files}")
        return

    info = read_flags(saved_file)
    file_size = os.path.getsize(saved_file)
    print(f"  pack={pack_type:10s}: flags={info['flags_hex']}, comp={info['compression']}, "
          f"comp_size={info['comp_blocks_info_size']}, uncomp_size={info['uncomp_blocks_info_size']}, "
          f"file_size={file_size}")

    # 验证能否重新加载
    try:
        env2 = UnityPy.load(saved_file)
        obj_count = len(env2.objects)
        print(f"    [+] 重新加载成功，对象数: {obj_count}")
    except Exception as e:
        print(f"    [!] 重新加载失败: {e}")

def main():
    bak_path = os.path.join(BACKUP_DIR, TEST_BUNDLE)
    orig_info = read_flags(bak_path)
    orig_size = os.path.getsize(bak_path)
    print(f"原始: flags={orig_info['flags_hex']}, comp={orig_info['compression']}, "
          f"comp_size={orig_info['comp_blocks_info_size']}, uncomp_size={orig_info['uncomp_blocks_info_size']}, "
          f"file_size={orig_size}")
    print()

    # 测试不同的 pack 类型
    for pack in ["none", "lz4", "lz4hc", "lzma"]:
        test_save(pack)
        print()

if __name__ == "__main__":
    main()
