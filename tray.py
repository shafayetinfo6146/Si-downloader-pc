"""How long the person has been away (the tray icon itself is Qt's)."""
import ctypes, sys
from ctypes import wintypes

def idle_seconds():
    """How long since the last key press or mouse move."""
    if sys.platform != "win32":
        return 0

    class Last(ctypes.Structure):
        _fields_ = [("size", wintypes.UINT), ("tick", wintypes.DWORD)]

    last = Last(ctypes.sizeof(Last), 0)
    ctypes.windll.user32.GetLastInputInfo(ctypes.byref(last))
    ctypes.windll.kernel32.GetTickCount.restype = wintypes.DWORD
    return ((ctypes.windll.kernel32.GetTickCount() - last.tick) & 0xFFFFFFFF) / 1000
