# Docs 网页部署版 (`index.html` + `qq_music_proxy_worker.js`)



本目录存放用于 **GitHub Pages** 托管的纯静态网页应用及配套的 **Cloudflare Worker** 跨域代理脚本，前端界面样式与 `desktop/` 版本保持一致。



## 与其他版本的不同点


| `core/` | 本地 Python + Tkinter | Excel (`.xlsx`) | 二次开发、命令行自动化 |

| `desktop/` | 本地 Python + Web UI / `pywebview` | Excel (`.xlsx`) + TXT (`.txt`) | 本地运行，无需部署跨域代理 |

| **`docs/`（当前）** | **纯静态网页**（浏览器端生成文件） | Excel (`.xlsx`) + TXT (`.txt`) | **免安装 Python，部署至 GitHub Pages 后任何设备打开即用** |



> 由于浏览器安全策略会拦截静态网页直接请求 QQ 音乐接口，本版本需要搭配轻量的 Cloudflare Worker（`qq_music_proxy_worker.js`）转发请求，而 Excel（通过 SheetJS）与 `.txt` 文件均直接在用户浏览器本地生成下载。



## 部署与使用方式


###  在线使用



1. 打开网页，右上角可随时切换 **中文 / EN**。

2. 粘贴 QQ 音乐歌单链接或纯数字 ID，点击 **解析歌单**。

3. 预览或筛选后，点击 **导出 Excel (.xlsx)** 或 **导出 TXT (.txt)**（每行 `歌名 - 歌手`，可直接导入 TuneMyMusic / Spotlistr）。

4. 打开 TuneMyMusic 或 Spotlistr 选择“文本”作为歌单来源，粘贴.txt的内容，再选择 Apple Music、YouTube Music 或 Spotify 作为目的地，确认迁移。


