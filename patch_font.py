# -*- coding: utf-8 -*-
"""
patch_font.py — 为所有 Font 资源注入中文字体（CJK TTF）。

原理：
  - TMP_FontAsset 处于 Dynamic 模式（m_AtlasPopulationMode=1），
    运行时会从 m_SourceFontFile 指向的 Font 资源的 m_FontData（TTF 二进制）
    动态光栅化缺失的字符。
  - 将 m_FontData 替换为包含中文字形的 TTF，即可让 TMP 渲染中文。
  - 同时覆盖传统 Unity UI Text（直接从 m_FontData 读取字模）。

步骤：
  1. 从 translations.json 收集所有需要的字符
  2. 用 fonttools 对 simhei.ttf 做子集化（仅保留需要的字符）
  3. 遍历所有 bundle + data.unity3d，替换每个 Font 资源的 m_FontData
  4. 自动备份原始 bundle

用法：
  python patch_font.py                # 执行字体注入
  python patch_font.py --dry-run      # 仅预览，不修改文件
  python patch_font.py --restore      # 从备份恢复原始 bundle
  python patch_font.py --source C:\\path\\to\\font.ttf  # 指定其他源字体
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

import json
import shutil
import gc
import time
import argparse
from collections import Counter

import UnityPy

HERE = os.path.dirname(os.path.abspath(__file__))

def get_game_root():
    """获取游戏路径，支持 --game 参数和环境变量。"""
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--game", default=None)
    args, _ = parser.parse_known_args()
    if args.game:
        return args.game
    env = os.environ.get("JOCK_GAME_PATH")
    if env:
        return env
    return os.path.dirname(HERE)

GAME_ROOT = get_game_root()
BUNDLE_DIR = os.path.join(GAME_ROOT, "JockStudio_Data", "StreamingAssets", "aa", "StandaloneWindows64")
DATA_UNITY = os.path.join(GAME_ROOT, "JockStudio_Data", "data.unity3d")
# 与 apply_patch.py 使用相同的备份结构：backup/StandaloneWindows64/*.bundle
BACKUP_DIR = os.path.join(HERE, "backup", "StandaloneWindows64")
BACKUP_DIR_DATA = os.path.join(HERE, "backup")  # data.unity3d 的备份放在 backup/ 下
DEFAULT_SOURCE_FONT = r"C:\Windows\Fonts\simhei.ttf"
SUBSET_CACHE = os.path.join(HERE, "_subset_cjk.ttf")


# ---------------------------------------------------------------------------
# 1. 收集所需字符 + 子集化字体
# ---------------------------------------------------------------------------

def collect_chars(full_cjk=False):
    """
    收集所有需要渲染的字符码点（整数）。
    默认：ASCII + 常用中文标点 + translations.json 中出现的字符。
    full_cjk=True 时额外包含全部 CJK 统一表意文字（适合一次性全覆盖，但字体内存大）。
    返回 set[int]。
    """
    codepoints = set()
    # 基本 ASCII（空格到波浪号）
    codepoints.update(range(0x20, 0x7F))
    # 常用中文标点（CJK Symbols and Punctuation）
    codepoints.update(range(0x3000, 0x3040))
    # 全角 ASCII
    codepoints.update(range(0xFF00, 0xFFEF + 1))

    if full_cjk:
        # CJK 统一表意文字（基本区，覆盖几乎所有常用汉字）
        codepoints.update(range(0x4E00, 0x9FFF + 1))
        # CJK 扩展 A（较少用字）
        codepoints.update(range(0x3400, 0x4DBF + 1))
        print("[chars] full-cjk 模式：包含全部 CJK 统一表意文字")
    else:
        # 默认模式：仅包含 translations.json 中出现的字符
        # 这样字体文件会很小，随翻译进度增长
        print("[chars] 默认模式：仅包含 translations.json + 基本字符集")
        print("        （翻译更新后需重新运行 patch_font.py）")

    # 从 translations.json 收集
    tpath = os.path.join(HERE, "translations.json")
    if os.path.exists(tpath):
        with open(tpath, "r", encoding="utf-8-sig") as f:
            data = json.load(f)
        for src, dst in data.items():
            for ch in src:
                codepoints.add(ord(ch))
            if dst:
                for ch in dst:
                    codepoints.add(ord(ch))
        translated = sum(1 for v in data.values() if v)
        print(f"[chars] translations.json: {len(data)} 条，{translated} 条已翻译")
    else:
        print(f"[chars] 警告: translations.json 不存在，仅使用基本字符集")

    print(f"[chars] 目标码点集大小: {len(codepoints)}")
    return codepoints


def build_subset(source_font, chars, force=False):
    """用 fonttools 对 source_font 做子集化，返回 TTF 字节。结果会缓存到 _subset_cjk.ttf。"""
    if os.path.exists(SUBSET_CACHE) and not force:
        # 检查缓存是否比源字体新
        if os.path.getmtime(SUBSET_CACHE) > os.path.getmtime(source_font):
            print(f"[subset] 使用缓存: {SUBSET_CACHE}")
            with open(SUBSET_CACHE, "rb") as f:
                return f.read()

    from fontTools import subset

    print(f"[subset] 正在子集化 {source_font} ...")
    options = subset.Options()
    options.flavor = "ttf"          # 输出 TTF（不是 woff/woff2）
    options.layout_features = "*"   # 保留 GSUB/GPOS
    options.name_IDs = "*"          # 保留 name 表
    options.notdef_outline = True   # 保留 .notdef
    options.recalc_bounds = True
    options.recalc_timestamp = False
    options.drop_tables = ["DSIG", "meta", "VDMX", "gasp", "hdmx", "LTSH", "PCLT"]
    # SDF 渲染不需要 hinting，丢弃可大幅减小字体体积
    options.hinting = False
    options.desubroutinize = True

    font = subset.load_font(source_font, options)
    # cmap 子集：仅保留需要的字符
    subsetter = subset.Subsetter(options=options)
    subsetter.populate(unicodes=chars)
    subsetter.subset(font)

    buf = bytes()
    from io import BytesIO
    bio = BytesIO()
    font.save(bio)
    buf = bio.getvalue()
    print(f"[subset] 子集化完成: {len(buf)} 字节 ({len(buf)/1024:.0f} KB)")

    # 缓存
    with open(SUBSET_CACHE, "wb") as f:
        f.write(buf)
    print(f"[subset] 缓存到 {SUBSET_CACHE}")
    return buf


# ---------------------------------------------------------------------------
# 2. 替换 Font 资源
# ---------------------------------------------------------------------------

def backup_file(src_path):
    """将原始文件备份到 backup/ 目录。与 apply_patch.py 兼容。
    - .bundle 文件 → backup/StandaloneWindows64/xxx.bundle
    - data.unity3d  → backup/data.unity3d
    已存在备份时不会覆盖（保留最早的原始版本）。
    """
    fn = os.path.basename(src_path)
    if fn.endswith(".bundle"):
        dst = os.path.join(BACKUP_DIR, fn)
        os.makedirs(BACKUP_DIR, exist_ok=True)
    else:
        # data.unity3d 等
        dst = os.path.join(BACKUP_DIR_DATA, fn)
        os.makedirs(BACKUP_DIR_DATA, exist_ok=True)
    if not os.path.exists(dst):
        shutil.copy2(src_path, dst)
    return dst


def patch_font_in_file(path, ttf_bytes, dry_run=False):
    """
    替换给定文件（bundle 或 data.unity3d）中所有 Font 资源的 m_FontData。
    返回 (修改的 Font 数, 改变的对象列表)。
    """
    try:
        env = UnityPy.load(path)
    except Exception as e:
        print(f"  [skip] 无法加载 {os.path.basename(path)}: {e}")
        return 0, []

    changed_objs = []
    for obj in env.objects:
        if obj.type.name not in ("Font", "TrueTypeFont"):
            continue
        try:
            d = obj.read()
        except Exception as e:
            print(f"  [skip] 无法读取 Font obj={obj.path_id}: {e}")
            continue
        old_data = getattr(d, "m_FontData", None)
        old_len = len(old_data) if isinstance(old_data, (bytes, bytearray, list)) else 0
        name = getattr(d, "m_Name", "?")

        # 写入新 TTF 数据（通过 typetree）
        try:
            tree = obj.read_typetree()
        except Exception as e:
            print(f"  [skip] 无法读取 typetree Font pid={obj.path_id}: {e}")
            continue
        if "m_FontData" not in tree:
            print(f"  [skip] Font '{name}' 无 m_FontData 字段")
            continue

        # m_FontData 在 typetree 中是 List<Byte>，UnityPy 可以接受 bytes
        tree["m_FontData"] = ttf_bytes
        obj.save_typetree(tree)  # save_typetree 内部会标记文件为已修改
        changed_objs.append((name, obj.path_id, old_len, len(ttf_bytes)))

    if not changed_objs:
        return 0, []

    if dry_run:
        print(f"  [dry-run] 将修改 {os.path.basename(path)}: {len(changed_objs)} 个 Font")
        for name, pid, old_l, new_l in changed_objs:
            print(f"    - {name} (pid={pid}): {old_l}B -> {new_l}B")
        return len(changed_objs), changed_objs

    # 实际保存
    backup_file(path)
    tmp_dir = os.path.join(HERE, "_tmp_out")
    os.makedirs(tmp_dir, exist_ok=True)
    tmp_file = os.path.join(tmp_dir, os.path.basename(path))
    if os.path.exists(tmp_file):
        try:
            os.remove(tmp_file)
        except PermissionError:
            pass
    try:
        env.save(pack="lz4", out_path=tmp_dir)
    except Exception as e:
        print(f"  [error] 保存失败 {os.path.basename(path)}: {e}")
        return 0, changed_objs

    if not os.path.exists(tmp_file):
        print(f"  [error] {os.path.basename(path)}: 保存后文件名不匹配")
        return 0, changed_objs

    # 验证保存的文件
    try:
        with open(tmp_file, "rb") as f:
            saved_data = f.read()
        env2 = UnityPy.load(saved_data)
        _ = len(env2.objects)
    except Exception as e:
        print(f"  [error] {os.path.basename(path)}: 验证失败: {e}")
        try:
            os.remove(tmp_file)
        except Exception:
            pass
        return 0, changed_objs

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
        try:
            shutil.copy2(tmp_path, path)
            os.remove(tmp_path)
        except Exception:
            pass

    print(f"  [ok] {os.path.basename(path)}: {len(changed_objs)} 个 Font 已注入")
    for name, pid, old_l, new_l in changed_objs:
        print(f"    - {name} (pid={pid}): {old_l}B -> {new_l}B")

    gc.collect()
    return len(changed_objs), changed_objs


# ---------------------------------------------------------------------------
# 3. 主流程
# ---------------------------------------------------------------------------

def do_patch(source_font, dry_run=False, full_cjk=False):
    # 1. 收集字符 + 子集化
    chars = collect_chars(full_cjk=full_cjk)
    # full_cjk 模式下使用缓存；非 full_cjk 模式每次重建（因为翻译可能更新）
    ttf_bytes = build_subset(source_font, chars, force=not full_cjk)

    # 2. 遍历所有文件
    targets = []
    if os.path.exists(DATA_UNITY):
        targets.append(DATA_UNITY)
    if os.path.isdir(BUNDLE_DIR):
        for f in sorted(os.listdir(BUNDLE_DIR)):
            if f.endswith(".bundle"):
                targets.append(os.path.join(BUNDLE_DIR, f))

    print(f"\n  扫描 {len(targets)} 个文件...")
    total_fonts = 0
    total_files_changed = 0
    bar_width = 30
    for i, path in enumerate(targets, 1):
        n, _ = patch_font_in_file(path, ttf_bytes, dry_run=dry_run)
        if n > 0:
            total_fonts += n
            total_files_changed += 1
        # 进度条
        pct = i / len(targets)
        filled = int(bar_width * pct)
        bar = "█" * filled + "░" * (bar_width - filled)
        sys.stdout.write(f"\r  [{bar}] {pct*100:5.1f}% ({i}/{len(targets)})")
        sys.stdout.flush()

    print(f"\n  完成: {'(dry-run) ' if dry_run else ''}修改 {total_fonts} 个 Font 资源，分布在 {total_files_changed} 个文件中")


def do_restore():
    """从 backup/ 恢复所有被修改的文件（.bundle + data.unity3d）。"""
    restored = 0
    # 恢复 .bundle 文件
    if os.path.isdir(BACKUP_DIR):
        for f in os.listdir(BACKUP_DIR):
            if f.endswith(".bundle"):
                src = os.path.join(BACKUP_DIR, f)
                dst = os.path.join(BUNDLE_DIR, f)
                if os.path.exists(dst):
                    shutil.copy2(src, dst)
                    restored += 1
                    print(f"  [ok] 恢复 {f}")
    # 恢复 data.unity3d
    data_backup = os.path.join(BACKUP_DIR_DATA, "data.unity3d")
    if os.path.exists(data_backup) and os.path.exists(DATA_UNITY):
        shutil.copy2(data_backup, DATA_UNITY)
        restored += 1
        print(f"  [ok] 恢复 data.unity3d")
    if restored == 0:
        print("[restore] 没有找到备份文件")
    else:
        print(f"\n[done] 恢复了 {restored} 个文件")


def main():
    parser = argparse.ArgumentParser(description="CJK 字体注入工具")
    parser.add_argument("--dry-run", action="store_true", help="仅预览，不修改文件")
    parser.add_argument("--restore", action="store_true", help="从备份恢复")
    parser.add_argument("--source", default=DEFAULT_SOURCE_FONT, help=f"源 CJK 字体路径（默认 {DEFAULT_SOURCE_FONT}）")
    parser.add_argument("--full-cjk", action="store_true",
                        help="包含全部 CJK 统一表意文字（~28000 字，字体约 9MB/个；"
                             "默认仅包含 translations.json 中出现的字符，体积更小）")
    parser.add_argument("--game", default=None, help="游戏路径")
    args = parser.parse_args()

    if args.restore:
        do_restore()
        return

    if not os.path.exists(args.source):
        print(f"[error] 源字体不存在: {args.source}")
        sys.exit(1)

    print(f"=== CJK 字体注入 ===")
    print(f"源字体: {args.source}")
    print(f"游戏目录: {GAME_ROOT}")
    print(f"备份目录: {BACKUP_DIR}")
    print()

    do_patch(args.source, dry_run=args.dry_run, full_cjk=args.full_cjk)


if __name__ == "__main__":
    main()
