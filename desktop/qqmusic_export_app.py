#!/usr/bin/env python3
"""
QQMusic Export App — Modern Web-UI Desktop & Local Server Edition (现代化界面版)
Repository: https://github.com/d1irgger/qqmusic-export

安装依赖 / Dependencies:
    py -m pip install openpyxl
    （可选，如需独立桌面套壳窗口 / Optional desktop shell）：py -m pip install pywebview
"""

import argparse
import io
import json
import random
import re
import socket
import threading
import time
import urllib.parse
import urllib.request
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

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


HTML_PAGE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>QQMusic Export</title>
  <style>
    :root {
      --bg: #f3f7f4;
      --surface: #ffffff;
      --surface-soft: #f8fbf9;
      --text: #16221b;
      --muted: #5c6d63;
      --border: #dce6e0;
      --accent: #169856;
      --accent-hover: #117d46;
      --accent-soft: #e7f6ee;
      --danger-bg: #fef2f2;
      --danger-text: #b91c1c;
      --success-bg: #ecfdf3;
      --success-text: #166534;
      --warn-bg: #fffbeb;
      --warn-text: #92400e;
      --shadow: 0 8px 24px rgba(15, 39, 26, 0.05);
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: "Inter", "Segoe UI", "Microsoft YaHei", "PingFang SC", system-ui, sans-serif;
      background: radial-gradient(circle at top right, #e6f5ec 0%, var(--bg) 42%);
      color: var(--text);
      min-height: 100vh;
    }
    .container {
      max-width: 1100px;
      margin: 0 auto;
      padding: 28px 20px 48px;
    }
    .header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
      margin-bottom: 20px;
      flex-wrap: wrap;
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 14px;
    }
    .logo {
      width: 44px;
      height: 44px;
      border-radius: 12px;
      background: linear-gradient(135deg, #1bb467, #127c46);
      color: #fff;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 20px;
      font-weight: 700;
      box-shadow: 0 6px 14px rgba(22, 152, 86, 0.25);
      flex-shrink: 0;
    }
    .header h1 {
      margin: 0;
      font-size: 22px;
      letter-spacing: -0.3px;
    }
    .header p {
      margin: 4px 0 0;
      color: var(--muted);
      font-size: 13px;
    }
    .header-right {
      display: flex;
      align-items: center;
      gap: 10px;
    }
    .badge {
      background: var(--accent-soft);
      color: var(--accent);
      font-size: 12px;
      font-weight: 600;
      padding: 6px 12px;
      border-radius: 999px;
      white-space: nowrap;
    }
    .lang-switch {
      display: inline-flex;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 999px;
      padding: 3px;
      gap: 2px;
    }
    .lang-btn {
      height: 28px;
      padding: 0 12px;
      border-radius: 999px;
      border: none;
      background: transparent;
      color: var(--muted);
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
    }
    .lang-btn.active {
      background: var(--accent);
      color: #fff;
    }
    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 20px;
      box-shadow: var(--shadow);
      margin-bottom: 16px;
    }
    .input-row {
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
    }
    .input-wrap {
      flex: 1;
      min-width: 260px;
      display: flex;
      align-items: center;
      border: 1px solid var(--border);
      border-radius: 11px;
      background: var(--surface);
      transition: border-color 0.15s, box-shadow 0.15s;
      padding-right: 6px;
    }
    .input-wrap:focus-within {
      border-color: var(--accent);
      box-shadow: 0 0 0 3px rgba(22, 152, 86, 0.12);
    }
    .input-wrap input {
      flex: 1;
      border: none;
      background: transparent;
      height: 44px;
      padding: 0 14px;
      font-size: 14px;
      outline: none;
      color: var(--text);
    }
    .btn-ghost {
      height: 32px;
      padding: 0 10px;
      border-radius: 8px;
      border: none;
      background: var(--surface-soft);
      color: var(--muted);
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
    }
    .btn-ghost:hover {
      background: #e4ede7;
      color: var(--text);
    }
    input[type="text"].plain-input {
      width: 100%;
      height: 40px;
      padding: 0 14px;
      border: 1px solid var(--border);
      border-radius: 10px;
      font-size: 13px;
      outline: none;
      color: var(--text);
    }
    input[type="text"].plain-input:focus {
      border-color: var(--accent);
    }
    .btn {
      height: 46px;
      padding: 0 20px;
      border: none;
      border-radius: 11px;
      font-size: 14px;
      font-weight: 600;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      transition: background 0.15s, transform 0.08s, opacity 0.15s;
    }
    .btn:active:not(:disabled) { transform: scale(0.99); }
    .btn:disabled {
      opacity: 0.52;
      cursor: not-allowed;
    }
    .btn-primary {
      background: var(--accent);
      color: #fff;
    }
    .btn-primary:hover:not(:disabled) {
      background: var(--accent-hover);
    }
    .btn-secondary {
      height: 38px;
      padding: 0 14px;
      font-size: 13px;
      background: #eef4f0;
      color: var(--text);
      border-radius: 9px;
    }
    .btn-secondary:hover:not(:disabled) {
      background: #dfeae3;
    }
    .spinner {
      width: 14px;
      height: 14px;
      border: 2px solid rgba(255, 255, 255, 0.35);
      border-top-color: #fff;
      border-radius: 50%;
      animation: spin 0.7s linear infinite;
    }
    @keyframes spin { to { transform: rotate(360deg); } }
    .advanced-toggle {
      margin-top: 12px;
      font-size: 13px;
      color: var(--muted);
      cursor: pointer;
      user-select: none;
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }
    .advanced-toggle:hover { color: var(--text); }
    .advanced-box {
      margin-top: 12px;
      display: none;
      gap: 10px;
      flex-direction: column;
    }
    .advanced-box.open { display: flex; }
    .field-label {
      font-size: 12px;
      color: var(--muted);
      margin-bottom: 4px;
      display: block;
    }
    .alert {
      display: none;
      padding: 12px 16px;
      border-radius: 12px;
      font-size: 13px;
      margin-bottom: 16px;
      word-break: break-word;
    }
    .alert.error {
      display: block;
      background: var(--danger-bg);
      color: var(--danger-text);
      border: 1px solid #fecaca;
    }
    .alert.success {
      display: block;
      background: var(--success-bg);
      color: var(--success-text);
      border: 1px solid #bbf7d0;
    }
    .alert.warn {
      display: block;
      background: var(--warn-bg);
      color: var(--warn-text);
      border: 1px solid #fde68a;
    }
    .toolbar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
      margin-bottom: 14px;
    }
    .meta-group {
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 8px;
    }
    .meta-title {
      font-size: 15px;
      font-weight: 700;
    }
    .stat-pill {
      font-size: 12px;
      font-weight: 600;
      padding: 4px 10px;
      border-radius: 999px;
      background: var(--accent-soft);
      color: var(--accent);
      font-variant-numeric: tabular-nums;
    }
    .toolbar-actions {
      display: flex;
      gap: 8px;
      align-items: center;
      flex-wrap: wrap;
    }
    .filter-input {
      height: 38px !important;
      width: 210px !important;
      font-size: 13px !important;
    }
    .table-wrap {
      overflow-x: auto;
      max-height: 470px;
      overflow-y: auto;
      border: 1px solid var(--border);
      border-radius: 12px;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
    }
    thead th {
      position: sticky;
      top: 0;
      background: var(--surface-soft);
      color: var(--muted);
      font-weight: 600;
      text-align: left;
      padding: 12px 14px;
      border-bottom: 1px solid var(--border);
      z-index: 1;
      white-space: nowrap;
    }
    tbody td {
      padding: 10px 14px;
      border-bottom: 1px solid #eff4f1;
      vertical-align: middle;
    }
    tbody tr:hover { background: #f6fbf8; }
    .col-idx, .col-dur {
      text-align: center !important;
      color: var(--muted);
      width: 68px;
      font-variant-numeric: tabular-nums;
    }
    .col-link { width: 80px; text-align: center !important; }
    a.song-link {
      color: var(--accent);
      text-decoration: none;
      font-weight: 600;
    }
    a.song-link:hover { text-decoration: underline; }
    .empty {
      text-align: center;
      padding: 56px 16px;
      color: var(--muted);
      font-size: 14px;
    }
    @media (max-width: 640px) {
      .header { align-items: flex-start; }
      .btn-primary { width: 100%; }
      .filter-input { width: 100% !important; }
    }
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <div class="brand">
        <div class="logo">♫</div>
        <div>
          <h1 data-i18n="appTitle"></h1>
          <p data-i18n="appSubtitle"></p>
        </div>
      </div>
      <div class="header-right">
        <div class="badge" id="modeBadge"></div>
        <div class="lang-switch">
          <button class="lang-btn" data-lang="zh" id="langZhBtn">中文</button>
          <button class="lang-btn" data-lang="en" id="langEnBtn">EN</button>
        </div>
      </div>
    </div>

    <div class="card">
      <div class="input-row">
        <div class="input-wrap">
          <input id="urlInput" type="text" />
          <button class="btn-ghost" id="pasteBtn" type="button"></button>
        </div>
        <button id="fetchBtn" class="btn btn-primary" type="button"></button>
      </div>
      <div class="advanced-toggle" id="advancedToggle"></div>
      <div class="advanced-box" id="advancedBox">
        <div>
          <label class="field-label" for="cookieInput" data-i18n="cookieLabel"></label>
          <input id="cookieInput" class="plain-input" type="text" />
        </div>
      </div>
    </div>

    <div id="alertBox" class="alert"></div>

    <div class="card">
      <div class="toolbar">
        <div class="meta-group" id="playlistMeta"></div>
        <div class="toolbar-actions">
          <input id="filterInput" class="plain-input filter-input" type="text" disabled />
          <button id="exportXlsxBtn" class="btn btn-secondary" type="button" disabled></button>
          <button id="exportTxtBtn" class="btn btn-secondary" type="button" disabled></button>
        </div>
      </div>

      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th class="col-idx" data-i18n="colIdx"></th>
              <th data-i18n="colTitle"></th>
              <th data-i18n="colArtist"></th>
              <th data-i18n="colAlbum"></th>
              <th class="col-dur" data-i18n="colDuration"></th>
              <th class="col-link" data-i18n="colLink"></th>
            </tr>
          </thead>
          <tbody id="songTbody"></tbody>
        </table>
      </div>
    </div>
  </div>

  <script>
    const I18N = {
      zh: {
        htmlLang: "zh-CN",
        docTitle: "QQMusic Export — 歌单明细导出",
        appTitle: "QQMusic Export",
        appSubtitle: "支持手机分享链接、桌面端链接与歌单 ID，一键预览并导出 Excel 或 GoMusic 格式 TXT",
        badgeWeb: "本地 Web 版",
        badgeDesktop: "桌面套壳版（WebView）",
        urlPlaceholder: "粘贴 QQ 音乐歌单链接或纯数字歌单 ID（如 9675313251）...",
        pasteBtn: "粘贴",
        fetchBtn: "解析歌单",
        fetchingBtn: "解析中...",
        advancedToggle: "+ 高级选项：填写 Cookie（公开歌单可留空）",
        cookieLabel: "Cookie（可选，仅私有歌单或接口受限时填写）：",
        cookiePlaceholder: "可选：留空即可",
        noPlaylist: "尚未加载歌单",
        filterPlaceholder: "筛选歌名 / 歌手 / 专辑...",
        exportXlsx: "导出 Excel (.xlsx)",
        exportTxt: "导出 TXT (.txt)",
        exporting: "导出中...",
        colIdx: "序号",
        colTitle: "歌名",
        colArtist: "歌手",
        colAlbum: "专辑",
        colDuration: "时长",
        colLink: "详情",
        viewLink: "查看",
        emptyInitial: "输入歌单链接后点击「解析歌单」即可在此预览曲目明细",
        emptyFiltered: "没有匹配的歌曲记录",
        errNoUrl: "请先输入或粘贴 QQ 音乐歌单链接！",
        errRequest: "请求失败，请检查网络或歌单链接",
        errExport: "导出文件失败",
        savedDesktop: "导出成功！文件已保存至：{path}",
        savedBrowser: "已触发浏览器下载：{file}（按 Ctrl+J 或前往浏览器“下载”文件夹查看）",
        countPill: "共 {n} 首",
        filteredPill: "筛选 {n} 首",
        idPill: "ID: {id}",
      },
      en: {
        htmlLang: "en",
        docTitle: "QQMusic Export",
        appTitle: "QQMusic Export",
        appSubtitle: "Paste a share link, web URL, or playlist ID to preview and export Excel or GoMusic-ready TXT",
        badgeWeb: "Local Web App",
        badgeDesktop: "Desktop WebView",
        urlPlaceholder: "Paste QQ Music playlist URL or numeric ID (e.g. 9675313251)...",
        pasteBtn: "Paste",
        fetchBtn: "Fetch Playlist",
        fetchingBtn: "Fetching...",
        advancedToggle: "+ Advanced: Cookie (optional for public playlists)",
        cookieLabel: "Cookie (optional; only needed for private or restricted playlists):",
        cookiePlaceholder: "Optional — leave blank for public playlists",
        noPlaylist: "No playlist loaded",
        filterPlaceholder: "Filter title / artist / album...",
        exportXlsx: "Export Excel (.xlsx)",
        exportTxt: "Export TXT (.txt)",
        exporting: "Exporting...",
        colIdx: "#",
        colTitle: "Title",
        colArtist: "Artist",
        colAlbum: "Album",
        colDuration: "Duration",
        colLink: "Link",
        viewLink: "Open",
        emptyInitial: "Paste a playlist URL above and click \"Fetch Playlist\" to preview tracks",
        emptyFiltered: "No matching tracks found",
        errNoUrl: "Please enter or paste a QQ Music playlist URL or ID first.",
        errRequest: "Request failed. Please check your network or playlist URL.",
        errExport: "Failed to export file.",
        savedDesktop: "Saved successfully to: {path}",
        savedBrowser: "Download started: {file} (check your browser's Downloads folder or press Ctrl+J)",
        countPill: "{n} tracks",
        filteredPill: "{n} shown",
        idPill: "ID: {id}",
      },
    };

    const urlInput = document.getElementById("urlInput");
    const pasteBtn = document.getElementById("pasteBtn");
    const cookieInput = document.getElementById("cookieInput");
    const fetchBtn = document.getElementById("fetchBtn");
    const exportXlsxBtn = document.getElementById("exportXlsxBtn");
    const exportTxtBtn = document.getElementById("exportTxtBtn");
    const filterInput = document.getElementById("filterInput");
    const playlistMeta = document.getElementById("playlistMeta");
    const songTbody = document.getElementById("songTbody");
    const alertBox = document.getElementById("alertBox");
    const advancedToggle = document.getElementById("advancedToggle");
    const advancedBox = document.getElementById("advancedBox");
    const modeBadge = document.getElementById("modeBadge");
    const langZhBtn = document.getElementById("langZhBtn");
    const langEnBtn = document.getElementById("langEnBtn");

    let currentLang = localStorage.getItem("qqmusic_export_lang") || ((navigator.language || "").toLowerCase().startsWith("zh") ? "zh" : "en");
    let isDesktopShell = false;
    let isFetching = false;
    let currentData = { title: "", playlist_id: "", songs: [] };

    function t(key, vars = {}) {
      let str = (I18N[currentLang] && I18N[currentLang][key]) || I18N.zh[key] || key;
      for (const [k, v] of Object.entries(vars)) {
        str = str.replace(`{${k}}`, v);
      }
      return str;
    }

    function escapeHtml(str) {
      return String(str ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    }

    function showNotice(msg, type = "error") {
      alertBox.textContent = msg;
      alertBox.className = `alert ${type}`;
    }

    function clearNotice() {
      alertBox.textContent = "";
      alertBox.className = "alert";
    }

    function renderMeta(shownCount = null) {
      if (!currentData.songs.length) {
        playlistMeta.innerHTML = `<span class="meta-title" style="color:var(--muted);font-weight:500;">${escapeHtml(t("noPlaylist"))}</span>`;
        return;
      }
      const pills = [
        `<span class="meta-title">${escapeHtml(currentData.title)}</span>`,
        `<span class="stat-pill">${escapeHtml(t("countPill", { n: currentData.count }))}</span>`,
        `<span class="stat-pill" style="background:#eef3f0;color:var(--muted);">${escapeHtml(t("idPill", { id: currentData.playlist_id }))}</span>`,
      ];
      if (shownCount !== null && shownCount !== currentData.count) {
        pills.push(`<span class="stat-pill">${escapeHtml(t("filteredPill", { n: shownCount }))}</span>`);
      }
      playlistMeta.innerHTML = pills.join("");
    }

    function renderTable(songs, isFiltered = false) {
      if (!songs.length) {
        const msg = currentData.songs.length || isFiltered ? t("emptyFiltered") : t("emptyInitial");
        songTbody.innerHTML = `<tr><td colspan="6" class="empty">${escapeHtml(msg)}</td></tr>`;
        return;
      }
      songTbody.innerHTML = songs.map((s, idx) => `
        <tr>
          <td class="col-idx">${idx + 1}</td>
          <td><strong>${escapeHtml(s.name)}</strong></td>
          <td>${escapeHtml(s.artist)}</td>
          <td>${escapeHtml(s.album)}</td>
          <td class="col-dur">${escapeHtml(s.duration)}</td>
          <td class="col-link">${s.url ? `<a class="song-link" href="${escapeHtml(s.url)}" target="_blank" rel="noopener">${escapeHtml(t("viewLink"))}</a>` : "-"}</td>
        </tr>
      `).join("");
    }

    function applyLanguage(lang) {
      currentLang = lang;
      localStorage.setItem("qqmusic_export_lang", lang);
      document.documentElement.lang = t("htmlLang");
      document.title = t("docTitle");

      langZhBtn.classList.toggle("active", lang === "zh");
      langEnBtn.classList.toggle("active", lang === "en");

      document.querySelectorAll("[data-i18n]").forEach(el => {
        el.textContent = t(el.getAttribute("data-i18n"));
      });

      modeBadge.textContent = isDesktopShell ? t("badgeDesktop") : t("badgeWeb");
      urlInput.placeholder = t("urlPlaceholder");
      pasteBtn.textContent = t("pasteBtn");
      if (!isFetching) fetchBtn.textContent = t("fetchBtn");
      advancedToggle.textContent = t("advancedToggle");
      cookieInput.placeholder = t("cookiePlaceholder");
      filterInput.placeholder = t("filterPlaceholder");
      exportXlsxBtn.textContent = t("exportXlsx");
      exportTxtBtn.textContent = t("exportTxt");

      applyFilter();
    }

    function applyFilter() {
      const kw = filterInput.value.trim().toLowerCase();
      if (!kw) {
        renderMeta(null);
        renderTable(currentData.songs, false);
        return;
      }
      const filtered = currentData.songs.filter(s =>
        (s.name || "").toLowerCase().includes(kw) ||
        (s.artist || "").toLowerCase().includes(kw) ||
        (s.album || "").toLowerCase().includes(kw)
      );
      renderMeta(filtered.length);
      renderTable(filtered, true);
    }

    async function safeReadJson(res) {
      const text = await res.text();
      try {
        return JSON.parse(text);
      } catch (_) {
        throw new Error(`HTTP ${res.status}: ${text.slice(0, 120) || "Unexpected response"}`);
      }
    }

    window.addEventListener("pywebviewready", () => {
      isDesktopShell = true;
      modeBadge.textContent = t("badgeDesktop");
    });

    langZhBtn.addEventListener("click", () => applyLanguage("zh"));
    langEnBtn.addEventListener("click", () => applyLanguage("en"));
    advancedToggle.addEventListener("click", () => advancedBox.classList.toggle("open"));
    filterInput.addEventListener("input", applyFilter);

    pasteBtn.addEventListener("click", async () => {
      try {
        const text = await navigator.clipboard.readText();
        if (text) urlInput.value = text.trim();
      } catch (_) {
        urlInput.focus();
      }
    });

    urlInput.addEventListener("keydown", (e) => {
      if (e.key === "Enter") fetchBtn.click();
    });

    fetchBtn.addEventListener("click", async () => {
      const url = urlInput.value.trim();
      if (!url) {
        showNotice(t("errNoUrl"), "error");
        return;
      }
      clearNotice();
      isFetching = true;
      fetchBtn.disabled = true;
      fetchBtn.innerHTML = `<span class="spinner"></span>${escapeHtml(t("fetchingBtn"))}`;
      exportXlsxBtn.disabled = true;
      exportTxtBtn.disabled = true;

      try {
        const res = await fetch("/api/fetch", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ url, cookie: cookieInput.value.trim(), lang: currentLang }),
        });
        const data = await safeReadJson(res);
        if (!res.ok) throw new Error(data.error || t("errRequest"));

        currentData = data;
        filterInput.value = "";
        filterInput.disabled = false;
        const hasSongs = data.count > 0;
        exportXlsxBtn.disabled = !hasSongs;
        exportTxtBtn.disabled = !hasSongs;
        applyFilter();
      } catch (err) {
        showNotice(err.message || t("errRequest"), "error");
      } finally {
        isFetching = false;
        fetchBtn.disabled = false;
        fetchBtn.textContent = t("fetchBtn");
      }
    });

    async function exportPlaylist(format, btn, labelKey) {
      if (!currentData.songs.length) return;
      clearNotice();
      exportXlsxBtn.disabled = true;
      exportTxtBtn.disabled = true;
      btn.textContent = t("exporting");

      try {
        if (window.pywebview && window.pywebview.api && window.pywebview.api.save_file) {
          const result = await window.pywebview.api.save_file(
            currentData.title,
            currentData.songs,
            format,
            currentLang
          );
          if (result && result.cancelled) return;
          if (result && result.error) throw new Error(result.error);
          if (result && result.saved_path) {
            showNotice(t("savedDesktop", { path: result.saved_path }), "success");
            return;
          }
        }

        const res = await fetch("/api/export", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            title: currentData.title,
            songs: currentData.songs,
            format,
            lang: currentLang,
          }),
        });
        if (!res.ok) {
          const err = await safeReadJson(res).catch(() => ({ message: t("errExport") }));
          throw new Error(err.error || err.message || t("errExport"));
        }
        const blob = await res.blob();
        const downloadUrl = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = downloadUrl;
        const safeBase = (currentData.title || "qqmusic_export").replace(/[\\/*?:"<>|]/g, "_");
        const filename = `${safeBase}.${format}`;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        a.remove();
        URL.revokeObjectURL(downloadUrl);
        showNotice(t("savedBrowser", { file: filename }), "success");
      } catch (err) {
        showNotice(err.message || t("errExport"), "error");
      } finally {
        exportXlsxBtn.disabled = false;
        exportTxtBtn.disabled = false;
        btn.textContent = t(labelKey);
      }
    }

    exportXlsxBtn.addEventListener("click", () => exportPlaylist("xlsx", exportXlsxBtn, "exportXlsx"));
    exportTxtBtn.addEventListener("click", () => exportPlaylist("txt", exportTxtBtn, "exportTxt"));

    applyLanguage(currentLang);
  </script>
</body>
</html>
"""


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

    raise ValueError(
        "Invalid playlist URL or ID." if lang == "en" else "无法从输入中解析出有效的歌单 ID，请检查链接格式。"
    )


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


def fetch_playlist_data(url_or_id: str, cookie: str = "", lang: str = "zh") -> dict[str, Any]:
    """拉取歌单完整数据。"""
    playlist_id = extract_playlist_id(url_or_id, lang=lang)
    title, songs = "", []

    for fetcher in (fetch_via_classic_api, fetch_via_musicu_api):
        try:
            t, s = fetcher(playlist_id, cookie=cookie)
            if len(s) > len(songs):
                title = t or title
                songs = s
            if len(songs) > 10:
                break
        except Exception:
            continue

    if not songs:
        raise RuntimeError(
            "No tracks retrieved. Check the playlist URL or provide a Cookie."
            if lang == "en"
            else "未能获取到歌曲数据，请检查歌单链接是否有效或尝试填入 Cookie。"
        )

    fallback_title = f"Playlist_{playlist_id}" if lang == "en" else f"歌单_{playlist_id}"
    return {
        "playlist_id": playlist_id,
        "title": title or fallback_title,
        "count": len(songs),
        "songs": songs,
    }


def build_excel_bytes(playlist_title: str, songs: list[dict[str, str]], lang: str = "zh") -> bytes:
    """在内存中生成格式化的 Excel (.xlsx) 字节流。"""
    wb = Workbook()
    ws = wb.active
    fallback_sheet = "Playlist" if lang == "en" else "歌单明细"
    safe_sheet_name = re.sub(r"[\\/*?:\[\]]", "_", playlist_title)[:31] or fallback_sheet
    ws.title = safe_sheet_name

    headers = (
        ["#", "Title", "Artist", "Album", "Duration", "Link"]
        if lang == "en"
        else ["序号", "歌名", "歌手", "专辑", "时长", "歌曲链接"]
    )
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
            song.get("name", ""),
            song.get("artist", ""),
            song.get("album", ""),
            song.get("duration", ""),
            song.get("url", ""),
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
        if song.get("url"):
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

    buffer = io.BytesIO()
    wb.save(buffer)
    return buffer.getvalue()


def build_txt_bytes(playlist_title: str, songs: list[dict[str, str]]) -> bytes:
    """生成与 GoMusic 一致的纯文本 (.txt)：无表头、无序号，每行「歌名 - 歌手」。"""
    lines: list[str] = []
    for song in songs:
        name = (song.get("name") or "").strip()
        artist = (song.get("artist") or "").strip()
        if not name:
            continue
        lines.append(f"{name} - {artist}" if artist else name)

    return ("\n".join(lines) + ("\n" if lines else "")).encode("utf-8")


class DesktopApi:
    """供 pywebview 桌面套壳窗口调用的原生保存接口。"""

    def __init__(self) -> None:
        self._window: Any = None

    def save_file(
        self,
        title: str,
        songs: list[dict[str, str]],
        export_format: str = "xlsx",
        lang: str = "zh",
    ) -> dict[str, Any]:
        import webview  # type: ignore

        fmt = (export_format or "xlsx").lower()
        safe_base = re.sub(r'[\\/*?:"<>|]', "_", title or "qqmusic_export")
        default_dir = Path.home() / "Desktop"
        if not default_dir.exists():
            default_dir = Path.cwd()

        if fmt == "txt":
            file_types = ("Text Files (*.txt)",) if lang == "en" else ("文本文件 (*.txt)",)
            file_bytes = build_txt_bytes(title, songs)
        else:
            fmt = "xlsx"
            file_types = ("Excel Workbook (*.xlsx)",) if lang == "en" else ("Excel 工作簿 (*.xlsx)",)
            file_bytes = build_excel_bytes(title, songs, lang=lang)

        dialog_type = webview.FileDialog.SAVE if hasattr(webview, "FileDialog") else webview.SAVE_DIALOG
        selected = self._window.create_file_dialog(
            dialog_type,
            directory=str(default_dir),
            save_filename=f"{safe_base}.{fmt}",
            file_types=file_types,
        )
        if not selected:
            return {"cancelled": True}

        target = Path(selected[0] if isinstance(selected, (list, tuple)) else selected)
        if target.suffix.lower() != f".{fmt}":
            target = target.with_suffix(f".{fmt}")

        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(file_bytes)
        return {"saved_path": str(target.resolve())}


class PlaylistWebHandler(BaseHTTPRequestHandler):
    """处理前端页面与 REST API 请求。"""

    def log_message(self, format: str, *args: Any) -> None:
        return

    def _send_json(self, status: int, payload: dict[str, Any]) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _read_json_body(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        return json.loads(raw.decode("utf-8"))

    def do_GET(self) -> None:
        if self.path in ("/", "/index.html"):
            body = HTML_PAGE.encode("utf-8")
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        self.send_error(HTTPStatus.NOT_FOUND, "Not Found")

    def do_POST(self) -> None:
        if self.path == "/api/fetch":
            try:
                req = self._read_json_body()
                lang = str(req.get("lang") or "zh")
                data = fetch_playlist_data(req.get("url", ""), cookie=req.get("cookie", ""), lang=lang)
                self._send_json(HTTPStatus.OK, data)
            except Exception as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
            return

        if self.path == "/api/export":
            try:
                req = self._read_json_body()
                title = str(req.get("title") or "qqmusic_export")
                songs = req.get("songs") or []
                export_format = str(req.get("format") or "xlsx").lower()
                lang = str(req.get("lang") or "zh")
                if not isinstance(songs, list) or not songs:
                    raise ValueError("No tracks to export." if lang == "en" else "没有可导出的歌曲数据")

                safe_base = re.sub(r'[\\/*?:"<>|]', "_", title)
                if export_format == "txt":
                    file_bytes = build_txt_bytes(title, songs)
                    content_type = "text/plain; charset=utf-8"
                    fallback_name = "qqmusic_export.txt"
                    encoded_name = urllib.parse.quote(f"{safe_base}.txt")
                elif export_format == "xlsx":
                    file_bytes = build_excel_bytes(title, songs, lang=lang)
                    content_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    fallback_name = "qqmusic_export.xlsx"
                    encoded_name = urllib.parse.quote(f"{safe_base}.xlsx")
                else:
                    raise ValueError(f"Unsupported format: {export_format}")

                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", content_type)
                self.send_header(
                    "Content-Disposition",
                    f"attachment; filename=\"{fallback_name}\"; filename*=UTF-8''{encoded_name}",
                )
                self.send_header("Content-Length", str(len(file_bytes)))
                self.end_headers()
                self.wfile.write(file_bytes)
            except Exception as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
            return

        self.send_error(HTTPStatus.NOT_FOUND, "Not Found")


def find_free_port(preferred: int = 8765) -> int:
    """优先使用指定端口，若被占用则自动分配可用端口。"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        if s.connect_ex(("127.0.0.1", preferred)) != 0:
            return preferred
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def main() -> None:
    parser = argparse.ArgumentParser(description="QQMusic Export App (Python Backend + Modern Web UI)")
    parser.add_argument("--host", default="127.0.0.1", help="Bind host (use 0.0.0.0 for server deployment)")
    parser.add_argument("--port", type=int, default=8765, help="Server port (default: 8765)")
    parser.add_argument("--web", action="store_true", help="Force browser mode instead of desktop WebView")
    args = parser.parse_args()

    port = args.port if args.host != "127.0.0.1" else find_free_port(args.port)
    server = ThreadingHTTPServer((args.host, port), PlaylistWebHandler)
    app_url = f"http://127.0.0.1:{port}"

    threading.Thread(target=server.serve_forever, daemon=True).start()

    if not args.web:
        try:
            import webview  # type: ignore

            api = DesktopApi()
            print(f"Desktop WebView started: {app_url}")
            window = webview.create_window(
                "QQMusic Export",
                app_url,
                width=1080,
                height=760,
                js_api=api,
            )
            api._window = window
            webview.start()
            server.shutdown()
            return
        except ImportError:
            pass

    print(f"Web server running at: {app_url}")
    webbrowser.open(app_url)

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nServer stopped.")
        server.shutdown()


if __name__ == "__main__":
    main()