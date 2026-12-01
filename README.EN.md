
## `README.EN.md`

```markdown
# Songlist Export

**Break the 10–100 track web limit — export full QQ Music & NetEase playlists to Excel or TXT for seamless migration**

> NetEase support is available in the `docs/` web app only. `desktop/` and `core/` are early debug builds and support QQ Music only.

<p align="center">
  <a href="https://d1irgger.github.io/songlist-export/">
    <img src="https://img.shields.io/badge/Live_Web_App-Launch_Now-169856?style=for-the-badge&logo=googlechrome&logoColor=white" alt="Live Web App" />
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/License-MIT-222222?style=for-the-badge" alt="MIT License" />
  </a>
  <a href="https://www.python.org/">
    <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+" />
  </a>
</p>

<p align="center">
  <a href="README.md">简体中文</a> · <strong>English</strong>
</p>

<p align="center">
  <img src="other/01.png" width="48%" alt="Songlist Export Preview 1" />
  <img src="other/02.png" width="48%" alt="Songlist Export Preview 2" />
</p>

---

## Overview & Highlights

> **Why Songlist Export?**
>
> QQ Music's web interface only renders the first **10–100 tracks** of a playlist and pushes you to install the desktop client to see the rest. **Songlist Export** queries the underlying paginated metadata endpoints directly, so you get the full list without installing anything.

- **Two platforms (web edition only)** — Parse playlists from QQ Music and NetEase using share links, web URLs, or bare IDs. The platform is detected automatically, and `netease:ID` is also accepted. This is implemented only in the `docs/` web app.

- **Zero-install live web app** — Hosted on GitHub Pages at [https://d1irgger.github.io/songlist-export/](https://d1irgger.github.io/songlist-export/). Works out of the box in any modern desktop or mobile browser.

- **Dual-format export** — Generate a styled **Excel (`.xlsx`)** sheet (title, artist, album, duration, song link) or a **TXT (`.txt`)** file formatted identically to [GoMusic](https://github.com/Bistutu/GoMusic): one `Title - Artist` per line, no header, no line numbers.

- **Bilingual UI & instant filtering** — Auto-detects the browser locale with a one-click **中文 / EN** toggle, plus real-time search across track titles, artists, and albums.

- **Three editions in one repo** — The `docs/` web app is the actively maintained edition; `desktop/` and `core/` are early debug builds kept for reference.

---

## Quick Start (Web App — Recommended)

Open the live web app: **[https://d1irgger.github.io/songlist-export/](https://d1irgger.github.io/songlist-export/)**

1. **Select language**: Switch between **中文 / EN** anytime in the top-right corner.

2. **Fetch the playlist**: Paste a QQ Music or NetEase playlist link (share link, web URL, or numeric ID). For private playlists, add a Cookie under **+ Advanced Settings**. Then click **Fetch Playlist**.

3. **Preview & export**: Filter or review the tracks, then click **Export Excel (.xlsx)** or **Export TXT (.txt)** (`Title - Artist` per line).

4. **Migrate to another platform**: Open [TuneMyMusic](https://www.tunemymusic.com/) or [Spotlistr](https://www.spotlistr.com/), choose **Text** as the source, paste the `.txt` contents, pick **Apple Music**, **YouTube Music**, or **Spotify** as the destination, and confirm the transfer.

---

## Repository Architecture

| Folder | Edition | Key files | Platform support / use case |
| :--- | :--- | :--- | :--- |
| [docs/](docs/) | **Web edition (recommended, actively maintained)** | `index.html`, `qq_music_proxy_worker.js` | **QQ Music + NetEase**; static GitHub Pages front end plus a Cloudflare Worker CORS proxy |
| [desktop/](desktop/) | **Desktop edition (early debug build)** | `qqmusic_export_app.py` | **QQ Music only**; Python backend with a modern Web UI (`pywebview` window), runs locally without a proxy |
| [core/](core/) | **Core source edition (early debug build)** | `qqmusic_export.py` | **QQ Music only**; lightweight core script with a classic Tkinter GUI and CLI automation |

> **Note**: NetEase support exists **only in the `docs/` web edition**. `desktop/` and `core/` are early technical debug builds with older code and UI, and support **QQ Music only**. All newer features (multi-platform parsing, bilingual UI, filtering) are developed in the web edition exclusively.

<details>
<summary>Expand: local Python setup (QQ Music only)</summary>

```bash
# 1. Install the required dependency
py -m pip install openpyxl

# 2. Optional: enable the native desktop WebView window for desktop/
py -m pip install pywebview

# 3. Launch the desktop edition or the core script
py desktop/qqmusic_export_app.py
# or
py core/qqmusic_export.py
