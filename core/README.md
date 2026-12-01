# Core 核心源代码版 (`qqmusic_export.py`)



本目录存放 **QQMusic Export** 的核心抓取源码与轻量级经典桌面界面，同时支持命令行批量调用。



## 与其他版本的不同点



| 版本 | 界面技术 | 导出格式 | 适用场景 |

| :--- | :--- | :--- | :--- |

| **`core/`（当前）** | Python 内置 Tkinter 经典界面 + 命令行 | Excel (`.xlsx`) | 二次开发、自动化脚本、批量命令行导出 |

| `desktop/` | 现代化 Web UI + `pywebview` 桌面套壳 | Excel (`.xlsx`) + TXT (`.txt`) | 日常本地桌面端使用、预览与筛选歌曲 |

| `docs/` | 纯静态网页（GitHub Pages + Cloudflare Worker） | Excel (`.xlsx`) + TXT (`.txt`) | 零安装在线访问、分享给他人直接网页使用 |



## 使用方式



### 1. 安装依赖



仅需安装 `openpyxl`（界面库 `tkinter` 为 Python 内置）：



```bash

py -m pip install openpyxl

```



### 2. 图形界面模式（直接运行）



在 VSCode 中直接运行，或在终端执行无参数命令即可弹出中英双语经典窗口：



```bash

py qqmusic_export.py

```



1. 粘贴 QQ 音乐歌单链接（支持手机分享链接、桌面端链接或纯数字 ID）。

2. 选择 `.xlsx` 保存路径（私有歌单可按需填写 Cookie）。

3. 点击 **开始导出 Excel**，导出后可一键打开所在文件夹。



### 3. 命令行模式（适合自动化）



```bash

# 中文导出

py qqmusic_export.py "https://y.qq.com/n/ryqq/playlist/9675313251" -o my_playlist.xlsx



# 英文导出并传入 Cookie

py qqmusic_export.py "9675313251" -o my_playlist.xlsx --lang en --cookie "你的Cookie"

```


