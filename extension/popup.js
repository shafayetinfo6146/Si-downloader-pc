const api = chrome;  // Firefox supports chrome.* with callbacks too
const $ = (id) => document.getElementById(id);
const tab = (fn) => api.tabs.query({active: true, currentWindow: true}, ([t]) => fn(t));
const send = (url, playlist) => new Promise(done => api.runtime.sendMessage(
  {url, playlist, quality: $("q").value, lang: $("l").value, login: $("c").checked}, done));
// texts follow the browser's language (see _locales)
const t_ = (name, n) => chrome.i18n.getMessage(name, n === undefined ? [] : [String(n)]);
for (const e of document.querySelectorAll("[data-t]")) e.textContent = t_(e.dataset.t);
if (/^(ar|fa|ur|he)/.test(chrome.i18n.getUILanguage())) document.documentElement.dir = "rtl";
const closed = t_("openApp");

$("go").onclick = () => tab(async t => $("out").textContent = await send(t.url, $("p").checked) ? t_("added") : closed);

$("all").onclick = () => tab(t => {
  $("out").textContent = t_("scrolling");
  $("list").textContent = "";
  $("pick").hidden = true;
  api.tabs.sendMessage(t.id, "scan", videos => {
    if (api.runtime.lastError || !videos) { $("out").textContent = t_("reload"); return; }
    $("out").textContent = videos.length ? t_("found", videos.length) : t_("none");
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

$("pick").onclick = async () => {
  const boxes = [...$("list").querySelectorAll("input:checked")];
  $("pick").disabled = true;
  let added = 0;
  for (const b of boxes) {
    if (!await send(b.value, false)) break;
    b.checked = false;
    added++;
  }
  $("pick").disabled = false;
  $("out").textContent = added === boxes.length ? t_("addedCount", added) : closed;
};

chrome.storage.local.get({catch: true}, set => $("k").checked = set.catch);
$("k").onchange = () => chrome.storage.local.set({catch: $("k").checked});
