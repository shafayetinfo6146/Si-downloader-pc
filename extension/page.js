(() => {
  const api = chrome;  // Firefox supports chrome.* with callbacks too
  let box;
  setInterval(() => {
    const has = [...document.querySelectorAll("video")].some(v => v.offsetWidth > 250);
    if (!has) { if (box) box.style.display = "none"; return; }
    if (!box) {
      box = document.createElement("div");
      box.style.cssText = "position:fixed;top:80px;right:12px;z-index:2147483647;display:flex;gap:4px";
      const q = document.createElement("select"), b = document.createElement("button");
      ["Best", "1080", "720", "480", "360", "MP3"].forEach(v => q.add(new Option(v, v, false, v === "1080")));
      const lang = document.createElement("select");
      ["", "bn", "en", "hi", "ur", "ar", "es", "fr", "ja", "ko"].forEach(v => lang.add(new Option(v || "Audio", v)));
      b.textContent = "⬇ SI Download";
      b.style.cssText = "background:#6d28d9;color:#fff;border:0;border-radius:6px;padding:6px 10px;cursor:pointer";
      b.onclick = () => api.runtime.sendMessage({url: location.href, quality: q.value, lang: lang.value}, ok => {
        b.textContent = ok ? "✓ Added" : "Open the SI app";
        setTimeout(() => b.textContent = "⬇ SI Download", 2500);
      });
      box.append(q, lang, b);
      document.documentElement.append(box);
    }
    box.style.display = "flex";
  }, 1500);
})();

// "All videos on this page": only what is on the page right now, nothing remembered from earlier pages
(() => {
  const sites = {
    "youtube.com": /\/(watch\?(.*&)?v=|shorts\/)[\w-]{11}/,
    "facebook.com": /\/(videos\/|reel\/|watch\/?\?(.*&)?v=)/,
    "instagram.com": /\/(reel|reels|p|tv)\/[\w-]+/
  };
  const file = /\.(mp4|webm|mkv|mov|m3u8)(\?|$)/i;
  function collect(found) {
    const host = Object.keys(sites).find(h => location.hostname === h || location.hostname.endsWith("." + h));
    const add = (raw, title) => {
      let u;
      try { u = new URL(raw, location.href); } catch { return; }
      if (!/^https?:$/.test(u.protocol)) return;
      u.hash = "";
      if (host === "youtube.com" && u.pathname === "/watch") u.search = "?v=" + u.searchParams.get("v");
      if (u.href === location.href.split("#")[0] && !file.test(u.href)) return;
      title = (title || "").trim().replace(/\s+/g, " ").slice(0, 90);
      if (found.size < 500 && (!found.has(u.href) || (!found.get(u.href) && title))) found.set(u.href, title);
    };
    const shown = e => e.getClientRects().length > 0 && getComputedStyle(e).visibility !== "hidden";
    document.querySelectorAll("a[href]").forEach(a => {
      if (!shown(a)) return;
      const img = a.querySelector("img, video, picture");
      const ok = host ? sites[host].test(a.href) : file.test(a.href) || (img && new URL(a.href, location.href).origin === location.origin && new URL(a.href, location.href).pathname !== "/");
      if (ok) add(a.href, a.title || a.getAttribute("aria-label") || (img && img.alt) || a.textContent);
    });
    document.querySelectorAll("video, video source").forEach(v => { if (file.test(v.src)) add(v.src, document.title); });
  }
  async function scan() {
    const found = new Map(), start = scrollY, address = location.href;
    for (let i = 0; i < 60 && location.href === address; i++) {
      collect(found);
      const before = scrollY;
      scrollBy(0, innerHeight * 0.9);
      await new Promise(r => setTimeout(r, 350));
      if (scrollY === before) break;
    }
    if (location.href !== address) return [];
    collect(found);
    scrollTo(0, start);
    return [...found].map(([url, title]) => ({url, title}));
  }
  chrome.runtime.onMessage.addListener((m, s, reply) => {
    if (m !== "scan") return;
    scan().then(reply);
    return true;
  });
})();
