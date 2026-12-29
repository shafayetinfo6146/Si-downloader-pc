"""Where things are kept. A portable.txt beside the program keeps everything in its own folder."""
import os, sys

HERE = os.path.dirname(sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__))
PORTABLE = os.path.exists(os.path.join(HERE, "portable.txt"))
HOME = os.path.expanduser("~")
if os.environ.get("APPDATA") or sys.platform == "win32":
    _user_data = os.environ.get("APPDATA") or HOME
elif sys.platform == "darwin":
    _user_data = os.path.join(HOME, "Library", "Application Support")
else:
    _user_data = os.environ.get("XDG_DATA_HOME") or os.path.join(HOME, ".local", "share")
DATA = os.path.join(HERE, "data") if PORTABLE else os.path.join(_user_data, "SI Downloader")
DOWNLOADS = os.path.join(HERE, "Downloads") if PORTABLE else os.path.join(HOME, "Downloads", "SI Downloader")
EXTENSION = os.path.join(HERE, "extension") if PORTABLE or sys.platform != "win32" else os.path.join(HOME, "SI Downloader Extension")
VAULT = os.path.join(HERE, "Vault") if PORTABLE else os.path.join(HOME, "SI Downloader Vault")
PORT = 47615


def token():
    """Secret that lets programs on this PC (not web pages) use the local API."""
    path = os.path.join(DATA, "api-token")
    try:
        with open(path, encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        os.makedirs(DATA, exist_ok=True)
        value = os.urandom(24).hex()
        with open(path, "w", encoding="utf-8") as f:
            f.write(value)
        return value

VERSION = "3.1"
try:
    from build_info import BUILD  # written by the build
except ImportError:
    BUILD = 0
