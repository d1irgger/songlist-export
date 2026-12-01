#!/usr/bin/env python3
"""
QQMusic Export — Core Script & Classic Desktop GUI (源代码版)
Repository: https://github.com/d1irgger/qqmusic-export

功能说明 / Features:
1. 核心歌单抓取与导出源码：直连 QQ 音乐分页接口，绕过网页端 10 首展示限制。
2. 支持无参数直接运行打开中英双语 Tkinter 经典界面，也支持命令行传参批量导出。
3. 导出格式化的 Excel (.xlsx) 文件（含自适应列宽、筛选器与可点击歌曲链接）。

安装依赖 / Dependencies:
    py -m pip install openpyxl
"""

import argparse
import json
import os
import platform
import random
import re
import subprocess
import sys
import threading
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Callable

import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Referer": "https://y.qq.com/",
    "Origin": "https://y.qq.com",
}

I18N: dict[str, dict[str, Any]] = {
    "zh": {
        "win_title": "QQMusic Export（源代码经典版）",
        "header": "QQMusic Export — 歌单明细导出",
        "lang_btn": "EN",
        "url_label": "歌单链接或歌单 ID（支持手机分享链接 / 网页链接 / 纯数字 ID）：",
        "paste_btn": "粘贴",
        "out_label": "Excel 保存路径：",
        "browse_btn": "浏览...",
        "default_filename": "qqmusic_export.xlsx",
        "cookie_label": "Cookie（可选，公开歌单留空即可；私有歌单或受限时填写）：",
        "export_btn": "开始导出 Excel",
        "open_dir_btn": "打开所在文件夹",
        "status_ready": "就绪",
        "status_running": "正在导出...",
        "status_done": "完成（共 {count} 首）",
        "status_fail": "导出失败",
        "log_label": "运行日志：",
        "warn_title": "提示",
        "warn_no_url": "请先输入或粘贴 QQ 音乐歌单链接！",
        "warn_no_out": "请先指定 Excel 保存路径！",
        "ok_title": "导出成功",
        "ok_msg": "歌单《{title}》共 {count} 首歌曲已导出到：\n{path}",
        "err_title": "导出失败",
        "save_dialog_title": "选择保存位置",
        "excel_filter": "Excel 工作簿",
        "excel_headers": ["序号", "歌名", "歌手", "专辑", "时长", "歌曲链接"],
        "sheet_fallback": "歌单明细",
        "title_fallback": "歌单_{id}",
        "err_bad_id": "无法从输入中解析出有效的歌单 ID: {raw}",
        "err_no_songs": "未能获取到歌曲数据，请检查歌单链接是否正确，或尝试填入 Cookie。",
        "log_id": "已解析歌单 ID: {id}",
        "log_try": "正在尝试通过【{name}】获取完整歌单...",
        "log_got": "【{name}】返回 {count} 首歌曲",
        "log_fail": "【{name}】请求失败: {err}",
        "log_saved": "导出成功！歌单《{title}》共 {count} 首歌曲，已保存至: {path}",
        "api_classic": "经典歌单接口",
        "api_musicu": "统一网关分页接口",
    },
    "en": {
        "win_title": "QQMusic Export (Core Edition)",
        "header": "QQMusic Export — Playlist to Excel",
        "lang_btn": "中文",
        "url_label": "Playlist URL or ID (mobile share link / web link / numeric ID):",
        "paste_btn": "Paste",
        "out_label": "Excel Output Path:",
        "browse_btn": "Browse...",
        "default_filename": "qqmusic_export.xlsx",
        "cookie_label": "Cookie (optional; leave blank for public playlists):",
        "export_btn": "Export Excel",
        "open_dir_btn": "Open Folder",
        "status_ready": "Ready",
        "status_running": "Exporting...",
        "status_done": "Done ({count} tracks)",
        "status_fail": "Failed",
        "log_label": "Log:",
        "warn_title": "Notice",
        "warn_no_url": "Please enter or paste a QQ Music playlist URL or ID first.",
        "warn_no_out": "Please specify an Excel output path first.",
        "ok_title": "Export Complete",
        "ok_msg": "Playlist \"{title}\" ({count} tracks) saved to:\n{path}",
        "err_title": "Export Failed",
        "save_dialog_title": "Save Excel As",
        "excel_filter": "Excel Workbook",
        "excel_headers": ["#", "Title", "Artist", "Album", "Duration", "Link"],
        "sheet_fallback": "Playlist",
        "title_fallback": "Playlist_{id}",
        "err_bad_id": "Could not extract a valid playlist ID from: {raw}",
        "err_no_songs": "No tracks retrieved. Check the playlist URL or provide a valid Cookie.",
        "log_id": "Parsed playlist ID: {id}",
        "log_try": "Fetching full playlist via [{name}]...",
        "log_got": "[{name}] returned {count} tracks",
        "log_fail": "[{name}] request failed: {err}",
        "log_saved": "Success! \"{title}\" ({count} tracks) saved to: {path}",
        "api_classic": "Classic Playlist API",
        "api_musicu": "MusicU Paginated API",
    },
}


def extract_playlist_id(url_or_id: str, lang: str = "zh") -> str:
    """从分享链接、桌面端链接或纯数字 ID 中提取歌单 ID。"""
    text = url_or_id.strip()
    if text.isdigit():
        return text

    parsed = urllib.parse.urlparse(text)
    query = urllib.parse.parse_qs(parsed.query)
    if "id" in query and query["id"]:
        candidate = query["id"][0].strip()
        if candidate.isdigit():
            return candidate

    match = re.search(r"/playlist/(\d+)", text)
    if match:
        return match.group(1)

    raise ValueError(I18N[lang]["err_bad_id"].format(raw=url_or_id))


def format_duration(seconds: int | float | str | None) -> str:
    """将秒数格式化为 MM:SS。"""
    if seconds is None or seconds == "":
        return ""
    if isinstance(seconds, str) and ":" in seconds:
        return seconds.strip()
    try:
        total = int(float(seconds))
        minutes, secs = divmod(total, 60)
        return f"{minutes:02d}:{secs:02d}"
    except (ValueError, TypeError):
        return str(seconds)


def parse_track(item: dict[str, Any]) -> dict[str, str] | None:
    """统一解析单首歌曲元数据。"""
    name = item.get("name") or item.get("songname") or item.get("title")
    if not name:
        return None

    singers_raw = item.get("singer") or []
    if isinstance(singers_raw, list):
        singer_names = [
            str(s.get("name", "")).strip()
            for s in singers_raw
            if isinstance(s, dict) and s.get("name")
        ]
        artist = " / ".join(singer_names)
    else:
        artist = str(singers_raw)

    album_raw = item.get("album")
    if isinstance(album_raw, dict):
        album = str(album_raw.get("name") or album_raw.get("title") or "").strip()
    else:
        album = str(item.get("albumname") or album_raw or "").strip()

    interval = item.get("interval") or item.get("duration")
    mid = str(item.get("mid") or item.get("songmid") or "").strip()
    song_url = f"https://y.qq.com/n/ryqq/songDetail/{mid}" if mid else ""

    return {
        "name": str(name).strip(),
        "artist": artist,
        "album": album,
        "duration": format_duration(interval),
        "url": song_url,
    }


def deduplicate_songs(songs: list[dict[str, str]]) -> list[dict[str, str]]:
    """按 (歌名, 歌手, 专辑) 去重并保持原有顺序。"""
    seen: set[tuple[str, str, str]] = set()
    result: list[dict[str, str]] = []
    for song in songs:
        key = (song["name"], song["artist"], song["album"])
        if key not in seen and song["name"]:
            seen.add(key)
            result.append(song)
    return result


def fetch_via_classic_api(playlist_id: str, cookie: str = "") -> tuple[str, list[dict[str, str]]]:
    """通道 1：请求经典 fcg_ucc_getcdinfo_byids_cp.fcg 接口。"""
    params = urllib.parse.urlencode(
        {
            "type": 1,
            "json": 1,
            "utf8": 1,
            "onlysong": 0,
            "new_format": 1,
            "disstid": playlist_id,
            "format": "json",
            "inCharset": "utf8",
            "outCharset": "utf-8",
            "platform": "yqq.json",
            "needNewCode": 0,
        }
    )
    url = f"https://c.y.qq.com/qzone/fcg-bin/fcg_ucc_getcdinfo_byids_cp.fcg?{params}"
    headers = dict(HEADERS)
    if cookie:
        headers["Cookie"] = cookie

    req = urllib.request.Request(url, headers=headers, method="GET")
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8", errors="replace"))

    cdlist = data.get("cdlist") or []
    if not cdlist:
        return "", []

    info = cdlist[0]
    title = str(info.get("dissname") or "").strip()
    songs: list[dict[str, str]] = []
    for item in info.get("songlist") or []:
        if isinstance(item, dict):
            parsed = parse_track(item)
            if parsed:
                songs.append(parsed)
    return title, deduplicate_songs(songs)


def fetch_via_musicu_api(playlist_id: str, cookie: str = "") -> tuple[str, list[dict[str, str]]]:
    """通道 2：请求 u.y.qq.com/cgi-bin/musicu.fcg 分页接口（每次 50 首）。"""
    title = ""
    all_songs: list[dict[str, str]] = []
    song_begin = 0
    page_size = 50

    headers = {**HEADERS, "Content-Type": "application/json;charset=UTF-8"}
    if cookie:
        headers["Cookie"] = cookie

    while True:
        payload = {
            "comm": {"ct": 24, "cv": 4747474, "uin": "0"},
            "req_0": {
                "module": "music.srfDissInfo.aiDissInfo",
                "method": "UniformGetDissInfo",
                "param": {
                    "disstid": int(playlist_id),
                    "enc_host_uin": "",
                    "tag": 1,
                    "userinfo": 1,
                    "song_begin": song_begin,
                    "song_num": page_size,
                },
            },
        }
        body = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            "https://u.y.qq.com/cgi-bin/musicu.fcg",
            data=body,
            headers=headers,
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))

        req_data = (data.get("req_0") or {}).get("data") or {}
        dirinfo = req_data.get("dirinfo") or {}
        if not title:
            title = str(dirinfo.get("title") or "").strip()

        songlist = req_data.get("songlist") or []
        if not songlist:
            break

        batch_added = 0
        for item in songlist:
            if isinstance(item, dict):
                parsed = parse_track(item)
                if parsed:
                    all_songs.append(parsed)
                    batch_added += 1

        total_num = int(req_data.get("total_song_num") or dirinfo.get("songnum") or 0)
        song_begin += len(songlist)

        if batch_added == 0 or (total_num and song_begin >= total_num) or len(songlist) < page_size:
            break

        time.sleep(random.uniform(0.4, 0.9))

    return title, deduplicate_songs(all_songs)


def export_to_excel(
    playlist_title: str,
    songs: list[dict[str, str]],
    output_path: Path,
    lang: str = "zh",
) -> None:
    """将歌单明细写入格式化的 Excel (.xlsx) 文件。"""
    t = I18N.get(lang, I18N["zh"])
    wb = Workbook()
    ws = wb.active
    safe_sheet_name = re.sub(r"[\\/*?:\[\]]", "_", playlist_title)[:31] or t["sheet_fallback"]
    ws.title = safe_sheet_name

    headers = t["excel_headers"]
    ws.append(headers)

    font_name = "Calibri" if lang == "en" else "Microsoft YaHei"
    header_fill = PatternFill(start_color="1F6E43", end_color="1F6E43", fill_type="solid")
    header_font = Font(name=font_name, size=11, bold=True, color="FFFFFF")
    thin_border = Border(
        left=Side(style="thin", color="D9D9D9"),
        right=Side(style="thin", color="D9D9D9"),
        top=Side(style="thin", color="D9D9D9"),
        bottom=Side(style="thin", color="D9D9D9"),
    )

    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = thin_border
    ws.row_dimensions[1].height = 26

    body_font = Font(name=font_name, size=10, color="222222")
    link_font = Font(name=font_name, size=10, color="0563C1", underline="single")
    zebra_fill = PatternFill(start_color="F7FAF8", end_color="F7FAF8", fill_type="solid")

    for idx, song in enumerate(songs, start=1):
        row_num = idx + 1
        row_values = [
            idx,
            song["name"],
            song["artist"],
            song["album"],
            song["duration"],
            song["url"],
        ]
        ws.append(row_values)

        for col_idx in range(1, len(headers) + 1):
            cell = ws.cell(row=row_num, column=col_idx)
            cell.font = body_font
            cell.border = thin_border
            if idx % 2 == 0:
                cell.fill = zebra_fill

            if col_idx in (1, 5):
                cell.alignment = Alignment(horizontal="center", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center")

        url_cell = ws.cell(row=row_num, column=6)
        if song["url"]:
            url_cell.hyperlink = song["url"]
            url_cell.font = link_font

        ws.row_dimensions[row_num].height = 21

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{max(1, len(songs) + 1)}"

    preset_widths = {1: 8, 2: 34, 3: 24, 4: 28, 5: 10, 6: 46}
    for col_idx, default_width in preset_widths.items():
        max_len = max(
            (len(str(ws.cell(row=r, column=col_idx).value or "")) for r in range(1, len(songs) + 2)),
            default=default_width,
        )
        ws.column_dimensions[get_column_letter(col_idx)].width = min(max(default_width, max_len + 4), 60)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(output_path)


def run_export(
    url_or_id: str,
    output_file: str,
    cookie: str = "",
    lang: str = "zh",
    log: Callable[[str], None] = print,
) -> tuple[str, int, Path]:
    """执行歌单拉取与 Excel 导出核心流程，返回 (歌单标题, 歌曲数, 输出路径)。"""
    t = I18N.get(lang, I18N["zh"])
    playlist_id = extract_playlist_id(url_or_id, lang=lang)
    log(t["log_id"].format(id=playlist_id))

    title, songs = "", []
    for name, fetcher in (
        (t["api_classic"], fetch_via_classic_api),
        (t["api_musicu"], fetch_via_musicu_api),
    ):
        try:
            log(t["log_try"].format(name=name))
            fetched_title, s = fetcher(playlist_id, cookie=cookie)
            log(t["log_got"].format(name=name, count=len(s)))
            if len(s) > len(songs):
                title = fetched_title or title
                songs = s
            if len(songs) > 10:
                break
        except Exception as exc:
            log(t["log_fail"].format(name=name, err=exc))

    if not songs:
        raise RuntimeError(t["err_no_songs"])

    output_path = Path(output_file)
    final_title = title or t["title_fallback"].format(id=playlist_id)
    export_to_excel(final_title, songs, output_path, lang=lang)
    log(t["log_saved"].format(title=final_title, count=len(songs), path=output_path.resolve()))
    return final_title, len(songs), output_path.resolve()


def open_folder(path: Path) -> None:
    """跨平台打开输出文件所在文件夹。"""
    folder = path.parent if path.is_file() or path.suffix else path
    system = platform.system()
    if system == "Windows":
        os.startfile(str(folder))
    elif system == "Darwin":
        subprocess.run(["open", str(folder)], check=False)
    else:
        subprocess.run(["xdg-open", str(folder)], check=False)


def launch_gui() -> None:
    """启动中英双语 Tkinter 经典界面。"""
    state = {"lang": "zh"}

    root = tk.Tk()
    root.geometry("700x520")
    root.minsize(620, 460)

    style = ttk.Style()
    if "vista" in style.theme_names():
        style.theme_use("vista")
    elif "clam" in style.theme_names():
        style.theme_use("clam")

    main_frame = ttk.Frame(root, padding=18)
    main_frame.pack(fill=tk.BOTH, expand=True)

    top_row = ttk.Frame(main_frame)
    top_row.pack(fill=tk.X, pady=(0, 12))

    header_lbl = ttk.Label(top_row, font=("Microsoft YaHei", 14, "bold"))
    header_lbl.pack(side=tk.LEFT)

    lang_btn = ttk.Button(top_row, width=6)
    lang_btn.pack(side=tk.RIGHT)

    url_lbl = ttk.Label(main_frame)
    url_lbl.pack(anchor=tk.W)
    url_row = ttk.Frame(main_frame)
    url_row.pack(fill=tk.X, pady=(4, 10))

    url_var = tk.StringVar()
    ttk.Entry(url_row, textvariable=url_var).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))

    def paste_url() -> None:
        try:
            url_var.set(root.clipboard_get().strip())
        except tk.TclError:
            pass

    paste_btn = ttk.Button(url_row, width=8, command=paste_url)
    paste_btn.pack(side=tk.RIGHT)

    out_lbl = ttk.Label(main_frame)
    out_lbl.pack(anchor=tk.W)
    path_row = ttk.Frame(main_frame)
    path_row.pack(fill=tk.X, pady=(4, 10))

    output_var = tk.StringVar(value=str(Path.cwd() / I18N["zh"]["default_filename"]))
    ttk.Entry(path_row, textvariable=output_var).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))

    def choose_output() -> None:
        t = I18N[state["lang"]]
        selected = filedialog.asksaveasfilename(
            title=t["save_dialog_title"],
            defaultextension=".xlsx",
            initialfile=t["default_filename"],
            filetypes=[(t["excel_filter"], "*.xlsx")],
        )
        if selected:
            output_var.set(selected)

    browse_btn = ttk.Button(path_row, width=9, command=choose_output)
    browse_btn.pack(side=tk.RIGHT)

    cookie_lbl = ttk.Label(main_frame)
    cookie_lbl.pack(anchor=tk.W)
    cookie_var = tk.StringVar()
    ttk.Entry(main_frame, textvariable=cookie_var).pack(fill=tk.X, pady=(4, 12))

    btn_row = ttk.Frame(main_frame)
    btn_row.pack(fill=tk.X, pady=(0, 10))

    last_saved_path: dict[str, Path | None] = {"path": None}

    export_btn = ttk.Button(btn_row, width=18)
    export_btn.pack(side=tk.LEFT, padx=(0, 10))

    open_dir_btn = ttk.Button(
        btn_row,
        width=16,
        state=tk.DISABLED,
        command=lambda: open_folder(last_saved_path["path"]) if last_saved_path["path"] else None,
    )
    open_dir_btn.pack(side=tk.LEFT)

    status_var = tk.StringVar()
    ttk.Label(btn_row, textvariable=status_var, foreground="#1F6E43").pack(side=tk.RIGHT)

    log_lbl = ttk.Label(main_frame)
    log_lbl.pack(anchor=tk.W)
    log_box = scrolledtext.ScrolledText(main_frame, height=12, state=tk.DISABLED, font=("Consolas", 9))
    log_box.pack(fill=tk.BOTH, expand=True, pady=(4, 0))

    def apply_language() -> None:
        t = I18N[state["lang"]]
        root.title(t["win_title"])
        header_lbl.configure(text=t["header"])
        lang_btn.configure(text=t["lang_btn"])
        url_lbl.configure(text=t["url_label"])
        paste_btn.configure(text=t["paste_btn"])
        out_lbl.configure(text=t["out_label"])
        browse_btn.configure(text=t["browse_btn"])
        cookie_lbl.configure(text=t["cookie_label"])
        export_btn.configure(text=t["export_btn"])
        open_dir_btn.configure(text=t["open_dir_btn"])
        log_lbl.configure(text=t["log_label"])
        status_var.set(t["status_ready"])

    def toggle_language() -> None:
        state["lang"] = "en" if state["lang"] == "zh" else "zh"
        apply_language()

    lang_btn.configure(command=toggle_language)
    apply_language()

    def append_log(message: str) -> None:
        def _write() -> None:
            log_box.configure(state=tk.NORMAL)
            log_box.insert(tk.END, message + "\n")
            log_box.see(tk.END)
            log_box.configure(state=tk.DISABLED)

        root.after(0, _write)

    def start_export() -> None:
        lang = state["lang"]
        t = I18N[lang]
        raw_url = url_var.get().strip()
        out_file = output_var.get().strip()
        cookie = cookie_var.get().strip()

        if not raw_url:
            messagebox.showwarning(t["warn_title"], t["warn_no_url"])
            return
        if not out_file:
            messagebox.showwarning(t["warn_title"], t["warn_no_out"])
            return

        export_btn.configure(state=tk.DISABLED)
        open_dir_btn.configure(state=tk.DISABLED)
        status_var.set(t["status_running"])
        log_box.configure(state=tk.NORMAL)
        log_box.delete("1.0", tk.END)
        log_box.configure(state=tk.DISABLED)

        def worker() -> None:
            try:
                title, count, saved = run_export(raw_url, out_file, cookie=cookie, lang=lang, log=append_log)

                def on_success() -> None:
                    last_saved_path["path"] = saved
                    status_var.set(t["status_done"].format(count=count))
                    export_btn.configure(state=tk.NORMAL)
                    open_dir_btn.configure(state=tk.NORMAL)
                    messagebox.showinfo(t["ok_title"], t["ok_msg"].format(title=title, count=count, path=saved))

                root.after(0, on_success)
            except Exception as exc:

                def on_error() -> None:
                    status_var.set(t["status_fail"])
                    export_btn.configure(state=tk.NORMAL)
                    append_log(f"Error: {exc}")
                    messagebox.showerror(t["err_title"], str(exc))

                root.after(0, on_error)

        threading.Thread(target=worker, daemon=True).start()

    export_btn.configure(command=start_export)
    root.mainloop()


def main() -> None:
    if len(sys.argv) == 1:
        launch_gui()
        return

    parser = argparse.ArgumentParser(description="QQMusic Export — Playlist Exporter (.xlsx)")
    parser.add_argument("url", help="QQ Music playlist URL or numeric ID")
    parser.add_argument("-o", "--output", default="qqmusic_export.xlsx", help="Output Excel file path")
    parser.add_argument("--cookie", default="", help="Optional Cookie string")
    parser.add_argument("--lang", choices=["zh", "en"], default="zh", help="Language (zh / en)")
    args = parser.parse_args()

    try:
        run_export(args.url, args.output, cookie=args.cookie, lang=args.lang)
    except Exception as exc:
        print(f"Error: {exc}")


if __name__ == "__main__":
    main()