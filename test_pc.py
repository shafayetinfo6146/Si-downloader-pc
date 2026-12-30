import functools, glob, os, socket, subprocess, sys, threading, time, traceback
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright

report = []
def check(name, ok):
    report.append(("✅ " if ok else "❌ ") + name)
    if not ok:
        raise SystemExit(1)

def wait(fn, seconds):
    for _ in range(seconds):
        if fn():
            return True
        time.sleep(1)
    return False

def port_open():
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", 47615)) == 0

os.makedirs("out", exist_ok=True)
os.makedirs("site", exist_ok=True)
app = None
try:
    subprocess.run(["out/SI-Downloader-Setup.exe", "/VERYSILENT", "/SUPPRESSMSGBOXES"], check=True, timeout=300)
    # no person is there to answer "start this download?"; test_ui.py checks that window
    data = os.path.join(os.environ["APPDATA"], "SI Downloader")
    os.makedirs(data, exist_ok=True)
    with open(os.path.join(data, "settings.json"), "w", encoding="utf-8") as f:
        f.write('{"ask_before": false}')
    root = os.path.join(os.environ["LOCALAPPDATA"], "Programs", "SI Downloader")
    check("ইনস্টল হয়েছে", os.path.exists(os.path.join(root, "SIDownloader.exe")))
    app = subprocess.Popen([os.path.join(root, "SIDownloader.exe")])
    check("অ্যাপ চালু হয়েছে", wait(port_open, 60))
    second = subprocess.Popen([os.path.join(root, "SIDownloader.exe")])
    try:
        second.wait(timeout=60)
        closed = True
    except subprocess.TimeoutExpired:
        second.kill()
        closed = False
    check("অ্যাপ দ্বিতীয়বার আলাদা করে খোলে না", closed)
    check("ট্রে আইকন বসে",
          subprocess.run([os.path.join(root, "SIDownloader.exe"), "--check-tray"], timeout=60).returncode == 0)
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\magnet\shell\open\command") as k:
        command = winreg.QueryValueEx(k, "")[0]
    check("magnet লিংক অ্যাপে খোলার জন্য নিবন্ধিত", "SIDownloader.exe" in command and "%1" in command)
    subprocess.run([os.path.join(root, "SIDownloader.exe"),
                    "magnet:?xt=urn:btih:" + "a" * 40 + "&dn=sitest-magnet"], timeout=60)
    listed = lambda: subprocess.run([os.path.join(root, "si-cli.exe"), "list"], capture_output=True, timeout=60).stdout
    check("magnet লিংক খোলা অ্যাপের তালিকায় যায়", wait(lambda: b"magnet:?xt=urn:btih:" in listed(), 30))
    import ctypes
    check("নতুন ডাউনলোডে অগ্রগতির জানালা খোলে",
          wait(lambda: ctypes.windll.user32.FindWindowW(None, "Progress - SI Downloader"), 30))
    dest = os.path.abspath("switch")
    subprocess.run([os.path.join(root, "SIDownloader.exe"), "/d", "http://127.0.0.1:9/never.zip",
                    "/p", dest, "/f", "named.zip", "/a", "/n"], timeout=60)
    check("IDM-এর মতো কমান্ড (/d /p /f /a /n) কাজ করে", wait(lambda: b"never.zip" in listed(), 30))
    # what Narrator and NVDA see, asked through the same Windows interface they use
    from pywinauto import Desktop
    def spoken():
        window = Desktop(backend="uia").window(title="SI Downloader", control_type="Window")
        return [e.element_info.name for e in window.descendants()]
    def readable():
        names = spoken()  # the first question switches accessibility on, so ask until it answers
        return "Add URL" in names and "All downloads" in names \
            and any("never.zip" in n or "magnet:" in n for n in names)
    check("স্ক্রিন রিডার বোতামের নাম আর ডাউনলোডের তালিকা পড়তে পারে", wait(readable, 30))
    check("কমান্ড লাইন অ্যাপের সাথে কথা বলে",
          subprocess.run([os.path.join(root, "si-cli.exe"), "list"], timeout=60).returncode == 0)
    subprocess.run([os.path.join(root, "ffmpeg.exe"), "-y", "-v", "error", "-f", "lavfi", "-i",
                    "testsrc=duration=3:size=640x360", "-pix_fmt", "yuv420p", "site/clip.mp4"], check=True)
    open("site/index.html", "w").write('<title>sitest</title><video src="clip.mp4" width="640" controls></video>')
    class Site(SimpleHTTPRequestHandler):
        def do_GET(self):
            if self.path != "/get?id=5":  # a download whose address says nothing about the file
                return super().do_GET()
            self.send_response(200)
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Disposition", 'attachment; filename="big.iso"')
            self.send_header("Content-Length", str(8 * 1048576))
            self.end_headers()
            try:
                for _ in range(128):
                    self.wfile.write(bytes(65536))
                    time.sleep(0.1)
            except OSError:
                pass
    handler = functools.partial(Site, directory="site")
    web = ThreadingHTTPServer(("127.0.0.1", 8000), handler)
    threading.Thread(target=web.serve_forever, daemon=True).start()
    ext = os.path.join(os.path.expanduser("~"), "SI Downloader Extension")
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context("profile", headless=False,
            args=[f"--disable-extensions-except={ext}", f"--load-extension={ext}"])
        page = ctx.new_page()
        page.goto("http://127.0.0.1:8000/")
        button = page.get_by_text("Download this video")
        button.wait_for(timeout=30000)
        check("ব্রাউজারে এক্সটেনশনের বোতাম এসেছে", True)
        page.locator("video").hover()
        button.click()
        page.get_by_role("button", name="Download", exact=True).click()
        page.get_by_text("Added").wait_for(timeout=10000)
        check("বোতাম থেকে অ্যাপে লিংক গেছে", True)
        page.screenshot(path="out/browser.png")
        target = os.path.join(os.path.expanduser("~"), "Downloads", "Video", "*.mp4")
        check("ভিডিও নেমেছে", wait(lambda: glob.glob(target), 90))
        check("ধরন অনুযায়ী ফোল্ডার তৈরি হয়", all(os.path.isdir(os.path.join(os.path.dirname(os.path.dirname(target)), n))
                                               for n in ("Video", "Music", "Programs", "Compressed", "Documents")))
        history = os.path.join(os.environ["APPDATA"], "SI Downloader", "history.json")
        check("ডাউনলোডের হিসাব রাখা হয়েছে", wait(lambda: os.path.exists(history), 30))
        # let the browser handle downloads its own way, as it does for a person
        ctx.browser.new_browser_cdp_session().send("Browser.setDownloadBehavior", {"behavior": "default"})
        open("site/dl.html", "w").write('<a href="/get?id=5">get</a>')
        page.goto("http://127.0.0.1:8000/dl.html")
        page.get_by_text("get").click()
        check("ব্রাউজারের ISO ডাউনলোড অ্যাপ নিজে থেকে ধরে", wait(lambda: b"big.iso" in listed(), 30))
        ctx.close()
    check("টরেন্ট লাইব্রেরি ইনস্টল করা অ্যাপে চালু হয়",
          subprocess.run([os.path.join(root, "SIDownloader.exe"), "--check-torrent"], timeout=60).returncode == 0)
    check("টরেন্ট ডাউনলোড কাজ করে (ফাইল, পিয়ার, ট্র্যাকার, টুকরোর তথ্যসহ)",
          subprocess.run([sys.executable, "test_torrent.py"], timeout=300).returncode == 0)
    check("নতুন জানালাগুলো, একাধিক কিউ আর ডান-থেকে-বাম কাজ করে",
          subprocess.run([sys.executable, "test_ui.py"], timeout=300).returncode == 0)
    check("FTP ডাউনলোড আর কমান্ডের সুইচ কাজ করে",
          subprocess.run([sys.executable, "test_tools.py"], timeout=300).returncode == 0)
    check("পরীক্ষায় পাওয়া ভুলগুলো আর ফিরে আসেনি",
          subprocess.run([sys.executable, "test_fixes.py"], timeout=300).returncode == 0)
    check("নামানো নতুন ভিডিও-ইঞ্জিন অ্যাপে চালু হয়",
          subprocess.run([os.path.join(root, "SIDownloader.exe"), "--fetch-engine"], timeout=300).returncode == 0 and
          subprocess.run([os.path.join(root, "SIDownloader.exe"), "--check-engine"], timeout=120).returncode == 0)
    check("২৮টা ভাষার সব লেখা আছে", subprocess.run([sys.executable, "test_lang.py"], timeout=60).returncode == 0)
    time.sleep(3)
    from PIL import ImageGrab
    ImageGrab.grab().save("out/app.png")
    # end every copy
    subprocess.run(["taskkill", "/F", "/IM", "SIDownloader.exe"], check=True, timeout=60)
    check("পরীক্ষার জন্য অ্যাপ পুরো বন্ধ হয়েছে", wait(lambda: not port_open(), 30))
    import json
    chosen = os.path.join(os.environ["APPDATA"], "SI Downloader", "settings.json")
    settings = json.load(open(chosen, encoding="utf-8")) if os.path.exists(chosen) else {}
    json.dump({**settings, "language": "ar"}, open(chosen, "w", encoding="utf-8"))
    app = subprocess.Popen([os.path.join(root, "SIDownloader.exe")])
    alive = wait(port_open, 60) and subprocess.run([os.path.join(root, "si-cli.exe"), "list"], timeout=90).returncode == 0
    subprocess.run([os.path.join(root, "SIDownloader.exe"), "/d", "http://127.0.0.1:9/ar.zip", "/a"], timeout=60)
    title = "التقدم - SI Downloader"  # the progress window, named in Arabic
    check("আরবি ভাষায় ডান-থেকে-বাম চেহারায় অ্যাপ চলে",
          alive and wait(lambda: ctypes.windll.user32.FindWindowW(None, title), 30))
    time.sleep(3)
    ImageGrab.grab().save("out/rtl.png")
except BaseException as e:
    if not isinstance(e, SystemExit):
        report.append("❌ " + (str(e).splitlines() or [type(e).__name__])[0][:200])
        traceback.print_exc()
    raise
finally:
    subprocess.run(["taskkill", "/F", "/IM", "SIDownloader.exe"], capture_output=True)
    open("out/report.txt", "w", encoding="utf-8").write("\n\n".join(report) or "Test did not start")
    if app:
        app.kill()
