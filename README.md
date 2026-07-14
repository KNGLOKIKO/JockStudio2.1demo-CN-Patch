# Jock Studio 2.1 demo 汉化补丁

Jock Studio 2.1 demo 版本的简体中文汉化补丁，一键安装。

## 功能

- 一键安装：双击 `.bat` 即可完成汉化
- 自动备份：首次安装时自动备份原始文件
- 一键还原：随时可还原英文原版
- 字体注入：注入 SimHei 子集，正确显示中文
- 校验禁用：自动处理 Addressables catalog 校验

## 翻译统计

- 翻译条目：8377 条
- 文本写入：9721 次（跨 72 个 bundle）
- 字体资源：39 个
- bundle hash/CRC 清零：19490 个

## 使用方法

### 环境要求

- Windows 10/11
- Python 3.8+（安装时勾选 "Add Python to PATH"）
  - 下载：https://www.python.org/downloads/

### 安装

1. 把整个 `汉化补丁` 文件夹放到游戏根目录（与 `JockStudio.exe` 同级）
2. 双击 `一键安装.bat`
3. 等待安装完成（约 3-5 分钟）
4. 启动游戏

### 还原

双击 `还原英文.bat` 即可还原英文原版。

## 文件说明

| 文件 | 说明 |
|------|------|
| `一键安装.bat` | 双击运行的一键安装器 |
| `还原英文.bat` | 双击运行的还原工具 |
| `install.py` | 安装器主程序 |
| `patch_catalog.py` | Catalog 校验禁用工具 |
| `apply_all.py` | 文本翻译应用工具 |
| `patch_font.py` | 中文字体注入工具 |
| `translations.json` | 翻译数据（8377 条）|
| `_subset_cjk.ttf` | 中文字体子集缓存 |
| `使用说明.md` | 完整使用说明 |
| `使用说明.txt` | 简洁版说明 |

## 技术原理

游戏使用 Unity 引擎 + Naninovel 视觉小说框架 + Addressables 资源系统。
补丁通过三个步骤完成汉化：

1. **Catalog 校验禁用**：把 catalog.bin 中 19490 个 bundle 引用的 hash/CRC 置 0，
   让游戏接受 lz4 重新压缩的 bundle（原为 lz4hc，UnityPy 无法写入）。

2. **文本翻译**：遍历 72 个 bundle，按 `translations.json` 替换
   `textMap.idToText.values[]` 中的对话文本和 TextMeshPro 的 UI 文本。

3. **字体注入**：把所有 Font 资源的 `m_FontData` 替换为 SimHei 子集
   （约 610KB，2629 码点），让 TMP_FontAsset 动态光栅化中文字符。

详见 [使用说明.md](使用说明.md)。

## 已知限制

- 1 个 pool 场景 bundle 因特殊 typetree 结构无法应用文本补丁（不影响主流程）
- 人名、Lorem ipsum 占位符、时间戳、工作人员名单等故意未翻译
- 翻译质量为机翻 + 少量人工校对

## 许可

本补丁仅供学习和个人使用，请支持正版游戏。
不在本仓库中分发任何游戏原始资源文件。
