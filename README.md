# Songlist Export

**突破 QQ 音乐 / 网易云音乐网页端歌单展示限制，一键导出完整歌单并迁移至主流流媒体平台**

> 网易云音乐支持仅在网页版（`docs/`）提供；`desktop/` 与 `core/` 为早期的技术调试版本，仅支持 QQ 音乐。

<p align="center">
  <a href="https://d1irgger.github.io/songlist-export/">
    <img src="https://img.shields.io/badge/Live_Web_App-%E5%9C%A8%E7%BA%BF%E7%AB%8B%E5%8D%B3%E4%BD%BF%E7%94%A8-169856?style=for-the-badge&logo=googlechrome&logoColor=white" alt="Live Web App" />
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/License-MIT-222222?style=for-the-badge" alt="MIT License" />
  </a>
  <a href="https://www.python.org/">
    <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+" />
  </a>
</p>

<p align="center">
  <strong>简体中文</strong> · <a href="README.EN.md">English</a>
</p>

<p align="center">
  <img src="other/01.png" width="48%" alt="Songlist Export 界面预览 1" />
  <img src="other/02.png" width="48%" alt="Songlist Export 界面预览 2" />
</p>

---

## 核心特性

> **为什么需要 Songlist Export？**
>
> QQ 音乐网页端默认仅渲染歌单前 **10–100 首**曲目，并强制引导下载客户端查看完整列表。本项目通过直连底层分页元数据接口，无需安装客户端即可完整拉取数百首乃至上千首长歌单明细。

- **双平台解析（仅网页版）** — 支持 QQ 音乐与网易云音乐的歌单链接（手机分享链接、网页链接或歌单 ID 均可），自动识别平台，也支持 `netease:ID` 这类显式写法。该能力只在 `docs/` 网页版实现。

- **在线即用，零门槛访问** — 优先推荐使用托管于 GitHub Pages 的纯静态网页版：[https://d1irgger.github.io/songlist-export/](https://d1irgger.github.io/songlist-export/)，桌面与移动端浏览器打开即用。

- **双格式导出，无缝跨平台迁移** — 支持导出结构化 **Excel (`.xlsx`)**（含歌名、歌手、专辑、时长与歌曲链接），以及与 [GoMusic](https://github.com/Bistutu/GoMusic) 规范兼容的 **TXT (`.txt`)**（无表头、无序号，每行 `歌名 - 歌手`）。

- **实时筛选与双语界面** — 自动适配浏览器语言，支持右上角一键切换 **中文 / EN**，并支持按歌名、歌手、专辑即时检索。

- **三端同仓库** — 网页版（`docs/`）是持续维护的主版本；`desktop/` 与 `core/` 是早期技术调试版本（仅支持 QQ 音乐），保留作参考。

---

## 在线使用（推荐）

访问在线应用：**[https://d1irgger.github.io/songlist-export/](https://d1irgger.github.io/songlist-export/)**

1. **切换语言**：打开网页后，可在右上角随时切换 **中文 / EN**。

2. **解析歌单**：粘贴 QQ 音乐或网易云音乐的歌单链接（支持手机分享链接、网页链接或歌单 ID；私有歌单可在「+ 高级设置」里填 Cookie），点击 **解析歌单**。

3. **预览与导出**：预览或筛选曲目后，点击 **导出 Excel (.xlsx)** 或 **导出 TXT (.txt)**（每行 `歌名 - 歌手`，可直接用于歌单迁移）。

4. **跨平台迁移**：打开 [TuneMyMusic](https://www.tunemymusic.com/) 或 [Spotlistr](https://www.spotlistr.com/)，选择 **“文本（Text）”** 作为歌单来源，粘贴 `.txt` 文件内容，再选择 **Apple Music**、**YouTube Music** 或 **Spotify** 作为目标平台，确认迁移即可。

---

## 版本架构与本地运行

| 目录 | 版本定位 | 核心文件 | 平台支持 / 适用场景 |
| :--- | :--- | :--- | :--- |
| [docs/](docs/) | **网页部署版（推荐，持续维护）** | `index.html`、`qq_music_proxy_worker.js` | **QQ 音乐 + 网易云音乐**；GitHub Pages 纯静态前端 + Cloudflare Worker 代理，免安装即用 |
| [desktop/](desktop/) | **现代化界面版（早期技术调试版）** | `qqmusic_export_app.py` | **仅支持 QQ 音乐**；Python 后端 + Web UI（支持 `pywebview` 桌面窗口），本地运行无需代理 |
| [core/](core/) | **核心源代码版（早期技术调试版）** | `qqmusic_export.py` | **仅支持 QQ 音乐**；轻量核心源码 + Tkinter 经典桌面界面 + 命令行自动化 |

> **注意**：**网易云音乐解析只在本仓库的网页版（`docs/`）中实现**。`desktop/` 与 `core/` 是两个早期的技术调试版本，代码与界面都比较旧，**只支持 QQ 音乐**，后续的新功能（多平台、双语界面、筛选等）都只在网页版迭代。想用网易云请直接用在线网页版。

<details>
<summary>展开查看：本地 Python 环境运行指令（仅 QQ 音乐）</summary>

```bash
# 1. 安装核心依赖
py -m pip install openpyxl

# 2. 可选：安装 pywebview 以启用独立桌面套壳窗口（desktop/ 版本）
py -m pip install pywebview

# 3. 启动现代化界面版或核心源代码版
py desktop/qqmusic_export_app.py
# 或
py core/qqmusic_export.py
```

</details>

---

## 已知限制

- **只有两个平台，且网易云仅网页版**。`docs/` 支持 QQ 音乐 + 网易云音乐；`desktop/`、`core/` 是早期技术调试版本，仅支持 QQ 音乐。酷狗因服务商侧问题无法稳定解析，已移除；Spotify、Apple Music 需要 OAuth 授权，无法放进纯静态网页，因此未接入。

- **导出数量可能少于歌单实际曲目数**。QQ 音乐经典接口对超大歌单会截断，网关接口按每页 50 首翻页、最多 40 页（约 2000 首）；网易云依赖 `trackIds` 二次补全详情，`trackIds` 被截断时同样会少歌。程序还会按「歌名 + 歌手 + 专辑」去重，真实存在的重复曲目会被合并。解析后请把页面上的「共 N 首」与歌单页显示的总数对一下。

- **私有或版权受限的歌单需要 Cookie**。未登录时可能只返回部分曲目甚至直接失败，可在「+ 高级设置」里填入浏览器登录后的 Cookie 再试。

- **网页版必须依赖跨域代理**。`docs/` 版本需要先把 `qq_music_proxy_worker.js` 部署到 Cloudflare Workers（免费额度每天 10 万次请求），否则无法解析；本地 Python 版（`desktop/`、`core/`）不需要代理。

- **上游接口没有官方文档，随时可能失效**。QQ 音乐与网易云改版后接口可能变更，报错信息里会带上 HTTP 状态码，便于定位。

- **Excel 导出依赖外部 CDN**。SheetJS 从 `cdn.sheetjs.com` 加载，网络受限时会提示“导出库加载失败”，此时可改用 TXT 导出。

- **仅导出文本元数据**。不含音频、不下载歌曲、不涉及 DRM，导出的链接是平台网页地址。

---

## 法律与版权免责声明

1. **仅限学习与个人研究**：本项目及仓库内全部源代码仅供个人学习、编程技术交流及个人公开歌单元数据备份与迁移使用，严禁用于任何商业用途、规模化商业爬取或盈利性分发。

2. **不涉及音频与 DRM 规避**：本工具仅解析公开网页的文本元数据（歌名、歌手、专辑、时长等），**不提供、不下载、不缓存、不破解亦不分发任何受版权保护的音频文件或 DRM 加密流媒体内容**。

3. **知识产权归属**：所有歌曲信息、专辑名称及平台商标权益均归原版权方及所属音乐平台所有。

4. **合规责任自负**：使用者应严格遵守相关平台的服务条款（Terms of Service）及所在地法律法规。因不当使用或违反相关条款所产生的一切法律风险与责任，均由使用者自行承担，项目作者不承担任何连带责任。
