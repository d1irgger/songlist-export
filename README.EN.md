&lt;div align=&quot;center&quot;&gt;

# QQMusic Export

**Break the 10–100 track web display limit — export full QQ Music playlists to Excel & TXT**

[简体中文](README.md) · **English**

### 🚀 Recommended: Use the Live Web App (Zero Installation)

👉 **[https://d1irgger.github.io/qqmusic-export/](https://d1irgger.github.io/qqmusic-export/)** 👈

&lt;br /&gt;

&lt;p align=&quot;center&quot;&gt;
  &lt;img src=&quot;other/01.png&quot; width=&quot;48%&quot; alt=&quot;QQMusic Export Preview 1&quot; /&gt;
  &lt;img src=&quot;other/02.png&quot; width=&quot;48%&quot; alt=&quot;QQMusic Export Preview 2&quot; /&gt;
&lt;/p&gt;

&lt;/div&gt;

---

## ✨ Key Highlights

* **Breaks the 10–100 Track Web Limit**: QQ Music's web interface typically truncates playlists to the first 10–100 tracks and prompts users to download the desktop/mobile client. **QQMusic Export** queries the underlying paginated metadata endpoints directly to retrieve complete tracklists.
* **Zero-Install Live Web App**: Hosted on GitHub Pages at [**https://d1irgger.github.io/qqmusic-export/**](https://d1irgger.github.io/qqmusic-export/) — works directly in any desktop or mobile browser without installing Python.
* **Dual-Format Export for Seamless Migration**: Export either formatted **Excel (`.xlsx`)** spreadsheets (Title, Artist, Album, Duration, Link) or **TXT (`.txt`)** formatted identically to [GoMusic](https://github.com/Bistutu/GoMusic) (`Title - Artist`, one track per line, no headers or line numbers).
* **Bilingual UI & Instant Filtering**: Auto-detects browser language with a one-click **中文 / EN** toggle and real-time track filtering by title, artist, or album.
* **Three Editions in One Repo**: Static web app (`docs/`), modern Python + WebView desktop shell (`desktop/`), and lightweight Tkinter/CLI core script (`core/`).

## 📖 Online Usage (Recommended)

1. Open the live web app: [**https://d1irgger.github.io/qqmusic-export/**](https://d1irgger.github.io/qqmusic-export/) (switch between **中文 / EN** anytime in the top-right corner).
2. Paste a QQ Music playlist URL (mobile share link, web URL, or numeric playlist ID) and click **Fetch Playlist**.
3. Preview or filter your tracks, then click **Export Excel (.xlsx)** or **Export TXT (.txt)** (`Title - Artist` per line).
4. To migrate to another streaming service, open [TuneMyMusic](https://www.tunemymusic.com/) or [Spotlistr](https://www.spotlistr.com/), select **Text** as the source, paste the contents of the `.txt` file, choose **Apple Music**, **YouTube Music**, or **Spotify** as the destination, and confirm the transfer.

## 📁 Repository Structure & Local Setup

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

## ⚖️ Legal & Copyright Disclaimer

1. **Educational & Personal Use Only**: This project and its source code are provided strictly for educational purposes, technical research, and personal playlist metadata backup or migration. Commercial use, large-scale automated scraping, or redistribution is strictly prohibited.
2. **No Audio Downloading or DRM Circumvention**: This tool only processes publicly accessible text metadata (track titles, artists, albums, and durations). It **does not download, host, decrypt, bypass DRM for, or distribute any copyrighted audio files or media streams**.
3. **Intellectual Property**: All music metadata, trademarks, and copyrights belong to their respective owners and platforms.
4. **User Responsibility**: Users are solely responsible for ensuring their usage complies with the applicable platform Terms of Service and local laws and regulations. The author assumes no liability for any misuse or legal consequences arising from the use of this project.
