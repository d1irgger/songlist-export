&lt;div align=&quot;center&quot;&gt;

# QQMusic Export

**突破 QQ 音乐网页端 10–100 首展示限制的歌单明细导出与跨平台迁移工具**  
**Break the 10–100 track web display limit — export full QQ Music playlists to Excel & TXT**

[简体中文](#简体中文) · [English](#english)

### 🚀 推荐优先使用在线网页版（免安装，打开即用）
### 🚀 Recommended: Use the Live Web App (Zero Installation)

👉 **[https://d1irgger.github.io/qqmusic-export/](https://d1irgger.github.io/qqmusic-export/)** 👈

&lt;br /&gt;

&lt;p align=&quot;center&quot;&gt;
  &lt;img src=&quot;other/01.png&quot; width=&quot;48%&quot; alt=&quot;QQMusic Export Preview 1&quot; /&gt;
  &lt;img src=&quot;other/02.png&quot; width=&quot;48%&quot; alt=&quot;QQMusic Export Preview 2&quot; /&gt;
&lt;/p&gt;

&lt;/div&gt;

---

&lt;a id=&quot;简体中文&quot;&gt;&lt;/a&gt;
## 简体中文

### ✨ 项目亮点

* **突破网页端 10–100 首曲目限制**：针对 QQ 音乐网页端仅展示前 10–100 首歌曲并引导下载客户端的限制，本项目通过底层分页接口自动拉取完整歌单明细，数百首长歌单也能完整获取。
* **开箱即用的在线网页版**：托管于 GitHub Pages（[`https://d1irgger.github.io/qqmusic-export/`](https://d1irgger.github.io/qqmusic-export/)），无需安装 Python 或任何客户端，手机与电脑浏览器打开即可使用。
* **双格式导出，无缝迁移歌单**：支持导出排版精美的 **Excel (`.xlsx`)**（含歌名、歌手、专辑、时长与歌曲链接），以及与 [GoMusic](https://github.com/Bistutu/GoMusic) 规范一致的 **TXT (`.txt`)**（无表头无序号，每行 `歌名 - 歌手`）。
* **中英双语与实时筛选**：支持自动识别语言及右上角一键切换 **中文 / EN**，加载后支持按歌名、歌手、专辑实时检索。
* **多版本架构满足不同需求**：提供纯静态网页版（`docs/`）、现代化桌面套壳版（`desktop/`）以及核心源代码与命令行版（`core/`）。

### 📖 在线使用方式（推荐）

1. 打开在线网页：[**https://d1irgger.github.io/qqmusic-export/**](https://d1irgger.github.io/qqmusic-export/)，右上角可随时切换 **中文 / EN**。
2. 粘贴 QQ 音乐歌单链接（支持手机端分享链接、桌面端网页链接或纯数字歌单 ID），点击 **解析歌单**。
3. 在列表中预览或筛选曲目后，点击 **导出 Excel (.xlsx)** 或 **导出 TXT (.txt)**（每行 `歌名 - 歌手`，可直接导入迁移工具）。
4. 若需迁移至其他流媒体平台，打开 [TuneMyMusic](https://www.tunemymusic.com/) 或 [Spotlistr](https://www.spotlistr.com/)，选择 **“文本（Text）”** 作为歌单来源，粘贴导出的 `.txt` 内容，再选择 Apple Music、YouTube Music 或 Spotify 作为目标平台，确认迁移即可。

### 📁 仓库结构与本地运行

| 目录 | 版本定位 | 主要文件 | 说明 |
| :--- | :--- | :--- | :--- |
| `docs/` | **网页部署版（推荐）** | `index.html`、`qq_music_proxy_worker.js` | GitHub Pages 纯静态前端 + Cloudflare Worker 代理 |
| `desktop/` | **现代化界面版** | `qqmusic_export_app.py` | Python 后端 + 现代化 Web UI（支持 `pywebview` 桌面套壳窗口） |
| `core/` | **核心源代码版** | `qqmusic_export.py` | 轻量核心源码 + Tkinter 经典桌面界面 + 命令行模式 |

```bash
# 如需在本地运行 Python 版本（desktop/ 或 core/）
py -m pip install openpyxl

# 可选：安装 pywebview 以独立桌面套壳窗口运行 desktop/ 版本
py -m pip install pywebview

py desktop/qqmusic_export_app.py
```

### ⚖️ 免责声明与版权说明

1. **仅限学习与个人用途**：本项目及其全部源代码仅供个人学习、编程技术研究及个人公开歌单元数据备份与迁移使用，严禁用于任何商业用途、批量爬取或盈利活动。
2. **不涉及音频与 DRM 破解**：本工具仅读取公开页面的文本元数据（歌名、歌手、专辑、时长等），**不提供、不下载、不存储、不破解亦不分发任何受版权保护的音频文件或 DRM 加密流媒体内容**。
3. **知识产权归属**：所有歌曲信息及商标权益均归原版权方及所属音乐平台所有。
4. **合规责任自负**：使用者应严格遵守相关平台的服务条款（Terms of Service）及所在国家或地区的法律法规。因违反上述规定或不当使用本工具所产生的一切后果与法律责任，均由使用者自行承担，项目作者不承担任何连带责任。

---

&lt;a id=&quot;english&quot;&gt;&lt;/a&gt;
## English

### ✨ Key Highlights

* **Breaks the 10–100 Track Web Limit**: QQ Music's web interface typically truncates playlists to the first 10–100 tracks and prompts users to download the desktop/mobile client. **QQMusic Export** queries the underlying paginated metadata endpoints directly to retrieve complete tracklists.
* **Zero-Install Live Web App**: Hosted on GitHub Pages at [**https://d1irgger.github.io/qqmusic-export/**](https://d1irgger.github.io/qqmusic-export/) — works directly in any desktop or mobile browser without installing Python.
* **Dual-Format Export for Seamless Migration**: Export either formatted **Excel (`.xlsx`)** spreadsheets (Title, Artist, Album, Duration, Link) or **TXT (`.txt`)** formatted identically to [GoMusic](https://github.com/Bistutu/GoMusic) (`Title - Artist`, one track per line, no headers or line numbers).
* **Bilingual UI & Instant Filtering**: Auto-detects browser language with a one-click **中文 / EN** toggle and real-time track filtering by title, artist, or album.
* **Three Editions in One Repo**: Static web app (`docs/`), modern Python + WebView desktop shell (`desktop/`), and lightweight Tkinter/CLI core script (`core/`).

### 📖 Online Usage (Recommended)

1. Open the live web app: [**https://d1irgger.github.io/qqmusic-export/**](https://d1irgger.github.io/qqmusic-export/) (switch between **中文 / EN** anytime in the top-right corner).
2. Paste a QQ Music playlist URL (mobile share link, web URL, or numeric playlist ID) and click **Fetch Playlist**.
3. Preview or filter your tracks, then click **Export Excel (.xlsx)** or **Export TXT (.txt)** (`Title - Artist` per line).
4. To migrate to another streaming service, open [TuneMyMusic](https://www.tunemymusic.com/) or [Spotlistr](https://www.spotlistr.com/), select **Text** as the source, paste the contents of the `.txt` file, choose **Apple Music**, **YouTube Music**, or **Spotify** as the destination, and confirm the transfer.

### 📁 Repository Structure & Local Setup

| Folder | Edition | Key Files | Description |
| :--- | :--- | :--- | :--- |
| `docs/` | **Web Edition (Recommended)** | `index.html`, `qq_music_proxy_worker.js` | Static GitHub Pages frontend + Cloudflare Worker CORS proxy |
| `desktop/` | **Modern Desktop Edition** | `qqmusic_export_app.py` | Python backend + modern Web UI (supports `pywebview` native window) |
| `core/` | **Core Source Edition** | `qqmusic_export.py` | Lightweight core script + classic Tkinter GUI + CLI mode |

```bash
# Run locally with Python (desktop/ or core/)
py -m pip install openpyxl

# Optional: enable native desktop WebView window for desktop/
py -m pip install pywebview

py desktop/qqmusic_export_app.py
```

### ⚖️ Legal & Copyright Disclaimer

1. **Educational & Personal Use Only**: This project and its source code are provided strictly for educational purposes, technical research, and personal playlist metadata backup or migration. Commercial use, large-scale automated scraping, or redistribution is strictly prohibited.
2. **No Audio Downloading or DRM Circumvention**: This tool only processes publicly accessible text metadata (track titles, artists, albums, and durations). It **does not download, host, decrypt, bypass DRM for, or distribute any copyrighted audio files or media streams**.
3. **Intellectual Property**: All music metadata, trademarks, and copyrights belong to their respective owners and platforms.
4. **User Responsibility**: Users are solely responsible for ensuring their usage complies with the applicable platform Terms of Service and local laws and regulations. The author assumes no liability for any misuse or legal consequences arising from the use of this project.
