const api = globalThis.browser || chrome;
// cookies go only to the app on this computer, and only when "Use my login" is ticked
const send = async ({login, ...body}) => {
  if (login) body.cookies = await new Promise(done => chrome.cookies.getAll({url: body.url}, done));
  return fetch("http://127.0.0.1:47615/", {method: "POST", body: JSON.stringify(body)})
    .then(r => r.ok).catch(() => false);
};
api.runtime.onInstalled.addListener(() =>
  api.contextMenus.create({id: "si", title: "Download with SI Downloader", contexts: ["page", "link", "video", "audio"]}));
api.contextMenus.onClicked.addListener(i => {
  const src = i.srcUrl && i.srcUrl.startsWith("http") ? i.srcUrl : null;
  send({url: i.linkUrl || src || i.pageUrl, quality: "Best"});
});
api.runtime.onMessage.addListener((m, s, reply) => { send(m).then(reply); return true; });
