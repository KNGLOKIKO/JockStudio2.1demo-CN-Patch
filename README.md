# Jock Studio 2.1 demo 简体中文汉化补丁 🀄

> **Jock Studio 2.1 demo 的简体中文汉化补丁** —— 双击 `.bat` 一键安装，自动备份原始文件、随时一键还原，
> 并注入中文字体让游戏正确显示中文。
>
> **Jock Studio 2.1 demo Simplified-Chinese localization patch** — one-click install via `.bat`,
> auto-backup & one-click restore, with a bundled CJK font so Chinese renders correctly.
> Works on the Unity + Naninovel + Addressables build.

[![Platform](https://img.shields.io/badge/platform-Windows-blue)](https://www.microsoft.com/windows)
[![Engine](https://img.shields.io/badge/engine-Unity%20%2B%20Naninovel-6666cc)](https://unity.com)
[![Python](https://img.shields.io/badge/python-3.8%2B-3776AB)](https://www.python.org)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

**关键词 / Keywords**：Jock Studio 汉化 · 游戏汉化补丁 · UnityPy · Naninovel 汉化 · Unity 文本替换 · Addressables bundle 修改 · 视觉小说中文补丁 · game translation patch · UnityPy catalog hash

---

## 目录

- [这是什么](#这是什么)
- [功能](#功能)
- [翻译统计](#翻译统计)
- [工作原理](#工作原理)
- [环境要求](#环境要求)
- [安装（一键安装，推荐）](#安装一键安装推荐)
- [还原 / 卸载](#还原--卸载)
- [手动指定游戏路径](#手动指定游戏路径)
- [目录结构](#目录结构)
- [文件逐一说明](#文件逐一说明)
- [高级用法（开发者 / 贡献翻译）](#高级用法开发者--贡献翻译)
- [常见问题](#常见问题)
- [已知限制](#已知限制)
- [许可证与免责声明](#许可证与免责声明)
- [⭐ 如果这个补丁帮到了你](#-如果这个补丁帮到了你)
- [English](#english)

---

## 这是什么

[Jock Studio](https://visualdelusion.itch.io/) 是一款使用 **Unity 引擎 + Naninovel 视觉小说框架 + Addressables 资源系统**
制作的游戏。原版只有英文，且因为 bundle 校验和字体限制，肉眼可见的中文替换方案并不好做。

本仓库提供一套**完整的汉化方案**：

- 一个对普通玩家友好的**一键安装器**（双击即用，无需懂技术）；
- 背后是一整套基于 [UnityPy](https://github.com/K0lb3/UnityPy) 的**文本提取 / 翻译 / 写入 / 校验工具链**，
  方便后续维护或复用到同类 Naninovel 游戏。

> ⚠️ 本补丁**不包含也不分发任何游戏原始资源文件**，仅供已拥有正版游戏的学习与个人使用。详见[许可证与免责声明](#许可证与免责声明)。

---

## 功能

- **一键安装**：双击 `一键安装.bat` 即可完成汉化（约 3–5 分钟）。
- **自动备份**：首次安装时自动备份原始文件到 `backup/`，可随时还原。
- **一键还原**：双击 `还原英文.bat` 恢复原版英文，不会损坏游戏。
- **字体注入**：注入 SimHei 子集（约 610KB / 2629 码点），让游戏正确显示中文。
- **校验禁用**：自动把 Addressables catalog 的 hash/CRC 置 0，让游戏接受重新压缩的 bundle。
- **翻译完善**：8377 条对话 / UI 文本翻译（机翻 + 少量人工校对）。

---

## 翻译统计

| 指标 | 数值 |
|---|---|
| 翻译条目 | 8377 条 |
| 文本写入次数 | 9721 次（跨 72 个 bundle） |
| 修改的 Font 资源 | 39 个（34 个文件） |
| bundle hash/CRC 清零 | 19490 个 |
| 字体子集码点 | 2629（约 610KB） |

---

## 工作原理

游戏资源以 Unity Addressables **bundle** 形式存放，对话文本在 MonoBehaviour 的 `textMap.idToText.values[]`，
UI 文本在 TextMeshPro 的 `m_text` 字段，字体来自 `TMP_FontAsset` 的 `m_FontData`。补丁分三步：

1. **Catalog 校验禁用**（`patch_catalog.py`）
   原 bundle 用 `lz4hc` 压缩，而 UnityPy 只能写 `lz4`。把 `catalog.bin` 中 19490 个 bundle 引用的
   `hash`/`CRC` 全部置 0，让游戏跳过校验，从而接受 lz4 重新压缩的 bundle。

2. **文本翻译**（`apply_all.py` / `apply_patch.py`）
   遍历 72 个 bundle，按 `translations.json` 替换所有命中文本，共 8377 条。

3. **字体注入**（`patch_font.py`）
   `TMP_FontAsset` 处于 Dynamic 模式，会从源 Font 的 `m_FontData`（TTF）动态光栅化缺失字符。
   把所有 Font 资源的 `m_FontData` 替换为 SimHei 子集，游戏即可渲染中文。

---

## 环境要求

- Windows 10 / 11
- Python 3.8+（安装时勾选 **"Add Python to PATH"**）：https://www.python.org/downloads/
- 系统字体 `C:\Windows\Fonts\simhei.ttf`（SimHei，Windows 自带）
- 已安装的 **Jock Studio** 游戏（Steam 版）——本补丁不提供游戏本体

---

## 安装（一键安装，推荐）

1. 把整个 `汉化补丁` 文件夹放到游戏根目录（与 `JockStudio.exe` 同级）。
   - 也可以不放游戏目录，安装器会自动在桌面 / 常见路径下查找游戏。
2. 双击 `一键安装.bat`。
3. 阅读注意事项，按任意键继续。
4. 等待安装完成（约 3–5 分钟），期间会显示：
   - 步骤 1/3：修补 catalog（禁用文件校验）
   - 步骤 2/3：应用文本翻译（带实时进度）
   - 步骤 3/3：注入中文字体（带进度条）
5. 看到 `★★★ 汉化补丁安装完成！★★★` 后即可启动游戏。

> 安装器会自动完成：检测游戏路径 → 备份原始文件 → 应用补丁 → 显示完成信息。
> 如安装失败，会自动还原英文原版，不会损坏游戏。

---

## 还原 / 卸载

双击 `还原英文.bat` 即可还原所有被修改的文件，游戏回到英文原版。

也可用命令行（`install.py` 的 `--restore` 与 `--uninstall` 等价）：

```bat
python install.py --restore
```

还原后会从 `backup/` 目录恢复所有原始文件。

---

## 手动指定游戏路径

如果自动检测找不到游戏，可用命令行指定：

```bat
cd /d "汉化补丁所在目录"
python install.py --game "D:\SteamLibrary\steamapps\common\Jock Studio"
```

---

## 目录结构

```
汉化补丁/
├── 一键安装.bat          # 双击运行的一键安装器（调用 install.py）
├── 还原英文.bat          # 双击运行的还原工具
├── install.py            # 安装器主程序（检测路径 / 备份 / 应用 / 还原）
├── patch_catalog.py      # Catalog 校验禁用（步骤 1）
├── apply_all.py          # 文本翻译应用（步骤 2）
├── patch_font.py         # 中文字体注入（步骤 3）
├── translations.json     # 翻译数据（8377 条）
├── _subset_cjk.ttf       # 中文字体子集缓存（自动生成）
├── 使用说明.md           # 完整使用说明
├── 使用说明.txt          # 简洁版说明
└── backup/               # 原始文件备份（首次安装时自动创建）
    ├── StandaloneWindows64/
    ├── catalog/
    └── data.unity3d
```

---

## 文件逐一说明

### 面向玩家的安装 / 还原

| 文件 | 作用 |
|---|---|
| `一键安装.bat` | 双击运行的一键安装器（调用 `install.py`） |
| `还原英文.bat` | 双击运行的还原工具 |
| `install.py` | 安装器主程序。参数：`--game <路径>` 手动指定游戏目录；`--restore` / `--uninstall` 还原英文原版。自动检测游戏路径、备份原始文件、依次执行三步补丁 |
| `使用说明.md` / `使用说明.txt` | 完整 / 简洁版使用说明 |

### 三步补丁核心

| 文件 | 作用 |
|---|---|
| `patch_catalog.py` | 步骤 1：把 catalog 中 bundle 的 hash/CRC 置 0，禁用校验。参数：`--game <路径>` |
| `apply_all.py` | 步骤 2：按 `translations.json` 遍历 bundle 替换文本。参数：`--game <路径>` |
| `patch_font.py` | 步骤 3：注入中文字体。参数：`--game <路径>`、`--full-cjk`（全 CJK 约 9MB）、`--source <ttf>`（换字体）、`--dry-run`（只预览不写回） |
| `apply_patch.py` | 底层补丁写入器（被上层调用）。参数：`--dry-run` 只预览；`--restore` 从备份还原原始 bundle |
| `translations.json` | 翻译数据，8377 条 |
| `_subset_cjk.ttf` | 由 `simhei.ttf` 子集化得到的中文字体缓存（仅含翻译实际用到的字符） |

### 翻译 / 开发工具链（维护者与贡献者用）

| 文件 | 作用 |
|---|---|
| `extract.py` | 从 bundle 提取可翻译文本 |
| `translate.py` | 翻译核心引擎（机翻） |
| `batch_translate_1.py` | 批量翻译入口 |
| `direct_translate.py` | 直接翻译（绕过部分流程） |
| `add_extra_translations.py` | 追加补充翻译条目到 `translations.json` |
| `export_batches.py` | 导出待翻译批次 |
| `apply_batch.py` / `apply_half.py` / `apply_exclude_big.py` | 文本应用的多种变体（分批 / 一半 / 排除大文件） |
| `check_bad.py` / `check_choices.py` / `check_format.py` / `check_header.py` / `check_real.py` / `check_sizes.py` / `check_untranslated.py` | 各类校验脚本（坏数据 / 选项 / 格式 / 头 / 真实性 / 大小 / 未翻译） |
| `verify_patches.py` | 校验已应用的补丁是否正确 |
| `test_few.py` / `test_patch.py` / `test_save.py` / `batch_test.py` | 测试脚本 |
| `_gen_bat.py` / `_check_diff.py` / `_status.py` | 内部辅助（生成 bat / 比对差异 / 状态查看） |

> 普通玩家只需 `一键安装.bat` 与 `还原英文.bat`；上面的工具链用于**重新生成或维护翻译**。

---

## 高级用法（开发者 / 贡献翻译）

### 单独运行某个步骤

```bat
python patch_catalog.py --game "游戏路径"   # 仅禁用 catalog 校验
python apply_all.py    --game "游戏路径"    # 仅应用文本翻译
python patch_font.py   --game "游戏路径"    # 仅注入字体
```

### 重新生成字体子集

`_subset_cjk.ttf` 是 `translations.json` 实际用到的字符子集。翻译更新后需重新生成：

```bat
del _subset_cjk.ttf
python patch_font.py --game "游戏路径"
```

包含全部 CJK 汉字（约 28000 字，每字体约 9MB）：

```bat
python patch_font.py --game "游戏路径" --full-cjk
```

使用其他中文字体（如微软雅黑）：

```bat
python patch_font.py --game "游戏路径" --source "C:\Windows\Fonts\msyh.ttc"
```

预览模式（不修改文件）：

```bat
python patch_font.py --dry-run
```

---

## 常见问题

**Q: 启动游戏后黑屏 / 卡加载？**
A: catalog 校验未禁用或 bundle 损坏。重新运行 `一键安装.bat`，安装器会自动还原后重新打补丁。

**Q: 文字显示为方块？**
A: 字体注入失败或缓存过期。删除 `_subset_cjk.ttf` 后重新运行安装。

**Q: 部分文本仍是英文？**
A: 以下内容是**故意不翻译**的：人名（Ace、Leo 等）、Lorem ipsum 占位符、时间戳和数字、工作人员名单。
其他文本若未翻译，说明 `translations.json` 中对应条目为空。

**Q: 游戏崩溃？**
A: 双击 `还原英文.bat` 恢复原版，再重新运行 `一键安装.bat`。

**Q: .bat 文件显示乱码？**
A: 本补丁的 `.bat` 全部使用 ASCII 字符，中文输出由 Python 处理，正常不会乱码。如仍乱码请检查系统默认代码页是否被修改。

**Q: 重新安装会重复备份吗？**
A: 不会。备份只在首次运行时创建，已存在的备份不会被覆盖。需重新备份请删除 `backup/` 后重装。

---

## 已知限制

- 1 个 pool 场景 bundle 因特殊 typetree 结构无法应用文本补丁（不影响主流程）。
- 极少数动态生成的 UI 文本可能未被翻译。
- 翻译质量为**机翻 + 少量人工校对**，如有不顺欢迎反馈。

---

## 许可证与免责声明

本仓库代码与翻译数据以 [MIT 许可证](LICENSE) 发布。

**重要声明**：

- 本补丁**仅供学习和个人使用**，请支持正版游戏。
- 本仓库**不包含、不分发任何游戏原始资源文件**（如 `.bundle`、`.unity3d`、exe 等）；
  使用者需**自行拥有已购买的游戏本体**。
- 补丁仅修改你本地已拥有的游戏文件，不替代、不重制游戏内容。
- 与游戏原作者 / 发行方无隶属关系。

---

## ⭐ 如果这个补丁帮到了你

- 点个 **Star**，让更多需要汉化的玩家能通过 GitHub 搜到（搜「Jock Studio 汉化」「UnityPy 汉化」）。
- 分享到相关社区 / 论坛 / 群组。
- 翻译有误？欢迎提 Issue 或 PR 修正 `translations.json`。

---

## English

### Jock Studio 2.1 demo — Simplified Chinese Patch

A localization patch for **Jock Studio 2.1 demo** (Unity + Naninovel + Addressables visual novel).

**Features**
- One-click install via `一键安装.bat` (auto-detects game path, backs up originals).
- One-click restore via `还原英文.bat`.
- Injects a SimHei CJK font subset so Chinese renders.
- Disables Addressables catalog hash/CRC so re-compressed bundles are accepted.
- 8377 translated strings across 72 bundles.

**Requirements**: Windows 10/11, Python 3.8+ on PATH, the original game owned separately.

**Quick start**
```bat
# place the patch folder next to JockStudio.exe, then:
一键安装.bat
```

**Dev toolchain** (UnityPy-based): `extract.py` → `translate.py` / `batch_translate_1.py` → `apply_*.py` → `check_*.py` / `verify_patches.py`.

**License**: MIT for the code & translation data. This repo ships **no game assets**; you must own the original game. Personal / learning use only.
