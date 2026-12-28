"""FTP against a small local server, and the IDM-style command-line switches."""
import os, socket, socketserver, tempfile, threading, time
import app, engine

data = os.urandom(5 * 1048576)
limit = [0, 100]  # connections open now, most allowed


class Ftp(socketserver.StreamRequestHandler):
    def say(self, text):
        self.wfile.write((text + "\r\n").encode())

    def handle(self):
        limit[0] += 1
        try:
            if limit[0] > limit[1]:
                return self.say("421 Too many connections")
            self.talk()
        except OSError:
            pass
        finally:
            limit[0] -= 1

    def talk(self):
        self.say("220 ready")
        rest, passive = 0, None
        for line in self.rfile:
            word, _, arg = line.decode().strip().partition(" ")
            word = word.upper()
            if word == "USER":
                self.say("331 password")
            elif word == "PASS":
                self.say("230 in" if arg == "s:ecret" else "530 no")
            elif word == "TYPE":
                self.say("200 ok")
            elif word == "SIZE":
                self.say(f"213 {len(data)}" if arg == "pub/big file.bin" else "550 no")
            elif word == "REST":
                rest = int(arg)
                self.say("350 ok")
            elif word == "PASV":
                passive = socket.create_server(("127.0.0.1", 0))
                port = passive.getsockname()[1]
                self.say(f"227 Entering Passive Mode (127,0,0,1,{port >> 8},{port & 255})")
            elif word == "RETR":
                self.say("150 sending")
                conn = passive.accept()[0]
                passive.close()
                try:
                    for i in range(rest, len(data), 65536):
                        conn.sendall(data[i:i + 65536])
                        time.sleep(0.01)
                except OSError:
                    pass
                conn.close()
                self.say("226 done")
                rest = 0
            else:
                self.say("502 no")


class Server(socketserver.ThreadingTCPServer):
    daemon_threads = True


server = Server(("127.0.0.1", 0), Ftp)
threading.Thread(target=server.serve_forever, daemon=True).start()
url = f"ftp://me:s%3Aecret@127.0.0.1:{server.server_address[1]}/pub/big%20file.bin"
for most in (100, 2):  # the second server refuses extra connections
    limit[1] = most
    out = engine.download(url, tempfile.mkdtemp(), lambda *a: None, lambda: False)
    assert os.path.basename(out) == "big file.bin" and open(out, "rb").read() == data, most
    time.sleep(1)
print("ftp ok")
out = engine.download(url, tempfile.mkdtemp(), lambda *a: None, lambda: False, filename="..\\mine.dat")
assert os.path.basename(out) == "mine.dat"
server.shutdown()

assert app.switches(["--hidden"]) == [] and app.switches(["magnet:?x"]) == []
add, queue = app.switches(["/D", "http://x/a.zip", "/p", "some folder", "/f", "b.zip", "/n", "/q", "/s"])
assert add["url"] == "http://x/a.zip" and add["filename"] == "b.zip" and os.path.isabs(add["folder"])
assert add["silent"] and add["quit"] and not add["popup"] and not add["later"] and queue == {"action": "queue"}
assert app.is_file("ftp://h/readme") and not app.is_file("http://h/watch")
o = app.options("1080", False, "t", None, "", "100% mine.mp4")
assert o["outtmpl"].endswith("100%% mine.%(ext)s")
app.speed[0], app.limits["a"] = 0, 2048
assert app.cap("a#1") == 2048 and app.cap("b#1") == 0
app.speed[0] = 1024
assert app.cap("a#1") == 1024
print("switches ok")
