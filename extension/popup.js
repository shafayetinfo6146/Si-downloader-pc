const api = chrome;  // Firefox supports chrome.* with callbacks too
const $ = (id) => document.getElementById(id);
const tab = (fn) => api.tabs.query({active: true, currentWindow: true}, ([t]) => fn(t));
const send = (url, playlist, extra) => new Promise(done => api.runtime.sendMessage(
  {url, playlist, quality: $("q").value, lang: $("l").value, login: $("c").checked, ...extra}, done));
let listed = {};  // what to add to each link picked from the list
// texts follow the browser's language (see _locales)
const t_ = (name, n) => chrome.i18n.getMessage(name, n === undefined ? [] : [String(n)]);
for (const e of document.querySelectorAll("[data-t]")) e.textContent = t_(e.dataset.t);
if (/^(ar|fa|ur|he)/.test(chrome.i18n.getUILanguage())) document.documentElement.dir = "rtl";
const closed = t_("openApp");

$("go").onclick = () => tab(async t => $("out").textContent = await send(t.url, $("p").checked) ? t_("added") : closed);

const list = (message, wait, empty, extra) => tab(t => {
  $("out").textContent = wait;
  $("list").textContent = "";
  $("pick").hidden = true;
  api.tabs.sendMessage(t.id, message, videos => {
    if (api.runtime.lastError || !videos) { $("out").textContent = t_("reload"); return; }
    $("out").textContent = videos.length ? t_("found", videos.length) : empty;
    listed = extra(t);
    for (const v of videos) {
      const row = document.createElement("label"), box = document.createElement("input");
      row.style.display = "block";
      box.type = "checkbox";
      box.checked = true;
      box.value = v.url;
      row.append(box, " " + (v.title || v.url));
      row.title = v.url;
      $("list").append(row);
    }
    $("pick").hidden = !videos.length;
  });
});

$("all").onclick = () => list("scan", t_("scrolling"), t_("none"), () => ({}));
$("files").onclick = () => list("files", "...", t_("noFiles"), t => ({file: true, referer: t.url}));

$("pick").onclick = async () => {
  const boxes = [...$("list").querySelectorAll("input:checked")];
  $("pick").disabled = true;
  let added = 0;
  for (const b of boxes) {
    if (!await send(b.value, false, listed)) break;
    b.checked = false;
    added++;
  }
  $("pick").disabled = false;
  $("out").textContent = added === boxes.length ? t_("addedCount", added) : closed;
};

chrome.storage.local.get({catch: true}, set => $("k").checked = set.catch);
$("k").onchange = () => chrome.storage.local.set({catch: $("k").checked});

tab(t => {
  let host = "";
  try { host = new URL(t.url).hostname; } catch {}
  chrome.storage.local.get({off: []}, set => $("o").checked = set.off.includes(host));
  $("o").onchange = () => chrome.storage.local.get({off: []}, set => {
    const off = set.off.filter(h => h !== host);
    if ($("o").checked && host) off.push(host);
    chrome.storage.local.set({off});
  });
});
