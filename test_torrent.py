"""Real transfer between two libtorrent sessions on this machine."""
import os, tempfile, time
import libtorrent as lt
import torrent

src, dst = tempfile.mkdtemp(), tempfile.mkdtemp()
os.makedirs(os.path.join(src, "pack"))
for name in ("a.bin", "b.bin"):
    with open(os.path.join(src, "pack", name), "wb") as f:
        f.write(os.urandom(2 * 1048576))
files = lt.file_storage()
lt.add_files(files, os.path.join(src, "pack"))
made = lt.create_torrent(files)
lt.set_piece_hashes(made, src)
info = lt.torrent_info(made.generate())
seeder = lt.session({"listen_interfaces": "127.0.0.1:6899", "allow_multiple_connections_per_ip": True})
seeder.add_torrent({"ti": info, "save_path": src})
time.sleep(2)
began = time.time()
key, path = torrent.download(lt.make_magnet_uri(info) + "&x.pe=127.0.0.1:6899", dst, lambda *a: None,
                             lambda: time.time() - began > 90, choose=lambda names: ([0], [0]))
seen = []
# two finished peers normally hang up at once; keep them so the peer list can be checked
for ses in (seeder, torrent.session()):
    ses.apply_settings({"close_redundant_connections": False})
_, again = torrent.download(lt.make_magnet_uri(info) + "&tr=udp://127.0.0.1:1/announce&x.pe=127.0.0.1:6899",
                            tempfile.mkdtemp(), lambda *a: None, lambda: time.time() - began > 150,
                            seed_minutes=0.05, detail=seen.append)
last = seen[-1]
assert [size for _, size, _ in last["files"]] == [2 * 1048576] * 2, last
assert all(got == size for _, size, got in last["files"]) and last["pieces"] and all(last["pieces"]), last
assert any(url.startswith("udp://127.0.0.1:1") for url, _ in last["trackers"]), last
assert any(d.get("peers") for d in seen), "no peer was ever listed"
done = [n for n in ("a.bin", "b.bin") if os.path.exists(os.path.join(path, n))]
assert "a.bin" in done and os.path.getsize(os.path.join(path, "a.bin")) == 2 * 1048576, done
assert torrent.download(lt.make_magnet_uri(info) + "&x.pe=127.0.0.1:6899", dst, lambda *a: None,
                        lambda: time.time() - began > 180, seen=lambda k: k == key)[1] is None
print("torrent ok")
