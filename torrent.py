"""Torrent and magnet downloads (uses the BSD-licensed libtorrent library)."""
import os, threading, time
import engine

_lock, _session = threading.Lock(), None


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
    if source.startswith(("http://", "https://")):
        with engine._open(source) as r:
            data = r.read(10_000_000)
    else:
        with open(source, "rb") as f:
            data = f.read(10_000_000)
    params = lt.add_torrent_params()
    params.ti = lt.torrent_info(lt.bdecode(data))
    return params


def download(source, folder, progress, stopped, limit=lambda: 0, choose=None, seen=None, seed_minutes=0):
    """Returns (info hash, path). path is None when seen(hash) says it is already on the PC.

    progress(done, total, speed, note); choose(names) returns the wanted indexes or None.
    """
    lt, ses = lib(), session()
    params = _params(source)
    os.makedirs(folder, exist_ok=True)
    params.save_path = folder
    params.flags &= ~(lt.torrent_flags.auto_managed | lt.torrent_flags.paused)
    handle = ses.add_torrent(params)

    def wait(seconds=0.5):
        if stopped():
            raise engine.Cancelled()
        ses.apply_settings({"download_rate_limit": int(limit())})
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
        files = info.files()
        if choose and files.num_files() > 1:
            handle.pause()
            wanted = choose([files.file_path(i) for i in range(files.num_files())])
            if not wanted:
                raise engine.Cancelled()
            handle.prioritize_files([4 if i in wanted else 0 for i in range(files.num_files())])
            handle.resume()
            time.sleep(1)  # priorities apply asynchronously
        while True:
            status = wait()
            if status.is_finished or status.is_seeding:
                break
            progress(status.total_wanted_done, status.total_wanted, status.download_rate,
                     f"{status.num_peers} peers")
        until = time.time() + seed_minutes * 60
        while time.time() < until and not stopped():
            status = handle.status()
            progress(status.total_wanted_done, status.total_wanted, status.upload_rate, "Seeding")
            time.sleep(1)
        return key, os.path.join(folder, info.name())
    finally:
        ses.remove_torrent(handle)  # the downloaded files stay
