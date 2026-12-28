// Download button that sits on the video itself; drag it to move it
(() => {
  let box, menu, main, lang, video, offset = {x: 8, y: 8}, dragged = false;
  try { offset = JSON.parse(localStorage.getItem("si-offset")) || offset; } catch {}
  const style = "background:#6d28d9;color:#fff;border:0;border-radius:6px;padding:7px 12px;font:bold 13px sans-serif;cursor:pointer";

  function build() {
    box = document.createElement("div");
    box.id = "si-box";
    box.style.cssText = "position:fixed;z-index:2147483647;display:none";
    main = document.createElement("button");
    main.textContent = "⬇ SI Download";
    main.style.cssText = style;
    menu = document.createElement("div");
    menu.style.cssText = "display:none;flex-direction:column;gap:2px;margin-top:3px;background:#1e1e2e;padding:4px;border-radius:6px";
    lang = document.createElement("select");
    ["", "bn", "en", "hi", "ur", "ar", "es", "fr", "ja", "ko"].forEach(v => lang.add(new Option(v || chrome.i18n.getMessage("audio"), v)));
    menu.append(lang);
    ["Best", "1080", "720", "480", "360", "240", "144", "MP3"].forEach(q => {
      const b = document.createElement("button");
      b.textContent = q;
      b.style.cssText = style;
      b.onclick = () => {
        menu.style.display = "none";
        chrome.runtime.sendMessage({url: location.href, quality: q, lang: lang.value}, ok => {
          main.textContent = ok ? "✓ " + chrome.i18n.getMessage("added") : chrome.i18n.getMessage("openShort");
          setTimeout(() => main.textContent = "⬇ SI Download", 2500);
        });
      };
      menu.append(b);
    });
    main.onclick = () => {
      if (!dragged) menu.style.display = menu.style.display === "none" ? "flex" : "none";
    };
    main.onpointerdown = e => {
      const start = {x: e.clientX - offset.x, y: e.clientY - offset.y}, from = {x: e.clientX, y: e.clientY};
      dragged = false;
      main.setPointerCapture(e.pointerId);
      main.onpointermove = m => {
        if (Math.abs(m.clientX - from.x) + Math.abs(m.clientY - from.y) < 5) return;
        dragged = true;
        offset = {x: m.clientX - start.x, y: m.clientY - start.y};
        place();
      };
      main.onpointerup = () => {
        main.onpointermove = null;
        try { localStorage.setItem("si-offset", JSON.stringify(offset)); } catch {}
      };
    };
    // the site's player must not react to clicks on our button
    ["click", "dblclick", "mousedown", "mouseup", "keydown", "pointerdown"].forEach(n =>
      box.addEventListener(n, e => e.stopPropagation()));
    box.append(main, menu);
  }

  function place() {
    if (!video) return;
    const r = video.getBoundingClientRect();
    if (!video.isConnected || r.width <= 250 || r.bottom < 40 || r.top > innerHeight) { box.style.display = "none"; return; }
    box.style.display = "block";
    const clamp = (v, max) => Math.max(0, Math.min(v, max));
    box.style.left = clamp(r.left + offset.x, innerWidth - 140) + "px";
    box.style.top = clamp(r.top + offset.y, innerHeight - 40) + "px";
  }

  function find() {
    const area = v => { const r = v.getBoundingClientRect(); return r.bottom > 40 && r.top < innerHeight && r.width > 250 ? r.width * r.height : 0; };
    video = [...document.querySelectorAll("video")].filter(area).sort((a, b) => area(b) - area(a))[0];
    if (!video) { if (box) box.style.display = "none"; return; }
    if (!box) build();
    const full = document.fullscreenElement;
    const home = full && full.tagName !== "VIDEO" ? full : document.documentElement;
    if (box.parentNode !== home) home.append(box);
    place();
  }
  setInterval(find, 1000);
  addEventListener("scroll", () => box && place(), true);
  addEventListener("resize", () => box && place());
  document.addEventListener("fullscreenchange", find);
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
