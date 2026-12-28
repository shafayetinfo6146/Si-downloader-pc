"""The main window."""
import datetime, json, os, sys, threading, tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk
import engine, manager, paths, schedule, tray, vault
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
        return item["note"]
    if item["status"] == "Done" and item["note"]:
        return tr("Done") + " " + item["note"]
    return tr(item["status"])


def run(core):
    data = os.path.dirname(core.HISTORY)
    settings_file = os.path.join(data, "settings.json")
    settings = {"dark": False, "limit": 0, "parallel": 1, "folder": core.folder,
                "connections": 8, "limit_active_only": False, "language": "en", "seed": 0, "quality": "1080", "schedule": dict(schedule.DEFAULT)}
    try:
        with open(settings_file, encoding="utf-8") as f:
            settings.update(json.load(f))
    except (OSError, ValueError, TypeError):
        pass
    settings["schedule"] = {**schedule.DEFAULT, **settings["schedule"]}

    languages.current[0] = settings["language"]
    if paths.PORTABLE and not os.path.isdir(os.path.dirname(settings["folder"])):
        settings["folder"] = core.folder  # the drive letter changed

    def save_settings():
        os.makedirs(data, exist_ok=True)
        with open(settings_file, "w", encoding="utf-8") as f:
            json.dump(settings, f)

    def apply_settings():
        core.folder, core.speed[0] = settings["folder"], int(settings["limit"]) * 1024
        downloads.parallel = int(settings["parallel"])
        engine.PARTS = int(settings["connections"])
        core.seeding[0] = int(settings["seed"])

    def start(key, item, cookies):
        os.makedirs(settings["folder"], exist_ok=True)
        if item["kind"] == "torrent":
            work, args = core.torrent_worker, (key, item["url"], settings["folder"], not item["queued"])
        elif item["kind"] == "file":
            work, args = core.file_worker, (key, item["url"], item["referer"], settings["folder"])
        else:
            work, args = core.worker, (key, item["url"], item["quality"], item["playlist"],
                                       settings["folder"], item["lang"], cookies)
        threading.Thread(target=work, args=args, daemon=True).start()

    downloads = manager.Manager(os.path.join(data, "list.json"), start, core.cancelled.add)
    apply_settings()

    root = tk.Tk()
    root.title("SI Downloader")
    root.geometry(f"{max(800, min(1100, int(root.winfo_screenwidth()) - 20))}x560")
    style = ttk.Style(root)
    style.theme_use("clam")
    view = ["All downloads"]

    def paint():
        bg, fg, field = ("#1e1e2e", "#eeeeee", "#2b2b3c") if settings["dark"] else ("#f4f4f7", "#111111", "#ffffff")
        root.configure(bg=bg)
        style.configure(".", background=bg, foreground=fg, fieldbackground=field)
        style.configure("Treeview", background=field, foreground=fg, fieldbackground=field, rowheight=24)
        style.configure("Treeview.Heading", background=bg, foreground=fg)
        style.configure("TButton", background=field, padding=(8, 6))
        style.configure("Tool.TButton", padding=(2, 4), anchor="center", justify="center")
        style.map("Treeview", background=[("selected", "#6d28d9")], foreground=[("selected", "#ffffff")])
        style.map("TButton", background=[("active", "#6d28d9")], foreground=[("active", "#ffffff")])
        style.map("TCombobox", fieldbackground=[("readonly", field)])

    def selected():
        return list(table.selection())

    def add_dialog():
        win = tk.Toplevel(root)
        win.title("Add URL")
        win.transient(root)
        ttk.Label(win, text=tr("Address")).grid(row=0, column=0, padx=8, pady=8, sticky="w")
        link = ttk.Entry(win, width=60)
        link.grid(row=0, column=1, columnspan=3, padx=8, pady=8, sticky="we")
        try:
            clip = str(root.clipboard_get()).strip()
            if clip.startswith(("http://", "https://", "magnet:?")):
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

        def accept(later):
            url = str(link.get()).strip()
            if core.torrent.is_torrent(url):
                downloads.add(url, "torrent", later)
                win.destroy()
                refresh()
                return
            if not url.startswith(("http://", "https://")):
                messagebox.showwarning("SI Downloader", "The address must start with http:// or https://", parent=win)
                return
            if core.FILE_LINK.search(url):
                downloads.add(url, "file", later)
            else:
                downloads.add(url, "video", later, quality=str(quality.get()),
                              playlist=bool(playlist.get()), lang=str(lang.get()))
            win.destroy()
            refresh()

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

    def choose_files(names, answer, ready):
        win = tk.Toplevel(root)
        win.title("Choose files")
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
        if keys and messagebox.askyesno("SI Downloader", f"Remove {len(keys)} from the list? Files stay on the PC."):
            for key in keys:
                downloads.remove(key)
            refresh()

    def remove_finished():
        for item in list(downloads.items):
            if item["status"] in ("Done", "Duplicate"):
                downloads.remove(item["id"])
        refresh()

    def start_queue():
        for item in downloads.items:
            if item["queued"] and item["status"] in ("Stopped", "Failed"):
                item["status"] = "Queued"
        downloads.queue_on, downloads.ran, downloads.completed = True, False, False

    def stop_queue():
        downloads.queue_on = downloads.ran = downloads.completed = False
        for item in list(downloads.items):
            if item["queued"] and item["run"]:
                downloads.stop(item["id"])
                downloads.enqueue(item["id"])
        refresh()

    def queue_selected(on):
        for key in selected():
            downloads.enqueue(key, on)
        refresh()

    def move(step):
        for key in (selected() if step < 0 else reversed(selected())):
            downloads.move(key, step)
        refresh()

    def path_of(key):
        item = downloads.get(key)
        return item["path"] if item and os.path.exists(item["path"]) else ""

    def play(_=None):
        for key in selected():
            if path_of(key) and hasattr(os, "startfile"):
                os.startfile(path_of(key))

    def show_folder():
        os.makedirs(settings["folder"], exist_ok=True)
        if hasattr(os, "startfile"):
            os.startfile(settings["folder"])

    def copy_address():
        root.clipboard_clear()
        root.clipboard_append("\n".join(downloads.get(k)["url"] for k in selected()))

    def add_extension():
        root.clipboard_clear()
        root.clipboard_append(core.EXT_DIR)
        if hasattr(os, "startfile"):
            os.startfile(os.path.join(core.HERE, "help.html"))

    def options():
        win = tk.Toplevel(root)
        win.title("Options")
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
        dark = tk.BooleanVar(value=settings["dark"])
        ttk.Checkbutton(win, text=tr("Start with Windows"), variable=boot).grid(row=6, column=1, sticky="w")
        ttk.Checkbutton(win, text=tr("Dark mode"), variable=dark).grid(row=7, column=1, sticky="w")
        active_only = tk.BooleanVar(value=settings["limit_active_only"])
        ttk.Checkbutton(win, text=tr("Limit speed only while I use the PC"), variable=active_only).grid(
            row=9, column=1, sticky="w")

        ttk.Label(win, text=tr("Language (after restart)")).grid(row=8, column=0, padx=8, sticky="w")
        language = ttk.Combobox(win, values=list(languages.NAMES.values()), state="readonly", width=10)
        language.set(languages.NAMES[settings["language"]])
        language.grid(row=8, column=1, padx=8, sticky="w")

        def ok():
            chosen = str(language.get())
            settings["language"] = next((k for k, v in languages.NAMES.items() if v == chosen), "en")
            numbers = {k: str(entries[k].get()).strip() for k in ("limit", "connections", "parallel", "seed")}
            if not (all(v.isdigit() for v in numbers.values()) and 1 <= int(numbers["connections"]) <= 16
                    and 1 <= int(numbers["parallel"]) <= 8):
                messagebox.showwarning("Options", "Check the numbers", parent=win)
                return
            settings.update({k: int(v) for k, v in numbers.items()})
            settings.update(folder=str(entries["folder"].get()).strip() or settings["folder"],
                            quality=str(quality.get()), dark=bool(dark.get()),
                            limit_active_only=bool(active_only.get()))
            schedule.autostart(f'"{sys.executable}" --hidden', bool(boot.get()))
            apply_settings()
            save_settings()
            paint()
            win.destroy()

        ttk.Button(win, text=tr("OK"), command=ok).grid(row=10, column=1, sticky="e", padx=8, pady=8)

    def scheduler():
        s = settings["schedule"]
        win = tk.Toplevel(root)
        win.title("Scheduler (main queue)")
        win.transient(root)
        on = tk.BooleanVar(value=s["on"])
        repeat = tk.StringVar(value=s["repeat"])
        ttk.Checkbutton(win, text="Use the schedule", variable=on).grid(row=0, column=0, columnspan=2, padx=8, pady=6, sticky="w")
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
        ttk.Radiobutton(how, text="Daily on:", variable=repeat, value="daily").pack(side="left")
        days = []
        for n, name in enumerate("Mon Tue Wed Thu Fri Sat Sun".split()):
            days.append(tk.BooleanVar(value=n in s["days"]))
            ttk.Checkbutton(how, text=name, variable=days[n]).pack(side="left")
        ttk.Radiobutton(how, text="Once", variable=repeat, value="once").pack(side="left", padx=8)
        ttk.Label(win, text="When the queue finishes").grid(row=5, column=0, padx=8, sticky="w")
        after = ttk.Combobox(win, values=schedule.AFTER, state="readonly", width=12)
        after.set(s["after"])
        after.grid(row=5, column=1, padx=8, sticky="w")

        def apply():
            new = {**schedule.DEFAULT, "on": bool(on.get()), "repeat": str(repeat.get()), "after": str(after.get()),
                   "days": [n for n, v in enumerate(days) if v.get()], "fired": {},
                   **{k: str(e.get()).strip() for k, e in entries.items()}}
            try:
                schedule.check(new)
            except ValueError:
                messagebox.showwarning("Scheduler", "Check the times, the date and the days", parent=win)
                return
            settings["schedule"] = new
            save_settings()
            win.destroy()

        ttk.Button(win, text=tr("Apply"), command=apply).grid(row=6, column=1, sticky="e", padx=8, pady=8)

    def when_done():
        action = settings["schedule"]["after"]
        if action == "nothing":
            return
        win = tk.Toplevel(root)
        win.title("Queue finished")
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
                text.configure(text=f"{action.title()} in {left[0]} seconds")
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
        count()

    def ask_password():
        new = not vault.exists()
        pw = simpledialog.askstring("Vault", "New password (if forgotten, files are lost):" if new
                                    else "Vault password:", show="*", parent=root)
        if not pw:
            return None
        if new and pw != simpledialog.askstring("Vault", "Type it again:", show="*", parent=root):
            messagebox.showerror("Vault", "Passwords do not match")
            return None
        if not vault.unlock(pw):
            messagebox.showerror("Vault", "Wrong password")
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
            messagebox.showinfo("Vault", "Select finished downloads first")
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
        win.title("Vault")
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

        ttk.Button(win, text="Move back to downloads", command=take_out).pack(pady=(0, 8))

    def about():
        messagebox.showinfo("SI Downloader", "SI Downloader\n© 2026 shafayetinfo6146")

    bar = tk.Menu(root)
    for title, entries in [
        ("Tasks", [("Add URL", add_dialog), ("Open folder", show_folder), ("Quit", root.destroy)]),
        ("File", [("Open", play), ("Resume", resume), ("Stop", stop), ("Remove", remove),
                  ("Move to vault", lock_files)]),
        ("Downloads", [("Stop all", stop_all), ("Start queue", start_queue), ("Stop queue", stop_queue),
                       ("Remove finished", remove_finished), ("Vault", open_vault), ("Scheduler", scheduler), ("Options", options)]),
        ("Help", [("Add to browser", add_extension), ("About", about)]),
    ]:
        menu = tk.Menu(bar, tearoff=0)
        for text, command in entries:
            menu.add_command(label=tr(text), command=command)
        bar.add_cascade(label=tr(title), menu=menu)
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

    def refresh():
        shown = [i for i in downloads.items if manager.matches(i, view[0])]
        ids = [i["id"] for i in shown]
        for row in table.get_children():
            if row not in ids:
                table.delete(row)
        for n, item in enumerate(shown):
            values = (item["name"] or item["url"], "●" if item["queued"] else "", size_text(item["size"]),
                      status_text(item), item["eta"], item["rate"], item["added"])
            if table.exists(item["id"]):
                table.item(item["id"], values=values)
            else:
                table.insert("", "end", iid=item["id"], values=values)
            table.move(item["id"], "", n)
        status.configure(text=f"{len(shown)} downloads" + ("   Queue running" if downloads.queue_on else ""))

    def choose_view(_=None):
        picked = side.selection()
        if picked:
            view[0] = picked[0]
            refresh()

    side.bind("<<TreeviewSelect>>", choose_view)
    table.bind("<Double-1>", play)

    context = tk.Menu(root, tearoff=0)
    for text, command in [("Open", play), ("Open folder", show_folder), ("Resume", resume), ("Stop", stop),
                          ("Add to queue", lambda: queue_selected(True)),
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
            return {"downloads": [{"id": i["id"], "name": i["name"] or i["url"], "status": i["status"],
                                   "progress": i["progress"]} for i in downloads.items]}
        if action == "add":
            url, quality = str(request.get("url", "")), str(request.get("quality", settings["quality"]))
            local = core.torrent.is_torrent(url) and os.path.isfile(url)
            if not (local or url.startswith(("http://", "https://", "magnet:?"))) or quality not in core.QUALITY:
                return {"ok": False}
            kind = "torrent" if core.torrent.is_torrent(url) else "file" if core.FILE_LINK.search(url) else "video"
            item = downloads.add(url, kind, bool(request.get("later")), quality=quality)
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
                downloads.add(url, "video", cookies=cookies, quality=quality, playlist=playlist, lang=lang or "")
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
                downloads.add(job[1], "torrent")
            elif job[0] == "choose":
                choose_files(*job[1:])
            elif job[0] == "addfile":
                downloads.add(job[1], "file", referer=job[2])
            elif job[0] == "file":
                downloads.finished_file(*job[1:])
            elif job[0] == "meta":
                downloads.meta(*job[1:])
            else:
                downloads.update(*job[1:])
        action = schedule.due(settings["schedule"], datetime.datetime.now())
        if action:
            start_queue() if action == "start" else stop_queue()
            save_settings()
        away = settings["limit_active_only"] and tray.idle_seconds() > 60
        core.speed[0] = 0 if away else int(settings["limit"]) * 1024
        downloads.tick()
        refresh()
        if downloads.busy() != awake[0]:
            awake[0] = downloads.busy()
            schedule.keep_awake(awake[0])
        if downloads.completed and not downloads.busy():
            downloads.completed = False
            when_done()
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
