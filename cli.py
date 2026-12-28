"""si-cli: control SI Downloader from a terminal or from an AI assistant (MCP)."""
import argparse, json, os, subprocess, sys, time, urllib.error, urllib.request
import paths


def call(request):
    req = urllib.request.Request(f"http://127.0.0.1:{paths.PORT}/api", json.dumps(request).encode(),
                                 {"X-SI-Token": paths.token()})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # never via a proxy
    for attempt in range(30):
        try:
            with opener.open(req, timeout=20) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            raise RuntimeError(f"SI Downloader refused the request ({e.code})")
        except (urllib.error.URLError, ConnectionError):
            app = os.path.join(paths.HERE, "SIDownloader.exe" if sys.platform == "win32" else "SIDownloader")
            if attempt == 0 and os.path.exists(app):
                subprocess.Popen([app, "--hidden"])
            elif not os.path.exists(app):
                break
            time.sleep(1)
    raise RuntimeError("SI Downloader is not running")


def schema(**props):
    return {"type": "object", "properties": {k: {"type": "string", "description": v} for k, v in props.items()},
            "required": list(props)}


TOOLS = [
    {"name": "list_downloads", "description": "List downloads with their ids and status", "inputSchema": schema()},
    {"name": "add_download", "description": "Download a video page, file, magnet or torrent link",
     "inputSchema": schema(url="The link")},
    *[{"name": f"{verb}_download", "description": f"{verb.title()} a download", "inputSchema": schema(id="Download id")}
      for verb in ("pause", "resume", "remove")],
]


def answer(message):
    """One MCP (JSON-RPC) message in, the reply out, or None for notifications."""
    method, params = message.get("method"), message.get("params") or {}
    if "id" not in message:
        return None
    reply = {"jsonrpc": "2.0", "id": message["id"]}
    if method == "initialize":
        reply["result"] = {"protocolVersion": params.get("protocolVersion", "2025-06-18"),
                           "capabilities": {"tools": {}}, "serverInfo": {"name": "si-downloader", "version": "1.0"}}
    elif method == "ping":
        reply["result"] = {}
    elif method == "tools/list":
        reply["result"] = {"tools": TOOLS}
    elif method == "tools/call":
        args, name = params.get("arguments") or {}, params.get("name", "")
        try:
            if name not in [t["name"] for t in TOOLS]:
                raise RuntimeError("Unknown tool")
            result = call({**args, "action": name.split("_")[0]})
            reply["result"] = {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False)}]}
        except Exception as e:
            reply["result"] = {"content": [{"type": "text", "text": str(e)}], "isError": True}
    else:
        reply["error"] = {"code": -32601, "message": "Method not found"}
    return reply


def main(argv=None):
    p = argparse.ArgumentParser(prog="si-cli", description="SI Downloader command line")
    sub = p.add_subparsers(dest="action", required=True)
    add = sub.add_parser("add", help="add a link")
    add.add_argument("url")
    add.add_argument("--quality", default="1080")
    add.add_argument("--later", action="store_true", help="put it in the queue")
    sub.add_parser("list", help="show downloads")
    for verb in ("pause", "resume", "remove"):
        sub.add_parser(verb, help=f"{verb} one download").add_argument("id")
    sub.add_parser("mcp", help="run as an MCP server")
    args = vars(p.parse_args(argv))
    for stream in (sys.stdin, sys.stdout):
        stream.reconfigure(encoding="utf-8", errors="replace")
    if args["action"] == "mcp":
        for line in sys.stdin:
            try:
                reply = answer(json.loads(line))
            except (ValueError, AttributeError):
                continue
            if reply:
                print(json.dumps(reply), flush=True)
        return 0
    try:
        result = call(args)
    except RuntimeError as e:
        print(e, file=sys.stderr)
        return 1
    if args["action"] == "list":
        for d in result["downloads"]:
            print(f"{d['id']}  {d['status']:<12} {d['progress']:<6} {d['name']}")
    else:
        print("OK" if result.get("ok") else "Not done")
    return 0 if args["action"] == "list" or result.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
