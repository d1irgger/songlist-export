# Songlist Export

**Break the playlist display limit of the QQ Music / NetEase web players — export a complete playlist in one click and migrate it to mainstream streaming platforms**

> NetEase support is available in the `docs/` web edition only; `desktop/` and `core/` are early technical debug builds and support QQ Music only.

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

## Key Features

> **Why Songlist Export?**
>
> By default the QQ Music web player only renders the first **10–100 tracks** of a playlist, and pushes you toward installing the desktop client to see the complete list. This project calls the underlying paginated metadata endpoints directly, so it can pull hundreds or even thousands of tracks of a long playlist without installing any client.

- **Two platforms (web edition only)** — Accepts playlist links from QQ Music and NetEase (mobile share link, web link, or playlist ID), detects the platform automatically, and also accepts explicit forms such as `netease:ID`. This capability is implemented only in the `docs/` web edition.

- **Zero-install, ready to use** — Recommended: the static web edition hosted on GitHub Pages at [https://d1irgger.github.io/songlist-export/](https://d1irgger.github.io/songlist-export/), which opens directly in desktop and mobile browsers.

- **Dual-format export, seamless cross-platform migration** — Exports a structured **Excel (`.xlsx`)** file (title, artist, album, duration and song link), plus a **TXT (`.txt`)** file compatible with the [GoMusic](https://github.com/Bistutu/GoMusic) convention (no header, no numbering, one `Title - Artist` per line).

- **Real-time filtering and a bilingual UI** — Detects the browser language automatically, supports one-click switching between **中文 / EN** in the top-right corner, and offers instant search by title, artist or album.

- **Three editions in one repo** — The web edition (`docs/`) is the actively maintained main version; `desktop/` and `core/` are early technical debug builds (QQ Music only) kept for reference.

---

## Quick Start (Web App — Recommended)

Open the live app: **[https://d1irgger.github.io/songlist-export/](https://d1irgger.github.io/songlist-export/)**

1. **Switch language** — After opening the page, switch between **中文 / EN** in the top-right corner at any time.

2. **Fetch the playlist** — Paste a QQ Music or NetEase playlist link (mobile share link, web link or playlist ID; for private playlists enter a Cookie under "+ Advanced Settings"), then click **Fetch Playlist**.

3. **Preview and export** — After previewing or filtering the tracks, click **Export Excel (.xlsx)** or **Export TXT (.txt)** (one `Title - Artist` per line, ready for playlist migration).

4. **Cross-platform migration** — Open [TuneMyMusic](https://www.tunemymusic.com/) or [Spotlistr](https://www.spotlistr.com/), choose **"Text"** as the playlist source, paste the contents of the `.txt` file, then choose **Apple Music**, **YouTube Music** or **Spotify** as the destination and confirm the transfer.

---

## Repository Architecture & Local Run

| Folder | Edition | Key files | Platform support / use case |
| :--- | :--- | :--- | :--- |
| [docs/](docs/) | **Web edition (recommended, actively maintained)** | `index.html`, `qq_music_proxy_worker.js` | **QQ Music + NetEase**; static GitHub Pages front end + Cloudflare Worker proxy, usable without installing anything |
| [desktop/](desktop/) | **Modern desktop edition (early technical debug build)** | `qqmusic_export_app.py` | **QQ Music only**; Python backend + Web UI (supports a `pywebview` desktop window), runs locally without a proxy |
| [core/](core/) | **Core source edition (early technical debug build)** | `qqmusic_export.py` | **QQ Music only**; lightweight core source + classic Tkinter desktop UI + CLI automation |

> **Note**: **NetEase parsing is implemented only in the web edition (`docs/`) of this repository.** `desktop/` and `core/` are two early technical debug builds with older code and UI; they **support QQ Music only**, and all new features (multi-platform, bilingual UI, filtering, etc.) are iterated in the web edition only. If you need NetEase, use the online web edition.

<details>
<summary>Expand: local Python run commands (QQ Music only)</summary>

```bash
# 1. Install the core dependency
py -m pip install openpyxl

# 2. Optional: install pywebview to enable the standalone desktop shell window (desktop/ edition)
py -m pip install pywebview

# 3. Start the modern desktop edition or the core source edition
py desktop/qqmusic_export_app.py
# or
py core/qqmusic_export.py
```

</details>

---

## Known Limitations

- **Only two platforms, and NetEase is web edition only.** `docs/` supports QQ Music + NetEase; `desktop/` and `core/` are early technical debug builds that support QQ Music only. Kugou has been removed because provider-side issues make its links impossible to parse reliably; Spotify and Apple Music are not integrated because they require OAuth authorization, which cannot be placed in a purely static web page.

- **The exported track count may be lower than the playlist's actual number of tracks.** QQ Music's classic endpoint truncates very large playlists, and the gateway endpoint pages 50 tracks at a time with a hard cap of 40 pages (about 2000 tracks); NetEase relies on `trackIds` to fetch details in a second pass, so a truncated `trackIds` list also causes missing tracks. The program additionally deduplicates by "title + artist + album", which merges tracks that genuinely repeat in the playlist. After parsing, compare the "N tracks" shown on the page with the total displayed on the playlist page.

- **Private or copyright-restricted playlists require a Cookie.** Without logging in you may get only part of the tracks, or a failure; enter the Cookie from your browser session under "+ Advanced Settings" and try again.

- **The web edition depends on a CORS proxy.** The `docs/` edition requires `qq_music_proxy_worker.js` to be deployed to Cloudflare Workers (free tier: 100,000 requests per day), otherwise parsing fails; the local Python editions (`desktop/`, `core/`) need no proxy.

- **The upstream APIs have no official documentation and may stop working at any time.** Endpoints can change after QQ Music or NetEase redesign their sites; error messages include the HTTP status code to help with troubleshooting.

- **Excel export depends on an external CDN.** SheetJS is loaded from `cdn.sheetjs.com`; on restricted networks you will see "failed to load the export library" — export TXT instead.

- **Text metadata only.** No audio, no song downloads, no DRM handling; exported links are platform web page addresses.

---

## Legal & Copyright Disclaimer

1. **For learning and personal research only** — This project and all source code in the repository are provided only for personal learning, programming technique exchange, and backup or migration of personal public playlist metadata. Any commercial use, large-scale commercial scraping, or for-profit redistribution is strictly prohibited.

2. **No audio and no DRM circumvention** — This tool only parses text metadata from public web pages (titles, artists, albums, durations, etc.). It **does not provide, download, cache, crack, or distribute any copyrighted audio files or DRM-encrypted streaming content**.

3. **Intellectual property** — All song information, album names and platform trademark rights belong to the original rights holders and their respective music platforms.

4. **Compliance is the user's responsibility** — Users must strictly comply with the relevant platform's Terms of Service and local laws and regulations. All legal risks and liabilities arising from improper use or violation of those terms are borne by the user; the project author assumes no joint liability.
