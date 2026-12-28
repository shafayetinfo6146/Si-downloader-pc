"""The main window."""
import datetime, json, os, platform, subprocess, sys, threading, tkinter as tk, urllib.parse, webbrowser
from tkinter import filedialog, messagebox, simpledialog, ttk
import engine, manager, paths, progress, rtl, schedule, tray, vault
import lang as languages
from lang import tr

COLUMNS = [("name", "File name", 220), ("q", "Q", 30), ("size", "Size", 70), ("status", "Status", 140),
           ("eta", "Time left", 70), ("rate", "Transfer rate", 90), ("added", "Added", 90)]


def size_text(n):
    return "" if not n else f"{n / 1073741824:.2f} GB" if n >= 1073741824 else f"{n / 1048576:.1f} MB"


def status_text(item):
    if item["status"] == "Downloading":
        return item["progress"]
    if item["status"] == "Failed":
        return tr("Failed") + ": " + item["note"]
    if item["status"] == "Duplicate":
        return tr("Already downloaded")
    if item["status"] == "Done" and item["note"]:
        return tr("Done") + " " + item["note"]
    return tr(item["status"])


AFTER_NAMES = {"nothing": "Nothing", "shutdown": "Shut down", "sleep": "Sleep", "hibernate": "Hibernate",
               "exit": "Exit"}
THEMES = ["Same as Windows", "Light", "Dark"]
SHORTCUTS = [("Ctrl+N / Ctrl+V", "Add URL"), ("Enter", "Open / Progress"), ("Ctrl+R", "Resume"), ("Ctrl+S", "Stop"),
             ("Delete", "Delete"), ("Ctrl+A", "Select all"), ("Ctrl+Up / Ctrl+Down", "Move up / Move down"),
             ("Shift+F10", "Right-click menu"), ("Ctrl+O", "Open folder"), ("Ctrl+P", "Options"),
             ("Ctrl+T", "Scheduler"), ("Tab / Shift+Tab", "Move between parts"), ("Esc", "Close a window"),
             ("Ctrl+Q", "Quit")]


def windows_is_dark():
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                            r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize") as key:
            return winreg.QueryValueEx(key, "AppsUseLightTheme")[0] == 0
    except (ImportError, OSError):
        return False


def open_path(path):
    """Opens a file or folder with whatever the system uses for it."""
    if hasattr(os, "startfile"):
        os.startfile(path)
    else:
        subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", path])


def keys(win, ok=None):
    """Esc closes a window; Enter does its main action. Call once the window is built."""
    rtl.mirror(win)
    win.bind("<Escape>", lambda e: win.destroy())
    if ok:
        win.bind("<Return>", lambda e: ok())


def run(core):
    data = os.path.dirname(core.HISTORY)
    settings_file = os.path.join(data, "settings.json")
    settings = {"theme": "", "dark": False, "limit": 0, "parallel": 1, "folder": core.folder,
                "connections": 8, "limit_active_only": False, "language": languages.system(), "hidden": [], "seed": 0, "quality": "1080",
                "show_progress": True, "queues": []}
    try:
        with open(settings_file, encoding="utf-8") as f:
            settings.update(json.load(f))
    except (OSError, ValueError, TypeError):
        pass
    if settings["theme"] not in THEMES:  # before 2.2 there was only a dark mode tick
        settings["theme"] = "Dark" if settings["dark"] else "Same as Windows"
    old = settings.pop("schedule", {})  # versions before 2.1 had one queue
    if not settings["queues"]:
        settings["queues"] = [{"name": manager.MAIN, "parallel": settings["parallel"], "schedule": old}]
    for q in settings["queues"]:
        q["schedule"] = {**schedule.DEFAULT, **q.get("schedule", {})}

    def queue_named(name):
        return next((q for q in settings["queues"] if q["name"] == name), settings["queues"][0])

    languages.current[0] = settings["language"]
    if paths.PORTABLE and not os.path.isdir(os.path.dirname(settings["folder"])):
        settings["folder"] = core.folder  # the drive letter changed

    def save_settings():
        os.makedirs(data, exist_ok=True)
        with open(settings_file, "w", encoding="utf-8") as f:
            json.dump(settings, f)

    def apply_settings():
        core.folder, core.speed[0] = settings["folder"], int(settings["limit"]) * 1024
        downloads.queues = {q["name"]: int(q["parallel"]) for q in settings["queues"]}
        engine.PARTS = int(settings["connections"])
        core.seeding[0] = int(settings["seed"])

    def start(key, item, cookies):
        folder = item.get("folder") or settings["folder"]
        try:
            os.makedirs(folder, exist_ok=True)
        except OSError:
            folder = settings["folder"]
            os.makedirs(folder, exist_ok=True)
        core.limits[item["id"]] = item.get("limit", 0) * 1024
        if item["kind"] == "torrent":
            work, args = core.torrent_worker, (key, item["url"], folder,
                                               not (item["queued"] or item.get("silent")))
        elif item["kind"] == "file":
            work, args = core.file_worker, (key, item["url"], item["referer"], folder, None,
                                            item.get("filename", ""))
        else:
            work, args = core.worker, (key, item["url"], item["quality"], item["playlist"],
                                       folder, item["lang"], cookies, None, item.get("filename", ""))
        threading.Thread(target=work, args=args, daemon=True).start()

    downloads = manager.Manager(os.path.join(data, "list.json"), start, core.cancelled.add)
    apply_settings()

    root = tk.Tk()
    root.title("SI Downloader")
    root.geometry(f"{max(800, min(1100, int(root.winfo_screenwidth()) - 20))}x560")
    style = ttk.Style(root)
    style.theme_use("clam")
    view = ["All downloads"]

    shade = [None]  # is the window dark right now

    def paint():
        dark = shade[0] = settings["theme"] == "Dark" or (settings["theme"] != "Light" and windows_is_dark())
        bg, fg, field = ("#1e1e2e", "#eeeeee", "#2b2b3c") if dark else ("#f4f4f7", "#111111", "#ffffff")
        # plain widgets (menus, lists, window backgrounds), present and future
        root.tk_setPalette(background=bg, foreground=fg, activeBackground="#6d28d9", activeForeground="#ffffff",
                           selectBackground="#6d28d9", selectForeground="#ffffff", insertBackground=fg)
        style.configure(".", background=bg, foreground=fg, fieldbackground=field, insertcolor=fg,
                        troughcolor=field, arrowcolor=fg)
        style.configure("Treeview", background=field, foreground=fg, fieldbackground=field, rowheight=24)
        style.configure("Treeview.Heading", background=bg, foreground=fg)
        style.configure("TButton", background=field, padding=(8, 6))
        style.configure("Tool.TButton", padding=(2, 4), anchor="center", justify="center")
        style.configure("TNotebook.Tab", background=bg, foreground=fg)
        style.map("TNotebook.Tab", background=[("selected", field)])
        style.map("Treeview", background=[("selected", "#6d28d9")], foreground=[("selected", "#ffffff")])
        style.map("TButton", background=[("active", "#6d28d9")], foreground=[("active", "#ffffff")])
        for name in ("TCheckbutton", "TRadiobutton", "TScrollbar"):
            style.map(name, background=[("active", field)])
        style.map("TCombobox", fieldbackground=[("readonly", field)], foreground=[("readonly", fg)])
        try:  # a dark title bar to match (Windows 10 and later)
            import ctypes
            value = ctypes.c_int(dark)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(int(str(root.wm_frame()), 16), 20,
                                                       ctypes.byref(value), ctypes.sizeof(value))
        except (ImportError, AttributeError, OSError, ValueError, TypeError):
            pass

    def selected():
        return list(table.selection())

    def add_dialog():
        win = tk.Toplevel(root)
        win.title(tr("Add URL"))
        win.transient(root)
        ttk.Label(win, text=tr("Address")).grid(row=0, column=0, padx=8, pady=8, sticky="w")
        link = ttk.Entry(win, width=60)
        link.grid(row=0, column=1, columnspan=3, padx=8, pady=8, sticky="we")
        try:
            clip = str(root.clipboard_get()).strip()
            if clip.startswith(("http://", "https://", "ftp://", "ftps://", "magnet:?")):
                link.insert(0, clip)
        except tk.TclError:
            pass
        ttk.Label(win, text=tr("Video quality")).grid(row=1, column=0, padx=8, sticky="w")
        quality = ttk.Combobox(win, values=core.QUALITY, state="readonly", width=8)
        quality.set(settings["quality"])
        quality.grid(row=1, column=1, sticky="w", padx=8)
        ttk.Label(win, text=tr("Audio language")).grid(row=1, column=2, sticky="e")
        lang = ttk.Combobox(win, values=core.LANGS, state="readonly", width=6)
        lang.grid(row=1, column=3, sticky="w", padx=8)
        playlist = tk.BooleanVar()
        ttk.Checkbutton(win, text=tr("Whole playlist"), variable=playlist).grid(row=2, column=1, sticky="w", padx=8)
        names = [q["name"] for q in settings["queues"]]
        ttk.Label(win, text=tr("Queue")).grid(row=2, column=2, sticky="e")
        into = ttk.Combobox(win, values=[tr(n) for n in names], state="readonly", width=14)
        into.set(tr(current_queue()))
        into.grid(row=2, column=3, sticky="w", padx=8)

        def accept(later):
            url = str(link.get()).strip()
            queue = next((n for n in names if tr(n) == str(into.get())), manager.MAIN)

            def added(item):
                win.destroy()
                if not later:
                    popup_progress(item)
                refresh()

            if core.torrent.is_torrent(url):
                added(downloads.add(url, "torrent", later, queue=queue))
                return
            if not url.startswith(("http://", "https://", "ftp://", "ftps://")):
                messagebox.showwarning("SI Downloader", tr("The address must start with http://, https:// or ftp://"),
                                       parent=win)
                return
            if core.is_file(url):
                added(downloads.add(url, "file", later, queue=queue))
            else:
                added(downloads.add(url, "video", later, quality=str(quality.get()),
                                    playlist=bool(playlist.get()), lang=str(lang.get()), queue=queue))

        buttons = ttk.Frame(win, padding=8)
        buttons.grid(row=3, column=0, columnspan=4, sticky="e")
        for text, later in [("Download now", False), ("Download later", True)]:
            ttk.Button(buttons, text=tr(text), command=lambda later=later: accept(later)).pack(side="left", padx=4)
        ttk.Button(buttons, text=tr("Cancel"), command=win.destroy).pack(side="left", padx=4)

        def browse_torrent():
            chosen = filedialog.askopenfilename(filetypes=[("Torrent", "*.torrent")], parent=win)
            if chosen:
                link.delete(0, "end")
                link.insert(0, chosen)

        ttk.Button(buttons, text=tr("Open .torrent"), command=browse_torrent).pack(side="left", padx=4)
        link.focus_set()
        keys(win, lambda: accept(False))

    def choose_files(names, answer, ready):
        win = tk.Toplevel(root)
        win.title(tr("Choose files"))
        win.transient(root)
        box = tk.Listbox(win, selectmode="multiple", width=80, height=min(len(names), 18))
        box.pack(fill="both", expand=True, padx=8, pady=8)
        for name in names:
            box.insert("end", name)
        box.selection_set(0, "end")

        def reply(picked):
            answer.append(picked)
            ready.set()
            win.destroy()

        win.protocol("WM_DELETE_WINDOW", lambda: reply(None))
        ttk.Button(win, text=tr("Download"), command=lambda: reply(list(box.curselection()))).pack(pady=(0, 8))
        win.bind("<Escape>", lambda e: reply(None))
        win.bind("<Return>", lambda e: reply(list(box.curselection())))
        box.focus_set()
        rtl.mirror(win)

    def resume():
        for key in selected():
            downloads.start(key)
        refresh()

    def stop():
        for key in selected():
            downloads.stop(key)
        refresh()

    def stop_all():
        downloads.stop_all()
        refresh()

    def remove():
        keys = selected()
        if keys and messagebox.askyesno("SI Downloader", tr("Remove {n} from the list? Files stay on the PC.").format(n=len(keys))):
            for key in keys:
                downloads.remove(key)
            refresh()

    def remove_finished():
        for item in list(downloads.items):
            if item["status"] in ("Done", "Duplicate"):
                downloads.remove(item["id"])
        refresh()

    def current_queue():
        """The queue picked in the side list, or the main one."""
        return view[0][2:] if view[0].startswith("q:") else manager.MAIN

    def start_queue():
        downloads.start_queue(current_queue())

    def stop_queue():
        downloads.stop_queue(current_queue())
        refresh()

    def queue_selected(on, name=None):
        for key in selected():
            downloads.enqueue(key, on, name)
        refresh()

    def new_queue():
        name = (simpledialog.askstring(tr("New queue"), tr("Name of the queue:"), parent=root) or "").strip()[:30]
        if not name or name in [q["name"] for q in settings["queues"]]:
            return
        settings["queues"].append({"name": name, "parallel": 1, "schedule": {**schedule.DEFAULT, "fired": {}}})
        apply_settings()
        save_settings()
        show_queues()

    def delete_queue():
        name = current_queue()
        if name == manager.MAIN:
            messagebox.showinfo("SI Downloader", tr("Select a queue on the left first (not the main one)"))
            return
        if not messagebox.askyesno("SI Downloader", tr("Delete this queue? Its downloads stay in the list.") + "\n" + name):
            return
        downloads.delete_queue(name)
        settings["queues"].remove(queue_named(name))
        view[0] = "All downloads"
        save_settings()
        show_queues()
        side.selection_set(view[0])
        refresh()

    windows = {}

    def closed(key):
        windows.pop(key, None)
        core.watching.discard(key)

    def open_progress(key):
        item = downloads.get(key)
        if not item:
            return
        if key in windows:
            windows[key].top.lift()
            return
        core.watching.add(key)
        windows[key] = progress.Window(root, item, lambda k: (downloads.stop(k), refresh()),
                                       lambda k: (downloads.start(k), refresh()), closed, set_limit)
        update_window(key)

    def set_limit(key, kbs):
        item = downloads.get(key)
        if item:
            item["limit"], core.limits[key] = kbs, kbs * 1024
            downloads.save()

    def popup_progress(item):
        if settings["show_progress"]:
            open_progress(item["id"])

    def update_window(key):
        item, window = downloads.get(key), windows[key]
        if not item or (item["status"] == "Done" and window.seen_running):
            window.close()
        else:
            window.show(item, status_text(item), downloads.details.get(key))

    def show_progress():
        for key in selected():
            open_progress(key)

    def move(step):
        for key in (selected() if step < 0 else reversed(selected())):
            downloads.move(key, step)
        refresh()

    def path_of(key):
        item = downloads.get(key)
        return item["path"] if item and os.path.exists(item["path"]) else ""

    def play(_=None):
        for key in selected():
            if path_of(key):
                open_path(path_of(key))

    def show_folder():
        os.makedirs(settings["folder"], exist_ok=True)
        open_path(settings["folder"])

    def copy_address():
        root.clipboard_clear()
        root.clipboard_append("\n".join(downloads.get(k)["url"] for k in selected()))

    def add_extension():
        root.clipboard_clear()
        root.clipboard_append(core.EXT_DIR)
        open_path(os.path.join(core.HERE, "help.html"))

    def options():
        win = tk.Toplevel(root)
        win.title(tr("Options"))
        win.transient(root)
        entries = {}
        for row, (key, label) in enumerate([("folder", "Save to"), ("limit", "Speed limit KB/s (0 = none)"),
                                            ("connections", "Connections per file (1-16)"),
                                            ("parallel", "Queue: files at once (1-8)"),
                                            ("seed", "Torrent: share for minutes after finishing")]):
            ttk.Label(win, text=tr(label)).grid(row=row, column=0, padx=8, pady=4, sticky="w")
            entries[key] = ttk.Entry(win, width=45)
            entries[key].insert(0, str(settings[key]))
            entries[key].grid(row=row, column=1, padx=8, pady=4)

        def browse():
            chosen = filedialog.askdirectory(initialdir=settings["folder"], parent=win)
            if chosen:
                entries["folder"].delete(0, "end")
                entries["folder"].insert(0, chosen)

        ttk.Button(win, text=tr("Browse"), command=browse).grid(row=0, column=2, padx=4)
        ttk.Label(win, text=tr("Default video quality")).grid(row=5, column=0, padx=8, sticky="w")
        quality = ttk.Combobox(win, values=core.QUALITY, state="readonly", width=8)
        quality.set(settings["quality"])
        quality.grid(row=5, column=1, padx=8, sticky="w")
        boot = tk.BooleanVar(value=schedule.autostart())
        ttk.Checkbutton(win, text=tr("Start with Windows"), variable=boot).grid(row=6, column=1, sticky="w")
        ttk.Label(win, text=tr("Theme")).grid(row=7, column=0, padx=8, sticky="w")
        theme = ttk.Combobox(win, values=[tr(t) for t in THEMES], state="readonly", width=18)
        theme.set(tr(settings["theme"]))
        theme.grid(row=7, column=1, padx=8, sticky="w")
        active_only = tk.BooleanVar(value=settings["limit_active_only"])
        ttk.Checkbutton(win, text=tr("Limit speed only while I use the PC"), variable=active_only).grid(
            row=9, column=1, sticky="w")

        ttk.Label(win, text=tr("Language (after restart)")).grid(row=8, column=0, padx=8, sticky="w")
        language = ttk.Combobox(win, values=list(languages.NAMES.values()), state="readonly", width=18)
        language.set(languages.NAMES[settings["language"]])
        language.grid(row=8, column=1, padx=8, sticky="w")

        def ok():
            chosen = str(language.get())
            settings["language"] = next((k for k, v in languages.NAMES.items() if v == chosen), "en")
            numbers = {k: str(entries[k].get()).strip() for k in ("limit", "connections", "parallel", "seed")}
            if not (all(v.isdigit() for v in numbers.values()) and 1 <= int(numbers["connections"]) <= 16
                    and 1 <= int(numbers["parallel"]) <= 8):
                messagebox.showwarning(tr("Options"), tr("Check the numbers"), parent=win)
                return
            settings.update({k: int(v) for k, v in numbers.items()})
            settings.update(folder=str(entries["folder"].get()).strip() or settings["folder"],
                            quality=str(quality.get()),
                            theme=next((t for t in THEMES if tr(t) == str(theme.get())), settings["theme"]),
                            limit_active_only=bool(active_only.get()), show_progress=bool(watch.get()))
            settings["queues"][0]["parallel"] = settings["parallel"]
            schedule.autostart(f'"{sys.executable}" --hidden', bool(boot.get()))
            apply_settings()
            save_settings()
            paint()
            win.destroy()

        watch = tk.BooleanVar(value=settings["show_progress"])
        ttk.Checkbutton(win, text=tr("Show a progress window when a download starts"), variable=watch).grid(
            row=10, column=1, sticky="w")
        ttk.Button(win, text=tr("OK"), command=ok).grid(row=11, column=1, sticky="e", padx=8, pady=8)
        entries["folder"].focus_set()
        keys(win, ok)

    def scheduler(name=None):
        queue = queue_named(name or current_queue())
        s = queue["schedule"]
        names = [q["name"] for q in settings["queues"]]
        win = tk.Toplevel(root)
        win.title(f"{tr('Scheduler')} - {tr(queue['name'])}")
        win.transient(root)
        pick = ttk.Combobox(win, values=[tr(n) for n in names], state="readonly", width=16)
        pick.set(tr(queue["name"]))
        pick.grid(row=0, column=1, padx=8, sticky="w")

        def switch(_=None):
            chosen = next((n for n in names if tr(n) == str(pick.get())), manager.MAIN)
            win.destroy()
            scheduler(chosen)

        pick.bind("<<ComboboxSelected>>", switch)
        on = tk.BooleanVar(value=s["on"])
        repeat = tk.StringVar(value=s["repeat"])
        ttk.Checkbutton(win, text=tr("Use the schedule"), variable=on).grid(row=0, column=0, padx=8, pady=6, sticky="w")
        entries = {}
        for row, (key, label) in enumerate([("start", "Start download at (HH:MM)"),
                                            ("stop", "Stop download at (empty = never)"),
                                            ("date", "Date for Once (YYYY-MM-DD)")], 1):
            ttk.Label(win, text=tr(label)).grid(row=row, column=0, padx=8, pady=3, sticky="w")
            entries[key] = ttk.Entry(win, width=14)
            entries[key].insert(0, s[key] or (datetime.date.today().isoformat() if key == "date" else ""))
            entries[key].grid(row=row, column=1, padx=8, sticky="w")
        how = ttk.Frame(win, padding=8)
        how.grid(row=4, column=0, columnspan=2, sticky="w")
        ttk.Radiobutton(how, text=tr("Daily on:"), variable=repeat, value="daily").pack(side="left")
        days = []
        for n, name in enumerate("Mon Tue Wed Thu Fri Sat Sun".split()):
            days.append(tk.BooleanVar(value=n in s["days"]))
            ttk.Checkbutton(how, text=tr(name), variable=days[n]).pack(side="left")
        ttk.Radiobutton(how, text=tr("Once"), variable=repeat, value="once").pack(side="left", padx=8)
        ttk.Label(win, text=tr("When the queue finishes")).grid(row=5, column=0, padx=8, sticky="w")
        after = ttk.Combobox(win, values=[tr(AFTER_NAMES[a]) for a in schedule.AFTER], state="readonly", width=16)
        after.set(tr(AFTER_NAMES[s["after"]]))
        after.grid(row=5, column=1, padx=8, sticky="w")

        ttk.Label(win, text=tr("Queue: files at once (1-8)")).grid(row=6, column=0, padx=8, sticky="w")
        at_once = ttk.Entry(win, width=5)
        at_once.insert(0, str(queue["parallel"]))
        at_once.grid(row=6, column=1, padx=8, sticky="w")

        def apply():
            number = str(at_once.get()).strip()
            new = {**schedule.DEFAULT, "on": bool(on.get()), "repeat": str(repeat.get()), "after": next((a for a in schedule.AFTER if tr(AFTER_NAMES[a]) == str(after.get())), str(after.get())),
                   "days": [n for n, v in enumerate(days) if v.get()], "fired": {},
                   **{k: str(e.get()).strip() for k, e in entries.items()}}
            try:
                schedule.check(new)
                if not (number.isdigit() and 1 <= int(number) <= 8):
                    raise ValueError("files at once")
            except ValueError:
                messagebox.showwarning(tr("Scheduler"), tr("Check the times, the date and the days"), parent=win)
                return
            queue["schedule"], queue["parallel"] = new, int(number)
            if queue["name"] == manager.MAIN:
                settings["parallel"] = int(number)
            apply_settings()
            save_settings()
            win.destroy()

        ttk.Button(win, text=tr("Apply"), command=apply).grid(row=7, column=1, sticky="e", padx=8, pady=8)
        entries["start"].focus_set()
        keys(win, apply)

    def when_done(action):
        if action == "nothing":
            return
        win = tk.Toplevel(root)
        win.title(tr("Queue finished"))
        win.attributes("-topmost", True)
        text = ttk.Label(win, padding=16)
        text.pack()
        left, stopped = [30], [False]

        def cancel():
            stopped[0] = True
            win.destroy()

        def count():
            if stopped[0]:
                return
            if left[0] > 0 and not downloads.busy():
                text.configure(text=tr("{action} in {n} seconds").format(action=tr(AFTER_NAMES[action]), n=left[0]))
                left[0] -= 1
                root.after(1000, count)
                return
            win.destroy()
            if downloads.busy():  # something new started: leave the PC on
                return
            if action == "exit":
                quit_app()
            else:
                schedule.power(action)

        win.protocol("WM_DELETE_WINDOW", cancel)
        ttk.Button(win, text=tr("Cancel"), command=cancel).pack(pady=8)
        rtl.mirror(win)
        count()

    def ask_password():
        new = not vault.exists()
        pw = simpledialog.askstring(tr("Vault"), tr("New password (if forgotten, files are lost):") if new
                                    else tr("Vault password:"), show="*", parent=root)
        if not pw:
            return None
        if new and pw != simpledialog.askstring(tr("Vault"), tr("Type it again:"), show="*", parent=root):
            messagebox.showerror(tr("Vault"), tr("Passwords do not match"))
            return None
        if not vault.unlock(pw):
            messagebox.showerror(tr("Vault"), tr("Wrong password"))
            return None
        return pw

    def in_background(work, done):
        result = []

        def job():
            try:
                result.append((work(), None))
            except Exception as e:
                result.append((None, str(e) or type(e).__name__))

        def check():
            if not result:
                root.after(300, check)
            elif result[0][1]:
                messagebox.showerror("Vault", result[0][1])
            else:
                done(result[0][0])

        threading.Thread(target=job, daemon=True).start()
        check()

    def lock_files():
        keys = [k for k in selected() if os.path.isfile(path_of(k))]
        if not keys:
            messagebox.showinfo(tr("Vault"), tr("Select finished downloads first"))
            return
        pw = ask_password()
        if not pw:
            return
        for key in keys:
            old = path_of(key)

            def locked(new, key=key, old=old):
                core.moved(old, new)
                downloads.get(key).update(status="In vault", path="")
                downloads.save()

            in_background(lambda old=old: vault.add(old, pw), locked)

    def open_vault():
        pw = ask_password()
        if not pw:
            return
        win = tk.Toplevel(root)
        win.title(tr("Vault"))
        win.geometry("520x300")
        names = tk.Listbox(win, selectmode="extended")
        names.pack(fill="both", expand=True, padx=8, pady=8)
        paths = []
        for path in vault.files():
            try:
                names.insert("end", vault.name_of(path, pw))
                paths.append(path)
            except Exception:
                pass

        def take_out():
            for i in reversed(names.curselection()):
                path = paths.pop(i)
                names.delete(i)
                in_background(lambda path=path: vault.restore(path, pw, settings["folder"]),
                              lambda out, path=path: core.moved(path, out))

        ttk.Button(win, text=tr("Move back to downloads"), command=take_out).pack(pady=(0, 8))
        keys(win, take_out)
        names.focus_set()

    def about():
        messagebox.showinfo("SI Downloader", f"SI Downloader {paths.VERSION}\n© 2026 shafayetinfo6146")

    def report_problem():
        """A new GitHub issue with the version and system already filled in."""
        facts = f"\n\n---\nSI Downloader {paths.VERSION}\n{platform.platform()}\nLanguage: {settings['language']}"
        webbrowser.open("https://github.com/shafayetinfo6146/Si-downloader-pc/issues/new?body="
                        + urllib.parse.quote(facts))

    def shortcuts():
        messagebox.showinfo(tr("Keyboard shortcuts"), "\n".join(f"{k}:  {tr(what)}" for k, what in SHORTCUTS))

    bar = tk.Menu(root, tearoff=0)
    for title, entries in [
        ("Tasks", [("Add URL", add_dialog), ("Open folder", show_folder), ("Quit", lambda: quit_app())]),
        ("File", [("Open", play), ("Progress", show_progress), ("Resume", resume), ("Stop", stop), ("Remove", remove),
                  ("Move to vault", lock_files)]),
        ("Downloads", [("Stop all", stop_all), ("Start queue", start_queue), ("Stop queue", stop_queue),
                       ("New queue", new_queue), ("Delete queue", delete_queue),
                       ("Remove finished", remove_finished), ("Vault", open_vault), ("Scheduler", scheduler), ("Options", options)]),
        ("Help", [("Add to browser", add_extension), ("Keyboard shortcuts", shortcuts), ("Report a problem", report_problem),
                  ("About", about)]),
    ]:
        menu = tk.Menu(bar, tearoff=0)
        for text, command in entries:
            menu.add_command(label=tr(text), command=command)
        bar.add_cascade(label=tr(title), menu=menu,  # Alt+letter opens it
                        underline=0 if settings["language"] == "en" else -1)

    shown = {name: tk.BooleanVar(value=name not in settings["hidden"])
             for name in ["Toolbar", "Categories", "Status bar", *[c[0] for c in COLUMNS[1:]]]}

    def toggle():
        settings["hidden"] = [name for name, var in shown.items() if not var.get()]
        save_settings()
        apply_view()

    def set_theme():
        settings["theme"] = str(theme_var.get())
        save_settings()
        paint()

    def set_language():
        settings["language"] = str(language_var.get())
        save_settings()
        messagebox.showinfo("SI Downloader", languages.tr_in(settings["language"],
                                                             "Restart the app to change the language."))

    view_menu = tk.Menu(bar, tearoff=0)
    for name in ("Toolbar", "Categories", "Status bar"):
        view_menu.add_checkbutton(label=tr(name), variable=shown[name], command=toggle)
    columns_menu = tk.Menu(view_menu, tearoff=0)
    for key, title, _ in COLUMNS[1:]:
        columns_menu.add_checkbutton(label=tr(title), variable=shown[key], command=toggle)
    view_menu.add_cascade(label=tr("Columns"), menu=columns_menu)
    theme_var = tk.StringVar(value=settings["theme"])
    theme_menu = tk.Menu(view_menu, tearoff=0)
    for name in THEMES:
        theme_menu.add_radiobutton(label=tr(name), value=name, variable=theme_var, command=set_theme)
    view_menu.add_cascade(label=tr("Theme"), menu=theme_menu)
    language_var = tk.StringVar(value=settings["language"])
    language_menu = tk.Menu(view_menu, tearoff=0)
    for code, name in languages.NAMES.items():
        language_menu.add_radiobutton(label=name, value=code, variable=language_var, command=set_language)
    view_menu.add_cascade(label=tr("Language"), menu=language_menu)
    bar.insert_cascade(3, label=tr("View"), menu=view_menu, underline=0 if settings["language"] == "en" else -1)
    root.configure(menu=bar)

    tools = ttk.Frame(root, padding=6)
    tools.pack(fill="x")
    for text, command in [("➕ Add URL", add_dialog), ("▶ Resume", resume), ("■ Stop", stop),
                          ("⏹ Stop all", stop_all), ("✖ Delete", remove), ("🧹 Delete finished", remove_finished),
                          ("⚙ Options", options), ("⏰ Scheduler", scheduler), ("⏵ Start queue", start_queue), ("⏸ Stop queue", stop_queue),
                          ("🔒 Vault", open_vault)]:
        icon, label = text.split(" ", 1)  # icon above the name, so all buttons fit a small screen
        ttk.Button(tools, text=icon + "\n" + tr(label), command=command, style="Tool.TButton", width=0).pack(
            side="left", padx=1)

    body = ttk.Frame(root)
    body.pack(fill="both", expand=True, padx=6, pady=(0, 6))
    side = ttk.Treeview(body, show="tree", selectmode="browse")
    side.column("#0", width=170, stretch=False)
    side.pack(side="left", fill="y")
    for name in manager.FILTERS:
        side.insert("", "end", iid=name, text=tr(name))

    def show_queues():
        for row in side.get_children():
            if str(row).startswith("q:"):
                side.delete(row)
        for q in settings["queues"]:
            side.insert("", "end", iid="q:" + q["name"], text="⏵ " + tr(q["name"]))

    show_queues()
    side.selection_set("All downloads")
    table = ttk.Treeview(body, columns=[c[0] for c in COLUMNS], show="headings", selectmode="extended")
    for key, title, width in COLUMNS:
        table.heading(key, text=tr(title))
        table.column(key, width=width, stretch=key == "name")
    scroll = ttk.Scrollbar(body, command=table.yview)
    table.configure(yscrollcommand=scroll.set)
    scroll.pack(side="right", fill="y")
    table.pack(side="left", fill="both", expand=True, padx=(6, 0))
    status = ttk.Label(root, padding=(8, 2))
    status.pack(fill="x")
    rtl.mirror(root)

    def apply_view():
        """Shows or hides the parts picked in the View menu."""
        for part in (tools, body, status):
            part.pack_forget()
        if "Toolbar" not in settings["hidden"]:
            tools.pack(fill="x")
        body.pack(fill="both", expand=True, padx=6, pady=(0, 6))
        if "Status bar" not in settings["hidden"]:
            status.pack(fill="x")
        side.pack_forget()
        if "Categories" not in settings["hidden"]:
            side.pack(side="right" if rtl.on() else "left", fill="y", before=scroll)
        columns = [c[0] for c in COLUMNS if c[0] not in settings["hidden"]]
        table.configure(displaycolumns=columns[::-1] if rtl.on() else columns)

    apply_view()

    def refresh():
        rows = [i for i in downloads.items if manager.matches(i, view[0])]
        ids = [i["id"] for i in rows]
        for row in table.get_children():
            if row not in ids:
                table.delete(row)
        order = [q["name"] for q in settings["queues"]]
        for n, item in enumerate(rows):
            mark = "" if not item["queued"] else "●" if len(order) == 1 or manager.queue_of(item) not in order \
                else str(order.index(manager.queue_of(item)) + 1)
            values = (item["name"] or progress.hidden(item["url"]), mark, size_text(item["size"]),
                      status_text(item), item["eta"], item["rate"], item["added"])
            if table.exists(item["id"]):
                table.item(item["id"], values=values)
            else:
                table.insert("", "end", iid=item["id"], values=values)
            table.move(item["id"], "", n)
        running = "   " + tr("Queue running") + ": " + ", ".join(tr(n) for n in downloads.on) if downloads.on else ""
        status.configure(text=tr("{n} downloads").format(n=len(rows)) + running)

    def choose_view(_=None):
        picked = side.selection()
        if picked:
            view[0] = picked[0]
            refresh()

    def double(_=None):
        for key in selected():
            item = downloads.get(key)
            if item["status"] == "Done" and path_of(key):
                play()
            else:
                open_progress(key)

    side.bind("<<TreeviewSelect>>", choose_view)
    table.bind("<Double-1>", double)

    context = tk.Menu(root, tearoff=0)
    into_queue = tk.Menu(context, tearoff=0)

    def fill_queues():
        into_queue.delete(0, "end")
        for q in settings["queues"]:
            into_queue.add_command(label=tr(q["name"]), command=lambda n=q["name"]: queue_selected(True, n))

    into_queue.configure(postcommand=fill_queues)
    context.add_command(label=tr("Progress"), command=show_progress)
    context.add_cascade(label=tr("Add to queue"), menu=into_queue)
    for text, command in [("Open", play), ("Open folder", show_folder), ("Resume", resume), ("Stop", stop),
                          ("Remove from queue", lambda: queue_selected(False)),
                          ("Move up", lambda: move(-1)), ("Move down", lambda: move(1)),
                          ("Copy address", copy_address), ("Move to vault", lock_files), ("Delete", remove)]:
        context.add_command(label=tr(text), command=command)

    def popup(event):
        row = table.identify_row(event.y)
        if row:
            if row not in table.selection():
                table.selection_set(row)
            context.tk_popup(event.x_root, event.y_root)

    table.bind("<Button-3>", popup)
    if sys.platform == "darwin":  # the right button has another number on a Mac
        table.bind("<Button-2>", popup)
        table.bind("<Control-Button-1>", popup)

    def menu_key(_=None):
        """The right-click menu, opened from the keyboard under the selected row."""
        row = table.focus() or next(iter(table.get_children()), "")
        if row:
            if row not in table.selection():
                table.selection_set(row)
            box = table.bbox(row) or (20, 20, 0, 0)
            context.tk_popup(table.winfo_rootx() + box[0] + 40, table.winfo_rooty() + box[1] + 20)
        return "break"

    def enter_list(event):
        """A list reached with Tab needs a current row, or the arrow keys do nothing."""
        rows = event.widget.get_children()
        if rows and not event.widget.focus():
            picked = event.widget.selection()
            event.widget.focus(picked[0] if picked else rows[0])
            if not picked:
                event.widget.selection_set(rows[0])

    def select_all(_=None):
        table.selection_set(table.get_children())
        return "break"

    def move_key(step):
        move(step)
        return "break"

    for widget in (table, side):
        widget.bind("<FocusIn>", enter_list)
    table.bind("<Return>", double)
    table.bind("<Delete>", lambda e: remove())
    table.bind("<Control-a>", select_all)
    table.bind("<Control-Up>", lambda e: move_key(-1))
    table.bind("<Control-Down>", lambda e: move_key(1))
    for name in ("<Shift-F10>", "<App>", "<Menu>"):  # the menu key has a different name per system
        try:
            table.bind(name, menu_key)
        except tk.TclError:
            pass
    for key, command in [("n", add_dialog), ("v", add_dialog), ("r", resume), ("s", stop), ("o", show_folder),
                         ("p", options), ("t", scheduler), ("q", lambda: quit_app())]:
        for letter in (key, key.upper()):  # also with Caps Lock on
            root.bind(f"<Control-{letter}>", lambda e, command=command: command())
    root.bind("<F1>", lambda e: shortcuts())

    def press(event):
        event.widget.invoke()
        return "break"

    for kind in ("TButton", "TCheckbutton", "TRadiobutton"):
        root.bind_class(kind, "<Return>", press)

    def show_window():
        root.deiconify()
        root.lift()
        root.focus_force()

    def api(request):
        action, key = request.get("action"), str(request.get("id", ""))
        if action == "show":
            show_window()
            return {"ok": True}
        if action == "list":
            return {"downloads": [{"id": i["id"], "name": i["name"] or progress.hidden(i["url"]), "status": i["status"],
                                   "progress": i["progress"]} for i in downloads.items]}
        if action == "queue":
            downloads.start_queue(manager.MAIN)
            return {"ok": True}
        if action == "add":
            url, quality = str(request.get("url", "")), str(request.get("quality", settings["quality"]))
            local = core.torrent.is_torrent(url) and os.path.isfile(url)
            if not (local or url.startswith(("http://", "https://", "ftp://", "ftps://", "magnet:?"))) or quality not in core.QUALITY:
                return {"ok": False}
            kind = "torrent" if core.torrent.is_torrent(url) else "file" if core.is_file(url) else "video"
            item = downloads.add(url, kind, bool(request.get("later")), quality=quality,
                                 folder=str(request.get("folder") or ""), filename=str(request.get("filename") or ""),
                                 silent=bool(request.get("silent")), quit=bool(request.get("quit")))
            if request.get("popup"):
                popup_progress(item)
            return {"ok": True, "id": item["id"]}
        if not downloads.get(key) or action not in ("pause", "resume", "remove"):
            return {"ok": False}
        {"pause": downloads.stop, "resume": downloads.start, "remove": downloads.remove}[action](key)
        return {"ok": True}

    awake = [False]

    def poll():
        while not core.jobs.empty():
            job = core.jobs.get()
            if job[0] == "add":
                url, quality, playlist, lang, cookies = (*job[1:], None, None)[:5]
                popup_progress(downloads.add(url, "video", cookies=cookies, quality=quality,
                                             playlist=playlist, lang=lang or ""))
            elif job[0] == "api":
                try:
                    job[2].append(api(job[1]))
                finally:
                    job[3].set()
            elif job[0] == "tray":
                if job[1] == "show":
                    show_window()
                elif job[1] == "stop_all":
                    stop_all()
                else:
                    quit_app()
                    return
            elif job[0] == "addtorrent":
                popup_progress(downloads.add(job[1], "torrent"))
            elif job[0] == "choose":
                choose_files(*job[1:])
            elif job[0] == "addfile":
                popup_progress(downloads.add(job[1], "file", referer=job[2]))
            elif job[0] == "file":
                downloads.finished_file(*job[1:])
            elif job[0] == "detail":
                downloads.detail(*job[1:])
            elif job[0] == "meta":
                downloads.meta(*job[1:])
            else:
                downloads.update(*job[1:])
        for q in settings["queues"]:
            action = schedule.due(q["schedule"], datetime.datetime.now())
            if action:
                (downloads.start_queue if action == "start" else downloads.stop_queue)(q["name"])
                save_settings()
        away = settings["limit_active_only"] and tray.idle_seconds() > 60
        core.speed[0] = 0 if away else int(settings["limit"]) * 1024
        downloads.tick()
        refresh()
        wanted = [i for i in downloads.items if i.get("quit") and i["status"] in ("Done", "Duplicate")]
        if wanted and not downloads.busy():  # started with /q
            for item in wanted:
                item["quit"] = False
            quit_app()
            return
        if settings["theme"] == "Same as Windows" and windows_is_dark() != shade[0]:
            paint()
        for key in list(windows):
            update_window(key)
        if downloads.busy() != awake[0]:
            awake[0] = downloads.busy()
            schedule.keep_awake(awake[0])
        if downloads.finished and not (downloads.busy() or downloads.on):
            actions = [queue_named(n)["schedule"]["after"] for n in downloads.finished]
            downloads.finished.clear()
            when_done(next((a for a in reversed(actions) if a != "nothing"), "nothing"))
        root.after(400, poll)

    def quit_app():
        downloads.save()
        root.destroy()

    paint()
    in_tray = tray.start(lambda name: core.jobs.put(("tray", name)),
                         {"show": tr("Show"), "stop_all": tr("Stop all"), "quit": tr("Quit")})
    hide = root.withdraw if in_tray else root.iconify  # closing keeps it running for the extension
    root.protocol("WM_DELETE_WINDOW", hide)
    if "--hidden" in sys.argv:
        hide()
    poll()
    root.mainloop()
    downloads.save()
