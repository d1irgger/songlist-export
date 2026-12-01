# Docs 网页部署版 (`index.html` + `qq_music_proxy_worker.js`)



本目录存放用于 **GitHub Pages** 托管的纯静态网页应用及配套的 **Cloudflare Worker** 跨域代理脚本，前端界面样式与 `desktop/` 版本保持一致。



## 与其他版本的不同点



| 版本 | 运行环境 | 导出格式 | 适用场景 |

| :--- | :--- | :--- | :--- |

| `core/` | 本地 Python + Tkinter | Excel (`.xlsx`) | 二次开发、命令行自动化 |

| `desktop/` | 本地 Python + Web UI / `pywebview` | Excel (`.xlsx`) + TXT (`.txt`) | 本地运行，无需部署跨域代理 |

| **`docs/`（当前）** | **纯静态网页**（浏览器端生成文件） | Excel (`.xlsx`) + TXT (`.txt`) | **免安装 Python，部署至 GitHub Pages 后任何设备打开即用** |



> 由于浏览器安全策略会拦截静态网页直接请求 QQ 音乐接口，本版本需要搭配轻量的 Cloudflare Worker（`qq_music_proxy_worker.js`）转发请求，而 Excel（通过 SheetJS）与 `.txt` 文件均直接在用户浏览器本地生成下载。



## 部署与使用方式



### 1. 部署免费跨域代理（Cloudflare Workers）



1. 登录 [Cloudflare Dashboard](https://dash.cloudflare.com/) → **Workers & Pages** → 创建一个新 Worker。

2. 将本目录下的 `qq_music_proxy_worker.js` 全部内容粘贴进去并点击 **Deploy**。

3. 复制生成的 Worker 域名（例如 `https://qqmusic-export.yourname.workers.dev`）。



### 2. 开启 GitHub Pages



1. （可选）将上一步获得的 Worker 域名填入 `index.html` 中的 `DEFAULT_PROXY_URL` 变量，这样访客打开网页时无需手动填写代理地址。

2. 打开 GitHub 仓库的 **Settings → Pages**。

3. **Source** 选择 `Deploy from a branch`，分支选择 `main`，目录选择 **`/docs`**，点击 **Save**。

4. 等待约 1 分钟后即可通过 `https://d1irgger.github.io/qqmusic-export/` 访问。



### 3. 在线使用



1. 打开网页，右上角可随时切换 **中文 / EN**。

2. 粘贴 QQ 音乐歌单链接或纯数字 ID，点击 **解析歌单**。

3. 预览或筛选后，点击 **导出 Excel (.xlsx)** 或 **导出 TXT (.txt)**（每行 `歌名 - 歌手`，可直接导入 TuneMyMusic / Spotlistr）。


