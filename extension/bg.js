const api = globalThis.browser || chrome;
// cookies go only to the app on this computer, and only when "Use my login" is ticked
const send = async ({login, ...body}) => {
  if (login) body.cookies = await new Promise(done => chrome.cookies.getAll({url: body.url}, done));
  return fetch("http://127.0.0.1:47615/", {method: "POST", body: JSON.stringify(body)})
    .then(r => r.ok).catch(() => false);
};
api.runtime.onInstalled.addListener(() =>
  api.contextMenus.create({id: "si", title: chrome.i18n.getMessage("menu"), contexts: ["page", "link", "video", "audio"]}));
api.contextMenus.onClicked.addListener(i => {
  if (i.linkUrl && i.linkUrl.startsWith("magnet:?")) return send({url: i.linkUrl});
  const src = i.srcUrl && i.srcUrl.startsWith("http") ? i.srcUrl : null;
  send({url: i.linkUrl || src || i.pageUrl, quality: "Best"});
});
api.runtime.onMessage.addListener((m, s, reply) => { send(m).then(reply); return true; });

// hand the browser's own downloads to the app; the browser keeps them if the app can't take them
const big = /\.(zip|rar|7z|exe|msi|iso|apk|pdf|docx?|xlsx?|pptx?|mp4|mkv|webm|mp3|m4a|gz|torrent)$/i;
chrome.downloads.onCreated.addListener(item => chrome.storage.local.get({catch: true}, async set => {
  const url = item.finalUrl || item.url;
  if (!set.catch || item.state !== "in_progress" || item.byExtensionId || !/^https?:/.test(url)) return;
  const name = (item.filename || new URL(url).pathname).split("?")[0];
  if (!big.test(name) && !(item.totalBytes > 5 * 1048576)) return;
  const call = (fn) => new Promise(done => chrome.downloads[fn](item.id, () => done(!chrome.runtime.lastError)));
  if (!await call("pause")) return;
  if (await send({url, file: true, referer: item.referrer || ""})) {
    await call("cancel");
    chrome.downloads.erase({id: item.id});
  } else await call("resume");
}));
