"""The window that shows one download while it runs."""
import re, tkinter as tk
from tkinter import ttk
from lang import tr
import rtl


def hidden(url):
    """The address without the password an ftp:// link may carry."""
    return re.sub(r"^(ftps?://[^/:@]+):[^/]*@", r"\1:***@", url, flags=re.I)


def size_text(n):
    if not n:
        return ""
    for unit, step in (("GB", 1073741824), ("MB", 1048576), ("KB", 1024)):
        if n >= step:
            return f"{n / step:.1f} {unit}"
    return f"{int(n)} B"


def time_text(seconds):
    if seconds is None or seconds < 0:
        return ""
    h, rest = divmod(int(seconds), 3600)
    return f"{h}:{rest // 60:02d}:{rest % 60:02d}" if h else f"{rest // 60}:{rest % 60:02d}"


def rate_text(n):
    return size_text(n) + "/s" if n >= 1 else ""


def percent(part, whole):
    return f"{part * 100 / whole:.0f}%" if whole else ""


# tab name -> columns (title, width), and how one raw row turns into text
TABS = {
    "connections": ("Connections", [("#", 40), ("Downloaded", 140), ("Speed", 140), ("Time left", 100)],
                    lambda r: (r[0], size_text(r[1]), rate_text(r[2]), time_text(r[3]))),
    "streams": ("Parts", [("File name", 240), ("Downloaded", 90), ("Size", 90), ("Speed", 90),
                          ("Time left", 70), ("Pieces", 70)],
                lambda r: (r[0], size_text(r[1]), size_text(r[2]), rate_text(r[3]), time_text(r[4]), r[5])),
    "files": ("Files", [("File name", 380), ("Size", 100), ("Done", 70)],
              lambda r: (r[0], size_text(r[1]), percent(r[2], r[1]))),
    "peers": ("Peers", [("Address", 180), ("Program", 160), ("Has", 60), ("Down", 90), ("Up", 90)],
              lambda r: (r[0], r[1], percent(r[2], 1), rate_text(r[3]), rate_text(r[4]))),
    "trackers": ("Trackers", [("Address", 380), ("Status", 180)], lambda r: (r[0], r[1])),
}
KINDS = {"file": ["connections"], "video": ["streams"], "torrent": ["files", "peers", "trackers"]}


class Window:
    def __init__(self, root, item, pause, resume, closed, set_limit=lambda key, kbs: None):
        self.key, self.closed, self.seen_running, self.pieces = item["id"], closed, False, None
        self.top = tk.Toplevel(root)
        self.top.title(tr("Progress") + " - SI Downloader")
        # come up in front, also over the browser, without staying there
        self.top.attributes("-topmost", True)
        self.top.after(600, lambda: self.top.winfo_exists() and self.top.attributes("-topmost", False))
        self.top.geometry("600x460")
        self.top.protocol("WM_DELETE_WINDOW", self.close)
        self.top.bind("<Escape>", lambda e: self.close())
        head = ttk.Frame(self.top, padding=8)
        head.pack(fill="x")
        self.name = ttk.Label(head, wraplength=570)
        self.name.pack(anchor="w")
        self.address = ttk.Label(head, wraplength=570)
        self.address.pack(anchor="w")
        self.summary = ttk.Label(head)
        self.summary.pack(anchor="w", pady=4)
        self.bar = ttk.Progressbar(head, maximum=100)
        self.bar.pack(fill="x")
        own = ttk.Frame(head)
        own.pack(anchor="w", pady=(6, 0))
        ttk.Label(own, text=tr("Speed limit KB/s (0 = none)")).pack(side="left")
        number = ttk.Entry(own, width=8)
        number.insert(0, str(item.get("limit", 0)))
        number.pack(side="left", padx=6)

        def apply_limit(_=None):
            text = str(number.get()).strip()
            if text.isdigit():
                set_limit(self.key, int(text))

        number.bind("<Return>", apply_limit)
        ttk.Button(own, text=tr("Set"), command=apply_limit).pack(side="left")
        buttons = ttk.Frame(self.top, padding=8)
        buttons.pack(side="bottom", fill="x")
        ttk.Button(buttons, text=tr("Close"), command=self.close).pack(side="right", padx=4)
        ttk.Button(buttons, text=tr("Stop"), command=lambda: pause(self.key)).pack(side="right", padx=4)
        ttk.Button(buttons, text=tr("Resume"), command=lambda: resume(self.key)).pack(side="right", padx=4)
        book = ttk.Notebook(self.top)
        book.pack(fill="both", expand=True, padx=8)
        self.tables = {}
        for name in KINDS.get(item["kind"], []):
            title, columns, _ = TABS[name]
            frame = ttk.Frame(book)
            table = ttk.Treeview(frame, columns=[str(n) for n in range(len(columns))], show="headings", height=8)
            for n, (heading, width) in enumerate(columns):
                table.heading(str(n), text=tr(heading))
                table.column(str(n), width=width, stretch=n == 0)
            scroll = ttk.Scrollbar(frame, command=table.yview)
            table.configure(yscrollcommand=scroll.set)
            scroll.pack(side="right", fill="y")
            table.pack(side="left", fill="both", expand=True)
            book.add(frame, text=tr(title))
            self.tables[name] = table
        self.map = None
        if item["kind"] == "torrent":
            self.map = tk.Canvas(book, height=200, background="#dddddd", highlightthickness=0)
            book.add(self.map, text=tr("Pieces"))
        rtl.mirror(self.top)

    def close(self):
        self.top.destroy()
        self.closed(self.key)

    def show(self, item, status, detail):
        running = item["run"] is not None
        self.seen_running = self.seen_running or running
        done = re.match(r"\s*(\d+)%", item["progress"] or "")
        self.bar["value"] = 100 if item["status"] == "Done" else int(done.group(1)) if done else 0
        self.name.configure(text=item["name"] or hidden(item["url"]))
        self.address.configure(text=hidden(item["url"])[:200])
        facts = [status, size_text(item["size"]), item["rate"] if running else "",
                 f"{tr('Time left')}: {item['eta']}" if running and item["eta"] else ""]
        self.summary.configure(text="   ".join(f for f in facts if f))
        detail = detail or {}
        for name, table in self.tables.items():
            if name not in detail:
                continue
            rows = [TABS[name][2](r) for r in detail[name]]
            for n, values in enumerate(rows):
                if table.exists(str(n)):
                    table.item(str(n), values=values)
                else:
                    table.insert("", "end", iid=str(n), values=values)
            for extra in table.get_children()[len(rows):]:
                table.delete(extra)
        if self.map is not None and detail.get("pieces") and detail["pieces"] != self.pieces:
            self.pieces = detail["pieces"]
            self.draw(self.pieces)

    def draw(self, pieces):
        """One square per piece; many pieces share a square, darker when more are here."""
        self.map.delete("all")
        cells, across = min(len(pieces), 600), 40
        for n in range(cells):
            group = pieces[n * len(pieces) // cells:(n + 1) * len(pieces) // cells]
            share = sum(group) / len(group)
            colour = "#6d28d9" if share == 1 else "#b794f4" if share else "#ffffff"
            x, y = 4 + n % across * 14, 4 + n // across * 14
            self.map.create_rectangle(x, y, x + 12, y + 12, fill=colour, outline="#999999")
