(() => {
  const api = globalThis.browser || chrome;
  let box;
  setInterval(() => {
    const has = [...document.querySelectorAll("video")].some(v => v.offsetWidth > 250);
    if (!has) { if (box) box.style.display = "none"; return; }
    if (!box) {
      box = document.createElement("div");
      box.style.cssText = "position:fixed;top:80px;right:12px;z-index:2147483647;display:flex;gap:4px";
      const q = document.createElement("select"), b = document.createElement("button");
      ["Best", "1080", "720", "480", "360", "MP3"].forEach(v => q.add(new Option(v, v, false, v === "1080")));
      b.textContent = "⬇ SI Download";
      b.style.cssText = "background:#6d28d9;color:#fff;border:0;border-radius:6px;padding:6px 10px;cursor:pointer";
      b.onclick = () => api.runtime.sendMessage({url: location.href, quality: q.value}, ok => {
        b.textContent = ok ? "✓ Added" : "Open the SI app";
        setTimeout(() => b.textContent = "⬇ SI Download", 2500);
      });
      box.append(q, b);
      document.documentElement.append(box);
    }
    box.style.display = "flex";
  }, 1500);
})();
