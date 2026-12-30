"""Torrent and magnet downloads (uses the BSD-licensed libtorrent library)."""
import os, threading, time
import engine

_lock, _session = threading.Lock(), None
IN_ORDER = [False]  # pieces from the start, so a video can be watched while it arrives


def lib():
    try:
        import libtorrent
    except ImportError as e:  # a missing DLL must not stop the rest of the app
        raise RuntimeError(f"Torrent support could not load: {e}")
    return libtorrent


def session():
    global _session
    with _lock:
        if _session is None:
            _session = lib().session({"listen_interfaces": "0.0.0.0:6881,[::]:6881",
                                      "allow_multiple_connections_per_ip": True})
        return _session


def is_torrent(source):
    return source.startswith("magnet:?") or source.split("?")[0].lower().endswith(".torrent")


def _params(source):
    lt = lib()
    if source.startswith("magnet:?"):
        return lt.parse_magnet_uri(source)
    if source.startswith(("http://", "https://", "ftp://", "ftps://")):
        with engine._open(source) as r:
            data = r.read(10_000_000)
    else:
        with open(source, "rb") as f:
            data = f.read(10_000_000)
    params = lt.add_torrent_params()
    params.ti = lt.torrent_info(lt.bdecode(data))
    return params


def snapshot(handle):
    """What the progress window shows. A part libtorrent cannot give is simply left out."""
    out = {}

    def files():
        info, got = handle.torrent_file(), handle.file_progress()
        store = info.files()
        return [(store.file_path(i), store.file_size(i), got[i]) for i in range(store.num_files())]

    def peers():
        return [(f"{p.ip[0]}:{p.ip[1]}", p.client.decode("utf-8", "replace") if isinstance(p.client, bytes)
                 else str(p.client), p.progress, p.down_speed, p.up_speed) for p in handle.get_peer_info()[:200]]

    def trackers():
        rows = []
        for t in handle.trackers():
            parts = [x for end in t.get("endpoints", []) for x in [end, *end.get("info_hashes", [])]]
            message = next((x["message"] for x in parts if x.get("message")), "")
            fails = any(x.get("fails") for x in parts)
            rows.append((t["url"], message or ("Error" if fails else "OK" if t.get("verified") else "Waiting")))
        return rows

    for name, get in (("files", files), ("peers", peers), ("trackers", trackers),
                      ("pieces", lambda: list(handle.status().pieces))):
        try:
            out[name] = get()
        except Exception:
            pass
    return out


def download(source, folder, progress, stopped, limit=lambda: 0, choose=None, seen=None, seed_minutes=0,
             detail=None, watched=lambda: True, complete=lambda key, path, everything: None):
    """Returns (info hash, path). path is None when seen(hash) says it is already on the PC.

    progress(done, total, speed, note); choose(names) returns the wanted indexes or None.
    """
    lt, ses = lib(), session()
    params = _params(source)
    os.makedirs(folder, exist_ok=True)
    params.save_path = folder
    params.flags &= ~(lt.torrent_flags.auto_managed | lt.torrent_flags.paused)
    handle = ses.add_torrent(params)
    if IN_ORDER[0]:
        handle.set_flags(lt.torrent_flags.sequential_download)

    def report():
        if detail and watched():
            detail(snapshot(handle))

    def wait(seconds=0.5):
        report()
        if stopped():
            raise engine.Cancelled()
        handle.set_download_limit(int(limit()) or -1)
        status = handle.status()
        if status.errc.value():
            raise OSError(status.errc.message())
        time.sleep(seconds)
        return status

    try:
        while not handle.status().has_metadata:
            progress(0, 0, 0, "Fetching info...")
            wait()
        key, info = str(handle.info_hashes().get_best()), handle.torrent_file()
        if seen and seen(key):
            return key, None
        everything = True
        files = info.files()
        if choose and files.num_files() > 1:
            handle.pause()
            picked = choose([files.file_path(i) for i in range(files.num_files())])
            wanted, first = picked or (None, [])
            if not wanted:
                raise engine.Cancelled()
            everything = len(wanted) == files.num_files()
            handle.prioritize_files([(7 if i in first else 4) if i in wanted else 0 for i in range(files.num_files())])
            handle.resume()
            time.sleep(1)  # priorities apply asynchronously
        while True:
            status = wait()
            if status.is_finished or status.is_seeding:
                report()
                break
            progress(status.total_wanted_done, status.total_wanted, status.download_rate,
                     f"{status.num_peers} peers")
        path = os.path.join(folder, info.name())
        complete(key, path, everything)
        until = time.time() + seed_minutes * 60
        while time.time() < until and not stopped():
            status = handle.status()
            progress(status.total_wanted_done, status.total_wanted, status.upload_rate, "Seeding")
            report()
            time.sleep(1)
        return key, path
    finally:
        ses.remove_torrent(handle)  # the downloaded files stay
