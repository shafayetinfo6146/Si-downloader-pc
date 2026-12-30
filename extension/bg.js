const api = globalThis.browser || chrome;
// cookies go only to the app on this computer, and only when "Use my login" is ticked
const post = async ({login, ...body}) => {
  if (login) body.cookies = await new Promise(done => chrome.cookies.getAll({url: body.url}, done));
  return fetch("http://127.0.0.1:47615/", {method: "POST", body: JSON.stringify(body)})
    .then(r => r.ok).catch(() => false);
};
api.runtime.onInstalled.addListener(() =>
  api.contextMenus.create({id: "si", title: chrome.i18n.getMessage("menu"), contexts: ["page", "link", "video", "audio"]}));
api.contextMenus.onClicked.addListener(async i => {
  if (i.linkUrl && i.linkUrl.startsWith("magnet:?")) return post({url: i.linkUrl});
  const src = i.srcUrl && i.srcUrl.startsWith("http") ? i.srcUrl : null;
  const url = i.linkUrl || src || i.pageUrl;
  // a link to a file goes to the file downloader; if it turns out to be a page, read it for a video
  if (big.test(url.split(/[?#]/)[0]) && await post({url, file: true, referer: i.pageUrl})) return true;
  return post({url, quality: "Best"});
});

// Streams (HLS / DASH) each tab has asked for, for players that hide the video behind "blob:".
// Forgotten as soon as the tab goes to another page.
const session = api.storage.session;
let seen = {};
const ready = session ? new Promise(done => session.get({seen: {}}, got => { seen = got.seen; done(); })) : Promise.resolve();
const keep = () => session && session.set({seen});
const forget = tab => ready.then(() => { if (seen[tab]) { delete seen[tab]; keep(); } });
// A page can hold several videos. Each stream is a playlist plus the pieces next to it, so the
// one whose pieces are arriving now is the video that is playing.
const posted = new Set();  // files the browser fetched by sending a form: a plain request would differ
const folder = u => u.split(/[?#]/)[0].replace(/[^/]*$/, "");
api.webRequest.onBeforeRequest.addListener(d => {
  if (d.method === "POST" && (d.type === "main_frame" || d.type === "sub_frame")) posted.add(d.url);
  if (d.tabId < 0) return;
  if (d.type === "main_frame") { forget(d.tabId); return; }
  const playlist = /\.(m3u8|mpd)(\?|#|$)/i.test(d.url);
  if (!playlist && !/\.(ts|m4s|m4a|m4v|aac|cmfv|cmfa|mp4)(\?|#|$)/i.test(d.url)) return;
  ready.then(() => {
    const list = seen[d.tabId] = seen[d.tabId] || [];
    const own = list.filter(s => s.frame === d.frameId && d.url.startsWith(folder(s.url)))
      .sort((a, b) => folder(b.url).length - folder(a.url).length)[0];
    const now = Date.now();
    if (own) {  // a quality list or a piece of a stream we know
      if (!playlist && now - own.last < 1000) return;
      own.last = now;
    } else if (playlist && list.length < 40) list.push({url: d.url, frame: d.frameId, last: now});
    else return;
    keep();
  });
}, {urls: ["http://*/*", "https://*/*"]});
api.tabs.onUpdated.addListener((tab, change) => change.url && forget(tab));
api.tabs.onRemoved.addListener(forget);

// what the button on a video (or the popup) asked for
async function handle({stream, video, ...m}, sender) {
  const tab = sender.tab;
  const web = u => /^https?:/.test(u || "");
  const page = web(sender.url) ? sender.url : tab && tab.url;
  const title = ((tab && tab.title) || "video").slice(0, 80);
  if (!web(m.url) && !(m.url || "").startsWith("magnet:?")) m.url = page;
  if (stream && tab) {
    await ready;
    const list = seen[tab.id] || [];
    const mine = list.filter(s => s.frame === sender.frameId);
    const found = (mine.length ? mine : list).slice().sort((a, b) => b.last - a.last)[0];
    if (found) Object.assign(m, {url: found.url, page, name: title});
  }
  if (video) {  // a plain media file under a player
    const named = /\.(mp4|webm|mkv|mov|m4v|ogv)($|\?)/i.test(m.url);
    if (await post({...m, referer: page, name: named ? "" : title + ".mp4", page})) return true;
    return post({url: page, quality: m.quality, lang: m.lang});  // the file is not open to us: read the page
  }
  return post(m);
}
let skipUntil = 0;  // Alt+click: the next download stays with the browser
api.runtime.onMessage.addListener((m, sender, reply) => {
  if (m.skip) { skipUntil = Date.now() + 15000; return; }
  if (m.list) {
    fetch("http://127.0.0.1:47615/", {method: "POST", body: JSON.stringify(m)})
      .then(r => r.ok ? r.json() : null).then(reply, () => reply(null));
    return true;
  }
  handle(m, sender).then(reply);
  return true;
});

// hand the browser's own downloads to the app; the browser keeps them if the app can't take them
const big = /\.(zip|rar|7z|tar|gz|tgz|bz2|xz|zst|iso|img|dmg|exe|msi|msu|cab|apk|apks|xapk|deb|rpm|bin|pdf|docx?|xlsx?|pptx?|epub|mp4|mkv|webm|avi|mov|m4v|mp3|m4a|flac|wav|torrent)$/i;
const archive = /zip|rar|7z|tar|iso9660|x-msdownload|x-msi|android\.package|octet-stream|bittorrent/i;
async function take(item) {
  const set = await new Promise(done => chrome.storage.local.get({catch: true, off: []}, done));
  const url = item.finalUrl || item.url;
  if (!set.catch || (item.state && item.state !== "in_progress") || item.byExtensionId || !/^https?:/.test(url)) return;
  const given = (item.filename || "").split(/[\\/]/).pop();
  const name = given || new URL(url).pathname;
  const size = Math.max(item.totalBytes || 0, item.fileSize || 0);
  if (!big.test(name) && !archive.test(item.mime || "") && !(size > 5 * 1048576)) return;
  if (Date.now() < skipUntil) { skipUntil = 0; return; }
  const host = u => { try { return new URL(u).hostname; } catch { return ""; } };
  if (set.off.includes(host(item.referrer || url))) return;
  const call = (fn) => new Promise(done => chrome.downloads[fn](item.id, () => done(!chrome.runtime.lastError)));
  if (!await call("pause")) return;
  if (posted.has(item.url)) return void await call("resume");
  // the browser would have sent its cookies for this file, so the app gets the same ones
  const cookies = await new Promise(done => chrome.cookies.getAll({url}, done));
  if (await post({url, file: true, referer: item.referrer || "", name: given, cookies, size: item.totalBytes || 0})) {
    await call("cancel");
    chrome.downloads.erase({id: item.id});
  } else await call("resume");
}
// Chrome tells the real file name (from the server's headers) here; Firefox only has onCreated
if (chrome.downloads.onDeterminingFilename)
  chrome.downloads.onDeterminingFilename.addListener((item, suggest) => { suggest(); take(item); });
else chrome.downloads.onCreated.addListener(take);
