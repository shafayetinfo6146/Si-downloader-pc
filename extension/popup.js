const api = globalThis.browser || chrome;
const $ = (id) => document.getElementById(id);
$("go").onclick = () => api.tabs.query({active: true, currentWindow: true}, ([t]) =>
  api.runtime.sendMessage({url: t.url, quality: $("q").value, playlist: $("p").checked},
    ok => $("out").textContent = ok ? "Added" : "Open the SI Downloader app first"));
