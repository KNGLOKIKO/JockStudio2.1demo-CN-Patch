# -*- coding: utf-8 -*-
"""
一键汉化安装器 — Jock Studio 中文汉化补丁
用法:
    install.py              # 自动检测游戏路径并安装
    install.py --game "D:\\Games\\JockStudio"  # 手动指定游戏路径
    install.py --restore    # 还原英文原版
    install.py --uninstall  # 卸载汉化（同 --restore）
"""
import os
import sys

# 切换 Windows 控制台到 UTF-8，避免中文乱码
if sys.platform == "win32":
    try:
        os.system("chcp 65001 >nul 2>&1")
    except Exception:
        pass
    # 强制 stdout/stderr 使用 UTF-8
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

import json
import shutil
import subprocess
import argparse
import time

# ---------------------------------------------------------------------------
# 配置
# ---------------------------------------------------------------------------
PATCH_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_GAME_NAME = "Jock Studio"  # 游戏文件夹名关键词
GAME_EXE_NAMES = ["JockStudio.exe", "Jock Studio.exe", "jockstudio.exe"]

# 需要的 Python 依赖
REQUIREMENTS = ["UnityPy>=1.25.2", "fonttools"]

# 游戏子目录
GAME_DATA_DIR = "JockStudio_Data"
BUNDLE_SUBDIR = os.path.join("StreamingAssets", "aa", "StandaloneWindows64")
CATALOG_DIR = os.path.join("StreamingAssets", "aa")
DATA_UNITY = "data.unity3d"


def print_banner():
    print("=" * 60)
    print("  Jock Studio 汉化补丁 - 一键安装器")
    print("  版本: 1.0")
    print("=" * 60)
    print()


def run_command(cmd, cwd=None):
    """运行命令并返回是否成功。"""
    try:
        result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, shell=True)
        return result.returncode == 0, result.stdout + result.stderr
    except Exception as e:
        return False, str(e)


def check_python():
    """检查 Python 版本。"""
    print("[1/6] 检查 Python 环境...")
    ver = sys.version_info
    if ver.major < 3 or (ver.major == 3 and ver.minor < 8):
        print(f"  [!] 需要 Python 3.8+，当前: {ver.major}.{ver.minor}")
        return False
    print(f"  [+] Python {ver.major}.{ver.minor}.{ver.micro}")
    return True


def check_dependencies():
    """检查并安装依赖。"""
    print("[2/6] 检查依赖库...")
    for req in REQUIREMENTS:
        pkg_name = req.split(">=")[0].split("==")[0].split("<")[0]
        try:
            __import__(pkg_name.replace("-", "_").lower())
            print(f"  [+] {pkg_name} 已安装")
        except ImportError:
            print(f"  [*] 安装 {pkg_name}...")
            ok, _ = run_command(f'pip install "{req}"')
            if not ok:
                print(f"  [!] 安装 {pkg_name} 失败，请手动运行: pip install {req}")
                return False
            print(f"  [+] {pkg_name} 安装成功")
    return True


def find_game_path():
    """自动检测游戏安装路径。"""
    print("[3/6] 查找游戏路径...")

    # 方法1: 汉化补丁的父目录就是游戏目录
    parent = os.path.dirname(PATCH_DIR)
    for exe_name in GAME_EXE_NAMES:
        if os.path.exists(os.path.join(parent, exe_name)):
            print(f"  [+] 找到游戏: {parent}")
            return parent

    # 方法2: 常见安装位置
    search_paths = [
        os.path.expanduser("~/Desktop"),
        os.path.expanduser("~/Documents"),
        "C:\\Program Files",
        "C:\\Program Files (x86)",
        "D:\\Games",
        "E:\\Games",
        "D:\\SteamLibrary\\steamapps\\common",
        "C:\\Program Files (x86)\\Steam\\steamapps\\common",
        os.path.expanduser("~/AppData/Local"),
    ]

    for search in search_paths:
        if not os.path.exists(search):
            continue
        try:
            for entry in os.listdir(search):
                full = os.path.join(search, entry)
                if not os.path.isdir(full):
                    continue
                # 检查目录名
                if "jock" in entry.lower() or "tiyusheng" in entry.lower():
                    for exe_name in GAME_EXE_NAMES:
                        if os.path.exists(os.path.join(full, exe_name)):
                            print(f"  [+] 找到游戏: {full}")
                            return full
                    # 也检查子目录
                    for sub in os.listdir(full)[:20]:
                        subfull = os.path.join(full, sub)
                        if os.path.isdir(subfull):
                            for exe_name in GAME_EXE_NAMES:
                                if os.path.exists(os.path.join(subfull, exe_name)):
                                    print(f"  [+] 找到游戏: {subfull}")
                                    return subfull
        except (PermissionError, OSError):
            continue

    # 方法3: 递归搜索桌面
    desktop = os.path.expanduser("~/Desktop")
    if os.path.exists(desktop):
        try:
            for root, dirs, files in os.walk(desktop, topdown=True):
                # 限制深度
                depth = root[len(desktop):].count(os.sep)
                if depth >= 3:
                    dirs.clear()
                    continue
                for f in files:
                    if f.lower() in [e.lower() for e in GAME_EXE_NAMES]:
                        print(f"  [+] 找到游戏: {root}")
                        return root
        except (PermissionError, OSError):
            pass

    print("  [!] 未自动找到游戏路径")
    return None


def verify_game_path(game_path):
    """验证游戏路径是否正确。"""
    if not os.path.isdir(game_path):
        return False
    data_dir = os.path.join(game_path, GAME_DATA_DIR)
    if not os.path.isdir(data_dir):
        return False
    bundle_dir = os.path.join(data_dir, BUNDLE_SUBDIR)
    if not os.path.isdir(bundle_dir):
        return False
    catalog = os.path.join(data_dir, CATALOG_DIR, "catalog.bin")
    if not os.path.exists(catalog):
        return False
    return True


def backup_files(game_path):
    """备份游戏文件。"""
    print("[4/6] 备份原始文件...")
    backup_dir = os.path.join(PATCH_DIR, "backup")
    bundle_backup = os.path.join(backup_dir, "StandaloneWindows64")
    catalog_backup = os.path.join(backup_dir, "catalog")
    data_backup = backup_dir

    data_dir = os.path.join(game_path, GAME_DATA_DIR)
    bundle_dir = os.path.join(data_dir, BUNDLE_SUBDIR)
    catalog_dir = os.path.join(data_dir, CATALOG_DIR)
    data_unity = os.path.join(data_dir, DATA_UNITY)

    os.makedirs(bundle_backup, exist_ok=True)
    os.makedirs(catalog_backup, exist_ok=True)

    # 备份 catalog（如果还没有备份）
    for cat_file in ["catalog.bin", "catalog.hash"]:
        src = os.path.join(catalog_dir, cat_file)
        dst = os.path.join(catalog_backup, cat_file)
        if os.path.exists(src) and not os.path.exists(dst):
            shutil.copy2(src, dst)
            print(f"  [+] 备份 {cat_file}")

    # 备份 data.unity3d
    data_dst = os.path.join(data_backup, "data.unity3d")
    if os.path.exists(data_unity) and not os.path.exists(data_dst):
        shutil.copy2(data_unity, data_dst)
        print(f"  [+] 备份 data.unity3d")

    # 备份所有 bundle
    bundled = 0
    for f in os.listdir(bundle_dir):
        if f.endswith(".bundle"):
            src = os.path.join(bundle_dir, f)
            dst = os.path.join(bundle_backup, f)
            if not os.path.exists(dst):
                shutil.copy2(src, dst)
                bundled += 1
    print(f"  [+] 备份 {bundled} 个新 bundle（总计 {len(os.listdir(bundle_backup))} 个）")
    return True


def apply_patches(game_path):
    """应用所有补丁（直接在进程内调用，显示实时进度）。"""
    print("[5/6] 应用汉化补丁...")

    # 设置环境变量
    os.environ["JOCK_GAME_PATH"] = game_path

    # 步骤 1: 修补 catalog（禁用 CRC 校验）
    print("\n  ── 步骤 1/3: 修补 catalog（禁用文件校验）──")
    sys.argv = ["patch_catalog.py", "--game", game_path]
    try:
        # 重新导入以应用 --game 参数
        import importlib
        import patch_catalog
        importlib.reload(patch_catalog)
        patch_catalog.main()
    except SystemExit:
        pass
    except Exception as e:
        print(f"  [!] catalog 修补失败: {e}")
        return False
    print("  [+] catalog 修补完成")

    # 步骤 2: 应用文本翻译
    print("\n  ── 步骤 2/3: 应用文本翻译 ──")
    sys.argv = ["apply_all.py", "--game", game_path]
    try:
        import importlib
        import apply_all
        importlib.reload(apply_all)
        apply_all.main()
    except SystemExit:
        pass
    except Exception as e:
        print(f"  [!] 文本翻译失败: {e}")
        return False

    # 步骤 3: 注入字体
    print("\n  ── 步骤 3/3: 注入中文字体 ──")
    sys.argv = ["patch_font.py", "--game", game_path]
    try:
        import importlib
        import patch_font
        importlib.reload(patch_font)
        patch_font.main()
    except SystemExit:
        pass
    except Exception as e:
        print(f"  [!] 字体注入失败: {e}")
        return False

    return True


def restore_files(game_path):
    """还原原始文件。"""
    print("[*] 还原英文原版...")
    backup_dir = os.path.join(PATCH_DIR, "backup")
    bundle_backup = os.path.join(backup_dir, "StandaloneWindows64")
    catalog_backup = os.path.join(backup_dir, "catalog")
    data_backup = backup_dir

    data_dir = os.path.join(game_path, GAME_DATA_DIR)
    bundle_dir = os.path.join(data_dir, BUNDLE_SUBDIR)
    catalog_dir = os.path.join(data_dir, CATALOG_DIR)
    data_unity = os.path.join(data_dir, DATA_UNITY)

    restored = 0
    errors = 0

    def safe_copy(src, dst, name):
        nonlocal restored, errors
        if not os.path.exists(src):
            return
        try:
            # 移除只读属性
            if os.path.exists(dst):
                os.chmod(dst, 0o666)
            shutil.copy2(src, dst)
            restored += 1
        except PermissionError as e:
            print(f"  [!] 权限错误 {name}: {e}")
            errors += 1
        except Exception as e:
            print(f"  [!] 错误 {name}: {e}")
            errors += 1

    # 还原 catalog
    for cat_file in ["catalog.bin", "catalog.hash"]:
        src = os.path.join(catalog_backup, cat_file)
        dst = os.path.join(catalog_dir, cat_file)
        safe_copy(src, dst, cat_file)
        if os.path.exists(src):
            print(f"  [+] 还原 {cat_file}")

    # 还原 data.unity3d
    data_src = os.path.join(data_backup, "data.unity3d")
    if os.path.exists(data_src) and os.path.exists(data_unity):
        safe_copy(data_src, data_unity, "data.unity3d")
        print(f"  [+] 还原 data.unity3d")

    # 还原 bundle（强制覆盖所有 backup 中的文件）
    if os.path.exists(bundle_backup):
        for f in os.listdir(bundle_backup):
            if f.endswith(".bundle"):
                src = os.path.join(bundle_backup, f)
                dst = os.path.join(bundle_dir, f)
                safe_copy(src, dst, f)
        print(f"  [+] 还原 bundle: {restored} 个文件")

    print(f"\n[完成] 已还原英文原版，共 {restored} 个文件，{errors} 个错误")
    if errors > 0:
        print("  [!] 部分文件还原失败，请关闭游戏后重试")
    return errors == 0


def main():
    parser = argparse.ArgumentParser(description="Jock Studio 汉化补丁一键安装器")
    parser.add_argument("--game", help="手动指定游戏路径")
    parser.add_argument("--restore", action="store_true", help="还原英文原版")
    parser.add_argument("--uninstall", action="store_true", help="卸载汉化（同 --restore）")
    args = parser.parse_args()

    print_banner()

    # 还原模式
    if args.restore or args.uninstall:
        game_path = args.game
        if not game_path:
            game_path = find_game_path()
        if not game_path or not verify_game_path(game_path):
            print("[!] 请用 --game 指定游戏路径")
            sys.exit(1)
        restore_files(game_path)
        return

    # 安装模式
    # 步骤 1: 检查 Python
    if not check_python():
        sys.exit(1)

    # 步骤 2: 检查依赖
    if not check_dependencies():
        sys.exit(1)

    # 步骤 3: 查找游戏
    game_path = args.game
    if not game_path:
        game_path = find_game_path()
    if not game_path:
        game_path = input("\n请输入游戏路径（包含 JockStudio.exe 的目录）: ").strip().strip('"')
    if not game_path or not verify_game_path(game_path):
        print(f"[!] 游戏路径无效: {game_path}")
        print("    游戏目录应包含 JockStudio_Data/StreamingAssets/aa/ 目录")
        sys.exit(1)
    print(f"  [+] 游戏路径: {game_path}")

    # 步骤 4: 备份
    if not backup_files(game_path):
        sys.exit(1)

    # 步骤 5: 应用补丁
    print()
    print("=" * 60)
    print("  开始安装汉化补丁...")
    print("=" * 60)
    print()
    print("  【注意事项】")
    print("  • 安装过程中请勿启动游戏")
    print("  • 安装约需 3-5 分钟，请耐心等待")
    print("  • 安装期间请勿关闭此窗口")
    print("  • 如安装失败，会自动还原英文原版")
    print()
    start_time = time.time()
    if not apply_patches(game_path):
        print("\n[!] 汉化安装失败！正在还原...")
        restore_files(game_path)
        sys.exit(1)
    elapsed = time.time() - start_time
    print(f"\n  耗时: {elapsed:.1f} 秒")

    # 完成
    print()
    print("=" * 60)
    print("  ★★★ 汉化补丁安装完成！★★★")
    print("=" * 60)
    print()
    print("  ✓ Catalog 校验已禁用")
    print("  ✓ 文本翻译已应用（8377 条）")
    print("  ✓ 中文字体已注入（SimHei 子集）")
    print()
    print("  现在可以启动游戏了，享受中文版！")
    print()
    print("  如需还原英文原版，双击: 还原英文.bat")
    print()


if __name__ == "__main__":
    main()
