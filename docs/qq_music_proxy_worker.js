/**
 * QQMusic Export — Cloudflare Worker 跨域代理
 *
 * 作用：GitHub Pages 是纯静态站点，浏览器直连 QQ 音乐接口会被 CORS 拦截。
 *      本 Worker 部署在 Cloudflare 上，替你请求 QQ 音乐接口并把结果以
 *      CORS 允许的方式返回给网页。
 *
 * 接口约定（与 docs/index.html 中的前端保持一致）：
 *   POST /api/fetch
 *   body: { "url": "<歌单ID或链接>", "cookie": "<可选>", "lang": "zh|en" }
 *   返回: { "title": "...", "playlist_id": "...", "count": 123,
 *           "songs": [{ "name","artist","album","duration","url" }] }
 *
 * 部署：Cloudflare Dashboard → Workers 和 Pages → 创建 → Worker →
 *      粘贴本文件全部内容 → 部署 → 复制 https://<名字>.<子域>.workers.dev
 */

const UPSTREAM_HEADERS = {
  'User-Agent':
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 ' +
    '(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
  Referer: 'https://y.qq.com/',
  Origin: 'https://y.qq.com',
};

const CORS_HEADERS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type',
  'Access-Control-Max-Age': '86400',
};

// 每页 50 首（与 core/qqmusic_export.py 一致）
const PAGE_SIZE = 50;
// 免费计划单次请求最多 50 个子请求，留出余量：最多 40 页 = 2000 首
const MAX_PAGES = 40;

function jsonResponse(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: { 'Content-Type': 'application/json; charset=utf-8', ...CORS_HEADERS },
  });
}

function extractPlaylistId(input) {
  const text = String(input || '').trim();
  if (/^\d+$/.test(text)) return text;

  try {
    const u = new URL(text);
    const id = (u.searchParams.get('id') || '').trim();
    if (/^\d+$/.test(id)) return id;
  } catch (_) {
    /* 不是合法 URL，继续用正则兜底 */
  }

  const match = text.match(/\/playlist\/(\d+)/);
  if (match) return match[1];

  throw new Error('无法从输入中识别出有效的歌单 ID，请粘贴歌单链接或纯数字 ID。');
}

function formatDuration(seconds) {
  if (seconds === null || seconds === undefined || seconds === '') return '';
  if (typeof seconds === 'string' && seconds.includes(':')) return seconds.trim();
  const total = parseInt(seconds, 10);
  if (Number.isNaN(total)) return String(seconds);
  const minutes = Math.floor(total / 60);
  const secs = total % 60;
  return `${String(minutes).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
}

function parseTrack(item) {
  const name = item.name || item.songname || item.title;
  if (!name) return null;

  let artist = '';
  const singers = item.singer;
  if (Array.isArray(singers)) {
    artist = singers
      .filter((s) => s && s.name)
      .map((s) => String(s.name).trim())
      .join(' / ');
  } else if (singers) {
    artist = String(singers);
  }

  let album = '';
  if (item.album && typeof item.album === 'object') {
    album = String(item.album.name || item.album.title || '').trim();
  } else {
    album = String(item.albumname || item.album || '').trim();
  }

  const mid = String(item.mid || item.songmid || '').trim();

  return {
    name: String(name).trim(),
    artist,
    album,
    duration: formatDuration(item.interval || item.duration),
    url: mid ? `https://y.qq.com/n/ryqq/songDetail/${mid}` : '',
  };
}

function dedupeSongs(songs) {
  const seen = new Set();
  const result = [];
  for (const song of songs) {
    if (!song || !song.name) continue;
    const key = `${song.name}\u0000${song.artist}\u0000${song.album}`;
    if (seen.has(key)) continue;
    seen.add(key);
    result.push(song);
  }
  return result;
}

/** 通道 1：经典歌单接口 */
async function fetchViaClassicApi(playlistId, cookie) {
  const params = new URLSearchParams({
    type: '1',
    json: '1',
    utf8: '1',
    onlysong: '0',
    new_format: '1',
    disstid: playlistId,
    format: 'json',
    inCharset: 'utf8',
    outCharset: 'utf-8',
    platform: 'yqq.json',
    needNewCode: '0',
  });

  const res = await fetch(
    `https://c.y.qq.com/qzone/fcg-bin/fcg_ucc_getcdinfo_byids_cp.fcg?${params.toString()}`,
    {
      headers: { ...UPSTREAM_HEADERS, ...(cookie ? { Cookie: cookie } : {}) },
      method: 'GET',
    },
  );
  if (!res.ok) throw new Error(`经典接口 HTTP ${res.status}`);

  const data = await res.json();
  const cdlist = data.cdlist || [];
  if (!cdlist.length) return { title: '', songs: [] };

  const info = cdlist[0] || {};
  const songs = (info.songlist || [])
    .filter((item) => item && typeof item === 'object')
    .map(parseTrack)
    .filter(Boolean);

  return { title: String(info.dissname || '').trim(), songs: dedupeSongs(songs) };
}

/** 通道 2：u.y.qq.com 统一网关分页接口 */
async function fetchViaMusicuApi(playlistId, cookie) {
  let title = '';
  let begin = 0;
  const songs = [];

  for (let page = 0; page < MAX_PAGES; page += 1) {
    const payload = {
      comm: { ct: 24, cv: 4747474, uin: '0' },
      req_0: {
        module: 'music.srfDissInfo.aiDissInfo',
        method: 'UniformGetDissInfo',
        param: {
          disstid: Number(playlistId),
          enc_host_uin: '',
          tag: 1,
          userinfo: 1,
          song_begin: begin,
          song_num: PAGE_SIZE,
        },
      },
    };

    const res = await fetch('https://u.y.qq.com/cgi-bin/musicu.fcg', {
      method: 'POST',
      headers: {
        ...UPSTREAM_HEADERS,
        'Content-Type': 'application/json;charset=UTF-8',
        ...(cookie ? { Cookie: cookie } : {}),
      },
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw new Error(`网关接口 HTTP ${res.status}`);

    const data = await res.json();
    const reqData = (data.req_0 && data.req_0.data) || {};
    const dirinfo = reqData.dirinfo || {};

    if (!title) title = String(dirinfo.title || '').trim();

    const songlist = reqData.songlist || [];
    if (!songlist.length) break;

    const before = songs.length;
    for (const item of songlist) {
      if (item && typeof item === 'object') {
        const parsed = parseTrack(item);
        if (parsed) songs.push(parsed);
      }
    }

    const total = Number(reqData.total_song_num || dirinfo.songnum || 0);
    begin += songlist.length;

    if (songs.length === before) break;
    if (total && begin >= total) break;
    if (songlist.length < PAGE_SIZE) break;
  }

  return { title, songs: dedupeSongs(songs) };
}

async function handleFetch(body) {
  const raw = String((body && body.url) || '').trim();
  if (!raw) return jsonResponse({ error: '缺少歌单链接或 ID。' }, 400);

  let playlistId;
  try {
    playlistId = extractPlaylistId(raw);
  } catch (err) {
    return jsonResponse({ error: err.message }, 400);
  }

  const cookie = String((body && body.cookie) || '').trim();

  let title = '';
  let songs = [];
  const errors = [];

  const channels = [
    ['经典接口', fetchViaClassicApi],
    ['网关接口', fetchViaMusicuApi],
  ];

  for (const [name, fetcher] of channels) {
    try {
      const result = await fetcher(playlistId, cookie);
      if (result.songs.length > songs.length) {
        title = result.title || title;
        songs = result.songs;
      }
      if (songs.length > 10) break; // 拿到的记录已经够多，不再尝试下一个通道
    } catch (err) {
      errors.push(`${name}: ${err.message}`);
    }
  }

  if (!songs.length) {
    const detail = errors.length ? `（${errors.join('；')}）` : '';
    return jsonResponse(
      {
        error:
          `未能获取到歌曲数据${detail}。请确认歌单是公开的，或填写 Cookie 后重试；` +
          '若歌单超过 2000 首，建议改用本地 Python 版导出。',
      },
      502,
    );
  }

  return jsonResponse({
    title: title || `歌单_${playlistId}`,
    playlist_id: playlistId,
    count: songs.length,
    songs,
  });
}

export default {
  async fetch(request) {
    const url = new URL(request.url);

    if (request.method === 'OPTIONS') {
      return new Response(null, { status: 204, headers: CORS_HEADERS });
    }

    if (request.method === 'GET') {
      return jsonResponse({
        ok: true,
        service: 'qqmusic-export-proxy',
        usage: 'POST /api/fetch  {"url":"<歌单ID或链接>","cookie":"<可选>"}',
      });
    }

    if (request.method !== 'POST') {
      return jsonResponse({ error: 'Method Not Allowed' }, 405);
    }

    if (url.pathname !== '/api/fetch' && url.pathname !== '/') {
      return jsonResponse({ error: 'Not Found' }, 404);
    }

    let body;
    try {
      body = await request.json();
    } catch (_) {
      return jsonResponse({ error: '请求体必须是合法 JSON。' }, 400);
    }

    try {
      return await handleFetch(body);
    } catch (err) {
      return jsonResponse({ error: `代理内部错误：${err.message}` }, 500);
    }
  },
};
