// A "Download this video" button on every video, on every site and inside embedded players
(() => {
  // Sites where the address to send is the video's own page, not the media file.
  // Each turns a link into that page's address, or nothing when the link is something else.
  const SITES = {
    "youtube.com": u => {
      const v = u.pathname === "/watch" && u.searchParams.get("v");
      const m = u.pathname.match(/^\/(shorts|embed|live)\/([\w-]{11})/);
      if (m && m[1] === "shorts") return "https://www.youtube.com/shorts/" + m[2];
      return v || m ? "https://www.youtube.com/watch?v=" + (v || m[2]) : null;
    },
    "youtube-nocookie.com": u => SITES["youtube.com"](u),
    "facebook.com": u => {
      const m = u.pathname.match(/\/(?:videos\/(?:[^/]+\/)?|reel\/)(\d+)/);
      const v = /^\/watch\/?$/.test(u.pathname) && u.searchParams.get("v");
      if (m) return u.origin + (u.pathname.includes("/reel/") ? "/reel/" : "/watch/?v=") + m[1];
      return v ? u.origin + "/watch/?v=" + v : null;
    },
    "instagram.com": u => {
      const m = u.pathname.match(/^\/(?:[\w.]+\/)?(p|reel|reels|tv)\/([\w-]+)/);
      return m && m[2] !== "audio" ? `${u.origin}/${m[1] === "reels" ? "reel" : m[1]}/${m[2]}/` : null;
    },
    "x.com": u => {
      const m = u.pathname.match(/^\/(\w+)\/status\/(\d+)/);
      return m ? `${u.origin}/${m[1]}/status/${m[2]}` : null;
    },
    "twitter.com": u => SITES["x.com"](u),
    "tiktok.com": u => {
      const m = u.pathname.match(/^\/@[^/]+\/video\/\d+/);
      return m ? u.origin + m[0] : null;
    }
  };
  const site = Object.keys(SITES).find(h => location.hostname === h || location.hostname.endsWith("." + h));
  const own = raw => {
    try { return SITES[site](new URL(raw, location.href)); } catch { return null; }
  };

  const text = (name) => chrome.i18n.getMessage(name);
  // a light bar over the video with a numbered list under it
  const style = "all:initial;box-sizing:border-box;background:linear-gradient(#f4f8ff,#c9d9f2);color:#14213d;border:1px solid #7f9cc9;border-radius:3px;padding:5px 10px;font:bold 13px sans-serif;cursor:pointer;box-shadow:0 2px 8px #0006;text-align:center";
  const line = "all:initial;display:block;box-sizing:border-box;width:100%;padding:5px 10px;font:12px sans-serif;color:#111;cursor:pointer;white-space:nowrap;overflow:hidden;text-overflow:ellipsis";
  const lists = new Map();  // video page -> what the app says it offers
  let host, main, menu, lang, row, video, offset = {x: 8, y: 8}, dragged = false, mouse = {x: -1, y: -1};
  const closed = new WeakSet();  // videos whose button was dismissed
  try { offset = JSON.parse(localStorage.getItem("si-offset2")) || offset; } catch {}

  const box = v => v.getBoundingClientRect();
  const usable = v => {
    const r = box(v);
    return !closed.has(v) && r.width >= 200 && r.height >= 120 && r.bottom > 40 && r.top < innerHeight - 20 &&
      r.right > 0 && r.left < innerWidth && getComputedStyle(v).visibility !== "hidden";
  };
  const area = v => box(v).width * box(v).height;
  const under = v => { const r = box(v); return mouse.x >= r.left && mouse.x <= r.right && mouse.y >= r.top && mouse.y <= r.bottom; };

  // the page that belongs to this very video; never a neighbour's and never an earlier page's
  function permalink(v) {
    const page = own(location.href);
    if (page && site.startsWith("youtube") && v.closest("#movie_player, #shorts-player")) return page;
    for (let e = v; e && e !== document.body && e !== document.documentElement; e = e.parentElement) {
      const links = [...e.querySelectorAll("a[href]")];
      if (e.matches("a[href]")) links.push(e);
      const found = new Set(links.map(a => own(a.href)).filter(Boolean));
      if (found.size === 1) return [...found][0];
      if (found.size > 1) break;
    }
    const biggest = [...document.querySelectorAll("video")].every(o => o === v || area(o) <= area(v));
    return page && biggest ? page : null;
  }

  // a plain media file we can fetch directly, or "" for streams
  function direct(v) {
    const src = v.currentSrc || v.src || "";
    return /^https?:/.test(src) && !/\.(m3u8|mpd)(\?|#|$)/i.test(src) ? src : "";
  }

  function say(message) {
    main.textContent = message;
    setTimeout(() => main.textContent = "▶ " + text("button"), 3000);
  }

  function send(body) {
    menu.style.display = "none";
    try {
      chrome.runtime.sendMessage({title: document.title, ...body, lang: lang.value}, ok => say(ok ? "✓ " + text("added") : text("openShort")));
    } catch { say(text("reload")); }  // the extension was updated while this page stayed open
  }

  function choose(quality) {
    if (site) {
      const url = permalink(video);
      return url ? send({url, quality}) : (menu.style.display = "none", say(text("openVideo")));
    }
    const src = direct(video);
    if (src && quality !== "MP3") return send({url: src, file: true, quality: "Best", video: true});
    send(src ? {url: src, quality} : {url: location.href, quality, stream: true});
  }

  const megabytes = n => !n ? "" : n >= 1073741824 ? (n / 1073741824).toFixed(2) + " GB" : (n / 1048576).toFixed(1) + " MB";

  // rows: [{quality, name, detail}]
  function show(rows, note) {
    menu.textContent = "";
    if (rows.some(r => r.quality !== "Download")) menu.append(lang);
    if (note) {
      const wait = document.createElement("div");
      wait.textContent = note;
      wait.style.cssText = line + ";color:#667;cursor:default";
      menu.append(wait);
    }
    rows.forEach((r, n) => {
      const b = document.createElement("button");
      b.style.cssText = line;
      b.textContent = `${n + 1}.  ${r.name}    ${r.detail}`;
      b.setAttribute("aria-label", r.quality === "Download" ? text("download") : r.quality);
      b.onmouseenter = () => b.style.background = "#cfe0fb";
      b.onmouseleave = () => b.style.background = "transparent";
      b.onclick = () => choose(r.quality);
      menu.append(b);
    });
  }

  function fill() {
    const url = site ? permalink(video) : null;
    const name = (document.title || "video").replace(/ - YouTube$/, "").slice(0, 40);
    const row = (quality, detail, title = name) => ({quality, name: title, detail});
    if (!site && direct(video)) {
      menu.dataset.url = "";
      return show([row("Download", text("download")), row("MP3", "MP3")]);
    }
    const standard = () => ["Best", "1080", "720", "480", "360", "240", "144", "MP3"].map(q =>
      row(q, q === "MP3" ? "MP3" : q === "Best" ? "MP4 file, best quality" : `MP4 file, quality ${q}p`));
    const real = got => got.list.map(f => row(f.quality, [
      f.quality === "MP3" ? "MP3 file, sound only" : `MP4 file, quality ${f.label}p` +
        (f.label >= 2160 ? " 4K" : f.label >= 720 ? " HD" : ""), megabytes(f.size)].filter(Boolean).join(", "),
      got.title.slice(0, 40)));
    menu.dataset.url = url || "";
    if (url && lists.has(url)) return show(real(lists.get(url)));
    show(standard(), url ? "…" : "");
    if (!url) return;
    try {
      chrome.runtime.sendMessage({list: url}, got => {
        if (got && got.list && got.list.length) lists.set(url, got);
        if (menu.dataset.url !== url) return;  // another video by now
        show(lists.has(url) ? real(lists.get(url)) : standard());
        place();
      });
    } catch { show(standard()); }
  }

  function build() {
    host = document.createElement("div");
    host.id = "si-box";
    host.style.cssText = "all:initial;position:fixed;z-index:2147483647;display:none";
    const root = host.attachShadow({mode: "open"});  // the site's styles cannot reach inside
    row = document.createElement("div");
    row.style.cssText = "display:flex;gap:2px;justify-content:flex-end";
    host.style.width = "max-content";
    main = document.createElement("button");
    main.textContent = "▶ " + text("button");
    main.style.cssText = style;
    const x = document.createElement("button");
    x.textContent = "✕";
    x.title = text("hide");
    x.setAttribute("aria-label", text("hide"));
    x.style.cssText = style;
    x.onclick = () => { closed.add(video); menu.style.display = "none"; find(); };
    row.append(main, x);
    menu = document.createElement("div");
    menu.style.cssText = "display:none;flex-direction:column;margin-top:2px;background:#fff;border:1px solid #8a9bb5;box-shadow:0 4px 14px #0007;padding:3px 0;width:min(430px,80vw);max-height:min(360px,60vh);overflow-y:auto";
    lang = document.createElement("select");
    ["", "bn", "en", "hi", "ur", "ar", "es", "fr", "ja", "ko"].forEach(v => lang.add(new Option(v || text("audio"), v)));
    root.append(row, menu);
    main.onclick = () => {
      if (dragged) return;
      const opening = menu.style.display === "none";
      menu.style.display = opening ? "flex" : "none";
      if (opening) fill();
      place();
    };
    main.onpointerdown = e => {
      const from = {x: e.clientX, y: e.clientY}, was = {...offset};
      dragged = false;
      main.setPointerCapture(e.pointerId);
      main.onpointermove = m => {
        if (Math.abs(m.clientX - from.x) + Math.abs(m.clientY - from.y) < 5) return;
        dragged = true;
        offset = {x: was.x - (m.clientX - from.x), y: was.y + (m.clientY - from.y)};
        place();
      };
      main.onpointerup = () => {
        main.onpointermove = null;
        try { localStorage.setItem("si-offset2", JSON.stringify(offset)); } catch {}
      };
    };
    // the site's player must not react to clicks on our button
    ["click", "dblclick", "mousedown", "mouseup", "keydown", "pointerdown", "pointerup", "touchstart", "touchend"].forEach(n =>
      host.addEventListener(n, e => e.stopPropagation()));
  }

  function place() {  // the video's top right corner
    if (!video || !host) return;
    if (!video.isConnected || !usable(video)) { host.style.display = "none"; return; }
    host.style.display = "block";
    const r = box(video), clamp = (v, max) => Math.max(0, Math.min(v, max));
    host.style.left = clamp(r.right - host.offsetWidth - offset.x, innerWidth - host.offsetWidth) + "px";
    host.style.top = clamp(r.top + offset.y, innerHeight - 40) + "px";
  }

  // switched off for this site (or for the page this frame sits in)
  const hosts = [location.hostname];
  try { hosts.push(new URL([...location.ancestorOrigins].pop()).hostname); } catch {}
  let off = false;
  const store = chrome.storage && chrome.storage.local;
  if (store) {
    const read = () => store.get({off: []}, got => { off = hosts.some(h => got.off.includes(h)); find(); });
    chrome.storage.onChanged.addListener(changes => changes.off && read());
    setTimeout(read);
  }
  addEventListener("click", e => {
    if (e.altKey && e.target.closest && e.target.closest("a[href]")) chrome.runtime.sendMessage({skip: true});
  }, true);

  function find() {
    if (off) { if (host) host.style.display = "none"; return; }
    if (host && menu.style.display !== "none" && video.isConnected && usable(video)) return place();
    const all = [...document.querySelectorAll("video")].filter(usable);
    const next = all.find(under) || all.filter(v => !v.paused).sort((a, b) => area(b) - area(a))[0]
      || all.sort((a, b) => area(b) - area(a))[0];
    if (!next) { if (host) host.style.display = "none"; return; }
    if (!host) build();
    if (next !== video) menu.style.display = "none";
    video = next;
    const full = document.fullscreenElement;
    const home = full && full.tagName !== "VIDEO" ? full : document.documentElement;
    if (host.parentNode !== home) home.append(host);
    place();
  }

  let waiting = 0;
  const soon = () => { if (!waiting) waiting = setTimeout(() => { waiting = 0; find(); }, 120); };
  setInterval(find, 1000);
  addEventListener("mousemove", e => { mouse = {x: e.clientX, y: e.clientY}; soon(); }, true);
  addEventListener("play", soon, true);
  addEventListener("scroll", () => { place(); soon(); }, true);
  addEventListener("resize", place);
  document.addEventListener("fullscreenchange", find);
})();

// "All videos on this page": only what is on the page right now, nothing remembered from earlier pages
(() => {
  if (window !== top) return;  // one answer per tab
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
      // elsewhere: a file link, or a thumbnail that says it is a video (a length, or "video" in its address)
      const thumb = img && new URL(a.href, location.href).origin === location.origin &&
        (/video|watch|clip|\/v\//i.test(new URL(a.href, location.href).pathname) || /\b\d{1,2}:\d\d\b/.test(a.textContent));
      const ok = host ? sites[host].test(a.href) : file.test(a.href) || thumb;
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
  // documents, programs, archives and the large pictures of the page
  const wanted = /\.(zip|rar|7z|tar|gz|iso|exe|msi|apk|pdf|docx?|xlsx?|pptx?|epub|mp3|m4a|flac|mp4|mkv|webm|jpe?g|png|gif|webp)$/i;
  function files() {
    const found = new Map();
    const add = (url, title) => {
      if (/^https?:/.test(url) && found.size < 500 && !found.has(url))
        found.set(url, (title || "").trim().slice(0, 80) || decodeURIComponent(url.split(/[?#]/)[0].split("/").pop()));
    };
    document.querySelectorAll("a[href]").forEach(a => { if (wanted.test(a.href.split(/[?#]/)[0])) add(a.href, a.textContent); });
    document.querySelectorAll("img").forEach(i => { if (i.naturalWidth >= 300 && i.naturalHeight >= 200) add(i.currentSrc || i.src, i.alt); });
    return [...found].map(([url, title]) => ({url, title}));
  }
  chrome.runtime.onMessage.addListener((m, s, reply) => {
    if (m === "files") { reply(files()); return; }
    if (m !== "scan") return;
    scan().then(reply);
    return true;
  });
})();
