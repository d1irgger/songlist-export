/**
 * QQMusic Export — Cloudflare Worker 跨域代理（多平台版）
 *
 * 支持平台：QQ 音乐 / 网易云音乐 / 酷狗音乐
 *
 * 接口约定（与 docs/index.html 前端一致）：
 *   POST /api/fetch
 *   body: { "url": "<歌单ID或链接>", "platform": "qq|netease|kugou", "cookie": "<可选>", "lang": "zh|en" }
 *   返回: { "title": "...", "playlist_id": "...", "platform": "netease", "count": 123,
 *           "songs": [{ "name","artist","album","duration","url" }] }
 *
 * 也支持只传 url（Worker 会自己识别平台，纯数字默认按 QQ 音乐处理）。
 */

const UA =
  'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 ' +
  '(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36';

const CORS_HEADERS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type',
  'Access-Control-Max-Age': '86400',
};

// QQ 音乐：每页 50 首，最多 40 页（免费计划单次最多 50 个子请求）
const QQ_PAGE_SIZE = 50;
const QQ_MAX_PAGES = 40;
// 酷狗：每页 300 首，最多 10 页
const KG_PAGE_SIZE = 300;
const KG_MAX_PAGES = 10;
// 网易云：详情接口每批 500 个 id
const NE_CHUNK = 500;

const PLATFORM_NAMES = { qq: 'QQ 音乐', netease: '网易云', kugou: '酷狗' };

function jsonResponse(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: { 'Content-Type': 'application/json; charset=utf-8', ...CORS_HEADERS },
  });
}

function formatDuration(seconds) {
  if (seconds === null || seconds === undefined || seconds === '') return '';
  if (typeof seconds === 'string' && seconds.includes(':')) return seconds.trim();
  const total = parseInt(seconds, 10);
  if (Number.isNaN(total) || total <= 0) return '';
  const minutes = Math.floor(total / 60);
  const secs = total % 60;
  return `${String(minutes).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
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

/* ---------------------------------- 平台识别 ---------------------------------- */

const PLATFORM_ALIAS = {
  qq: 'qq',
  qqmusic: 'qq',
  netease: 'netease',
  '163': 'netease',
  wyy: 'netease',
  kugou: 'kugou',
  kg: 'kugou',
};

function extractId(raw, platform) {
  const text = String(raw || '').trim();
  if (/^\d{3,}$/.test(text)) return text;

  const patterns =
    {
      qq: [/[?&](?:disstid|id)=(\d+)/i, /\/playlist\/(\d+)/i],
      netease: [/[?&#]id=(\d+)/i, /\/playlist\/(\d+)/i],
      kugou: [/[?&]specialid=(\d+)/i, /\/special\/single\/(\d+)/i, /\/(\d+)\.html/i],
    }[platform] || [];

  for (const re of patterns) {
    const match = text.match(re);
    if (match) return match[1];
  }

  const any = text.match(/(\d{5,})/);
  if (any) return any[1];

  throw new Error('无法从输入中识别出有效的歌单 ID。');
}

function detectPlatform(raw) {
  const text = String(raw || '').trim();
  const lower = text.toLowerCase();

  const prefixed = lower.match(/^(qqmusic|qq|netease|163|wyy|kugou|kg)\s*[:：]\s*(.+)$/);
  if (prefixed) {
    const platform = PLATFORM_ALIAS[prefixed[1]];
    return { platform, id: extractId(prefixed[2].trim(), platform) };
  }

  let platform = 'qq';
  if (lower.includes('music.163.com') || lower.includes('163cn.tv')) platform = 'netease';
  else if (lower.includes('kugou.com')) platform = 'kugou';
  else if (lower.includes('qq.com')) platform = 'qq';

  return { platform, id: extractId(text, platform) };
}

/* ---------------------------------- QQ 音乐 ---------------------------------- */

const QQ_HEADERS = {
  'User-Agent': UA,
  Referer: 'https://y.qq.com/',
  Origin: 'https://y.qq.com',
};

function parseQQTrack(item) {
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

async function qqViaClassicApi(playlistId, cookie) {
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
    { headers: { ...QQ_HEADERS, ...(cookie ? { Cookie: cookie } : {}) } },
  );
  if (!res.ok) throw new Error(`经典接口 HTTP ${res.status}`);

  const data = await res.json();
  const cdlist = data.cdlist || [];
  if (!cdlist.length) return { title: '', songs: [] };

  const info = cdlist[0] || {};
  const songs = (info.songlist || [])
    .filter((item) => item && typeof item === 'object')
    .map(parseQQTrack)
    .filter(Boolean);

  return { title: String(info.dissname || '').trim(), songs: dedupeSongs(songs) };
}

async function qqViaMusicuApi(playlistId, cookie) {
  let title = '';
  let begin = 0;
  const songs = [];

  for (let page = 0; page < QQ_MAX_PAGES; page += 1) {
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
          song_num: QQ_PAGE_SIZE,
        },
      },
    };

    const res = await fetch('https://u.y.qq.com/cgi-bin/musicu.fcg', {
      method: 'POST',
      headers: {
        ...QQ_HEADERS,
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
        const parsed = parseQQTrack(item);
        if (parsed) songs.push(parsed);
      }
    }

    const total = Number(reqData.total_song_num || dirinfo.songnum || 0);
    begin += songlist.length;

    if (songs.length === before) break;
    if (total && begin >= total) break;
    if (songlist.length < QQ_PAGE_SIZE) break;
  }

  return { title, songs: dedupeSongs(songs) };
}

async function fetchFromQQ(playlistId, cookie) {
  let title = '';
  let songs = [];
  const errors = [];

  for (const [name, fetcher] of [
    ['经典接口', qqViaClassicApi],
    ['网关接口', qqViaMusicuApi],
  ]) {
    try {
      const result = await fetcher(playlistId, cookie);
      if (result.songs.length > songs.length) {
        title = result.title || title;
        songs = result.songs;
      }
      if (songs.length > 10) break;
    } catch (err) {
      errors.push(`${name}: ${err.message}`);
    }
  }

  if (!songs.length) throw new Error(`未取到歌曲${errors.length ? `（${errors.join('；')}）` : ''}`);
  return { title, songs };
}

/* --------------------------------- 网易云音乐 -------------------------------- */

function parseNeteaseTrack(track) {
  if (!track || !track.name) return null;
  const artists = track.ar || track.artists || [];
  const album = track.al || track.album || {};
  const ms = track.dt || track.duration || 0;

  return {
    name: String(track.name).trim(),
    artist: artists
      .map((a) => a && a.name)
      .filter(Boolean)
      .join(' / '),
    album: String(album.name || '').trim(),
    duration: formatDuration(Math.round(Number(ms) / 1000)),
    url: track.id ? `https://music.163.com/song?id=${track.id}` : '',
  };
}

async function fetchFromNetease(playlistId, cookie) {
  const headers = {
    'User-Agent': UA,
    Referer: 'https://music.163.com/',
    Cookie: cookie || 'appver=2.0.2; os=pc',
  };

  const res = await fetch(
    `https://music.163.com/api/playlist/detail?id=${encodeURIComponent(playlistId)}`,
    { headers },
  );
  if (!res.ok) throw new Error(`网易云接口 HTTP ${res.status}`);

  const data = await res.json();
  const playlist = data.playlist || data.result || {};
  if (!playlist || (!playlist.name && !playlist.trackIds && !playlist.tracks)) {
    throw new Error(`网易云未返回歌单（code=${data.code ?? '?'}），可能歌单不存在、已删除或被限制。`);
  }

  const title = String(playlist.name || '').trim();
  let tracks = Array.isArray(playlist.tracks) ? playlist.tracks.slice() : [];
  const ids = (playlist.trackIds || []).map((t) => t && t.id).filter(Boolean);

  // 歌单详情接口只带少量歌曲，全量要靠 id 列表再查一次详情
  if (ids.length && tracks.length < ids.length) {
    tracks = [];
    for (let i = 0; i < ids.length; i += NE_CHUNK) {
      const chunk = ids.slice(i, i + NE_CHUNK);
      const url = `https://music.163.com/api/song/detail?ids=${encodeURIComponent(`[${chunk.join(',')}]`)}`;
      const r = await fetch(url, { headers });
      if (!r.ok) throw new Error(`网易云歌曲详情 HTTP ${r.status}`);
      const d = await r.json();
      tracks.push(...(d.songs || []));
    }
  }

  const songs = tracks.map(parseNeteaseTrack).filter(Boolean);
  if (!songs.length) throw new Error('网易云未取到歌曲，请确认歌单公开，或填写 Cookie（MUSIC_U）后重试。');
  return { title, songs: dedupeSongs(songs) };
}

/* ---------------------------------- 酷狗音乐 --------------------------------- */

function parseKugouTrack(item) {
  if (!item) return null;

  let name = String(item.songname || '').trim();
  let artist = String(item.singername || '').trim();
  const filename = String(item.filename || '').trim();

  if (!name && filename) {
    const idx = filename.indexOf(' - ');
    if (idx > 0) {
      const left = filename.slice(0, idx).trim();
      const right = filename.slice(idx + 3).trim();
      if (!artist) artist = left;
      name = right;
    } else {
      name = filename;
    }
  }

  if (!name) return null;

  const hash = String(item.hash || '').trim();

  return {
    name,
    artist,
    album: String(item.album_name || item.remark || '').trim(),
    duration: formatDuration(item.duration),
    url: hash ? `https://www.kugou.com/song/#hash=${hash}` : '',
  };
}

async function fetchFromKugou(playlistId, cookie) {
  const headers = {
    'User-Agent': UA,
    Referer: 'https://www.kugou.com/',
    ...(cookie ? { Cookie: cookie } : {}),
  };

  let title = '';
  try {
    const r = await fetch(
      `https://mobilecdn.kugou.com/api/v3/special/detail?specialid=${playlistId}&version=8000`,
      { headers },
    );
    if (r.ok) {
      const d = await r.json();
      const info = (d && d.data) || {};
      title = String(info.specialname || info.special_name || info.name || '').trim();
    }
  } catch (_) {
    /* 标题拿不到不影响导出 */
  }

  const songs = [];
  let total = 0;

  for (let page = 1; page <= KG_MAX_PAGES; page += 1) {
    const r = await fetch(
      `https://mobilecdn.kugou.com/api/v3/special/song?specialid=${playlistId}` +
        `&page=${page}&pagesize=${KG_PAGE_SIZE}&version=8000`,
      { headers },
    );
    if (!r.ok) throw new Error(`酷狗接口 HTTP ${r.status}`);

    const d = await r.json();
    const info = (d && d.data && d.data.info) || [];
    if (!info.length) break;

    total = Number((d.data && d.data.total) || 0);
    for (const item of info) {
      const parsed = parseKugouTrack(item);
      if (parsed) songs.push(parsed);
    }

    if (total && songs.length >= total) break;
    if (info.length < KG_PAGE_SIZE) break;
  }

  if (!songs.length) {
    throw new Error('酷狗未取到歌曲：目前只支持 specialid 形式的公开歌单，请确认链接/ID。');
  }
  return { title, songs: dedupeSongs(songs) };
}

/* ----------------------------------- 入口 ----------------------------------- */

const FETCHERS = {
  qq: fetchFromQQ,
  netease: fetchFromNetease,
  kugou: fetchFromKugou,
};

async function handleFetch(body) {
  const raw = String((body && body.url) || '').trim();
  if (!raw) return jsonResponse({ error: '缺少歌单链接或 ID。' }, 400);

  let platform = String((body && body.platform) || '').trim().toLowerCase();
  let playlistId;

  try {
    if (PLATFORM_ALIAS[platform]) {
      platform = PLATFORM_ALIAS[platform];
      playlistId = extractId(raw, platform);
    } else {
      const detected = detectPlatform(raw);
      platform = detected.platform;
      playlistId = detected.id;
    }
  } catch (err) {
    return jsonResponse({ error: err.message }, 400);
  }

  const fetcher = FETCHERS[platform];
  if (!fetcher) return jsonResponse({ error: `不支持的平台：${platform}` }, 400);

  const cookie = String((body && body.cookie) || '').trim();
  const name = PLATFORM_NAMES[platform] || platform;

  try {
    const result = await fetcher(playlistId, cookie);
    return jsonResponse({
      title: result.title || `${name}歌单_${playlistId}`,
      playlist_id: playlistId,
      platform,
      count: result.songs.length,
      songs: result.songs,
    });
  } catch (err) {
    return jsonResponse({ error: `${name}解析失败：${err.message}` }, 502);
  }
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
        platforms: ['qq', 'netease', 'kugou'],
        usage:
          'POST /api/fetch  {"url":"<歌单ID或链接>","platform":"qq|netease|kugou","cookie":"<可选>"}',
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
