&lt;div align=&quot;center&quot;&gt;

&lt;h1&gt;QQMusic Export&lt;/h1&gt;

&lt;p&gt;
  &lt;strong&gt;Break the 10–100 track web limit — export full QQ Music playlists to Excel &amp;amp; TXT for seamless migration&lt;/strong&gt;
&lt;/p&gt;

&lt;p&gt;
  &lt;a href=&quot;https://d1irgger.github.io/qqmusic-export/&quot;&gt;
    &lt;img src=&quot;https://img.shields.io/badge/Live_Web_App-Launch_Now-169856?style=for-the-badge&amp;logo=googlechrome&amp;logoColor=white&quot; alt=&quot;Live Web App&quot; /&gt;
  &lt;/a&gt;
  &lt;a href=&quot;https://www.google.com/search?q=https://github.com/d1irgger/qqmusic-export/blob/main/LICENSE&quot;&gt;
    &lt;img src=&quot;https://img.shields.io/badge/License-MIT-222222?style=for-the-badge&quot; alt=&quot;MIT License&quot; /&gt;
  &lt;/a&gt;
  &lt;a href=&quot;https://www.python.org/&quot;&gt;
    &lt;img src=&quot;https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&amp;logo=python&amp;logoColor=white&quot; alt=&quot;Python 3.10+&quot; /&gt;
  &lt;/a&gt;
&lt;/p&gt;

&lt;p&gt;
  &lt;a href=&quot;README.md&quot;&gt;简体中文&lt;/a&gt; &amp;nbsp;·&amp;nbsp; &lt;strong&gt;English&lt;/strong&gt;
&lt;/p&gt;

&lt;br /&gt;

&lt;table&gt;
  &lt;tr&gt;
    &lt;td width=&quot;50%&quot; align=&quot;center&quot;&gt;
      &lt;img src=&quot;other/01.png&quot; width=&quot;100%&quot; alt=&quot;QQMusic Export Preview 1&quot; /&gt;
    &lt;/td&gt;
    &lt;td width=&quot;50%&quot; align=&quot;center&quot;&gt;
      &lt;img src=&quot;other/02.png&quot; width=&quot;100%&quot; alt=&quot;QQMusic Export Preview 2&quot; /&gt;
    &lt;/td&gt;
  &lt;/tr&gt;
&lt;/table&gt;

&lt;/div&gt;

---

## Overview & Highlights

> **Why QQMusic Export?**  
> QQ Music's web interface truncates playlists to the first **10–100 tracks** and prompts users to install the native client. **QQMusic Export** queries the underlying paginated metadata endpoints directly, retrieving complete playlists without client installation.

- **Zero-Install Live Web App** — Hosted on GitHub Pages at [`https://d1irgger.github.io/qqmusic-export/`](https://d1irgger.github.io/qqmusic-export/). Works out of the box in any modern desktop or mobile browser.
- **Dual-Format Export** — Generate styled **Excel (`.xlsx`)** spreadsheets (Title, Artist, Album, Duration, Link) or **TXT (`.txt`)** files formatted identically to [GoMusic](https://github.com/Bistutu/GoMusic) (`Title - Artist`, one track per line, no headers or line numbers).
- **Bilingual UI & Instant Filtering** — Auto-detects browser locale with a one-click **中文 / EN** toggle and real-time search across track titles, artists, and albums.
- **Three Editions in One Repo** — Choose between the static web app (`docs/`), modern Python + WebView desktop shell (`desktop/`), or lightweight Tkinter/CLI script (`core/`).

---

## Quick Start (Web App — Recommended)

Open the live web app: **[https://d1irgger.github.io/qqmusic-export/](https://d1irgger.github.io/qqmusic-export/)**

1. **Select Language**: Switch between **中文 / EN** anytime in the top-right corner.
2. **Fetch Playlist**: Paste a QQ Music playlist URL (mobile share link, web URL, or numeric ID) and click **Fetch Playlist**.
3. **Preview & Export**: Filter or review your tracks, then click **Export Excel (.xlsx)** or **Export TXT (.txt)** (`Title - Artist` per line).
4. **Migrate Platforms**: Open [TuneMyMusic](https://www.tunemymusic.com/) or [Spotlistr](https://www.spotlistr.com/), choose **Text** as the source, paste the `.txt` contents, select **Apple Music**, **YouTube Music**, or **Spotify** as the destination, and confirm the transfer.

---

## Repository Architecture

| Folder | Edition | Key Files | Use Case |
| :--- | :--- | :--- | :--- |
| [docs/](https://www.google.com/search?q=docs/) | **Web Edition (Recommended)** | `index.html`, `qq_music_proxy_worker.js` | Static GitHub Pages frontend + Cloudflare Worker CORS proxy |
| [desktop/](https://www.google.com/search?q=desktop/) | **Modern Desktop Edition** | `qqmusic_export_app.py` | Python backend + modern Web UI (`pywebview` native window support) |
| [core/](https://www.google.com/search?q=core/) | **Core Source Edition** | `qqmusic_export.py` | Lightweight core script + classic Tkinter GUI + CLI automation |

&lt;details&gt;
&lt;summary&gt;Expand: Local Python Setup&lt;/summary&gt;

```bash
# 1. Install required dependency
py -m pip install openpyxl

# 2. Optional: enable native desktop WebView window for desktop/
py -m pip install pywebview

# 3. Launch the modern desktop edition or core script
py desktop/qqmusic_export_app.py
# or
py core/qqmusic_export.py
```

&lt;/details&gt;

---

## Legal & Copyright Disclaimer

1. **Educational & Personal Use Only**: This project and all associated source code are provided strictly for educational purposes, technical research, and personal playlist metadata backup or migration. Commercial use, large-scale scraping, or redistribution is strictly prohibited.
2. **No Audio Downloading or DRM Circumvention**: This tool processes publicly accessible text metadata only (track titles, artists, albums, and durations). It **does not download, host, decrypt, bypass DRM for, or distribute any copyrighted audio files or media streams**.
3. **Intellectual Property**: All track metadata, trademarks, and copyrights remain the property of their respective owners and platforms.
4. **User Responsibility**: Users are solely responsible for complying with applicable platform Terms of Service and local laws. The author assumes no liability for any misuse or legal consequences arising from the use of this project.
