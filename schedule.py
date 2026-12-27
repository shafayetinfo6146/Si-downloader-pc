"""When to start and stop the queue, and what Windows should do afterwards."""
import ctypes, datetime, subprocess, sys

DEFAULT = {"on": False, "start": "23:00", "stop": "", "repeat": "daily", "days": [0, 1, 2, 3, 4, 5, 6],
           "date": "", "after": "nothing", "fired": {}}
AFTER = ["nothing", "shutdown", "sleep", "hibernate", "exit"]
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"


def check(s):
    """Raises ValueError for a schedule that could never run."""
    datetime.datetime.strptime(s["start"], "%H:%M")
    if s["stop"]:
        datetime.datetime.strptime(s["stop"], "%H:%M")
    if s["stop"] == s["start"] or s["after"] not in AFTER:
        raise ValueError("bad schedule")
    if s["repeat"] == "once":
        datetime.datetime.strptime(s["date"], "%Y-%m-%d")
    elif not s["days"]:
        raise ValueError("no days")


def _just_passed(clock, now):
    t = datetime.datetime.strptime(clock, "%H:%M")
    at = now.replace(hour=t.hour, minute=t.minute, second=0, microsecond=0)
    return datetime.timedelta(0) <= now - at < datetime.timedelta(minutes=2)


def due(s, now):
    """"start", "stop" or None. Each fires once a day; s["fired"] remembers it."""
    if not s["on"]:
        return None
    today = now.date().isoformat()
    if s["stop"] and s["fired"].get("stop") != today and _just_passed(s["stop"], now):
        s["fired"]["stop"] = today
        return "stop"
    wanted = today == s["date"] if s["repeat"] == "once" else now.weekday() in s["days"]
    stamp = f"{today} {s['start']}"
    if wanted and s["fired"].get("start") != stamp and _just_passed(s["start"], now):
        s["fired"]["start"] = stamp
        return "start"
    return None


def power(action):
    if sys.platform != "win32":
        return
    if action == "shutdown":
        subprocess.Popen(["shutdown", "/s", "/t", "0"])
    elif action in ("sleep", "hibernate"):
        ctypes.windll.PowrProf.SetSuspendState(action == "hibernate", False, False)


def keep_awake(on):
    """Stops Windows sleeping while something downloads; the screen may still turn off."""
    if sys.platform == "win32":
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000001 if on else 0x80000000)


def autostart(command=None, value=None):
    """Reads the start-with-Windows setting, or sets it when value is True or False."""
    if sys.platform != "win32":
        return False
    import winreg
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
        if value is None:
            try:
                winreg.QueryValueEx(key, "SIDownloader")
                return True
            except OSError:
                return False
        if value:
            winreg.SetValueEx(key, "SIDownloader", 0, winreg.REG_SZ, command)
        else:
            try:
                winreg.DeleteValue(key, "SIDownloader")
            except OSError:
                pass
        return value
