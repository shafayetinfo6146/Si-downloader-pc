"""Notification-area icon, written directly on the Windows API."""
import ctypes, sys, threading
from ctypes import wintypes

WM_DESTROY, WM_APP, WM_NULL = 0x0002, 0x8000, 0x0000
CLICK, DOUBLE, RIGHT = 0x0202, 0x0203, 0x0205
ITEMS = [(1, "show"), (2, "stop_all"), (3, "quit")]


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


def start(chosen, labels):
    """Shows the icon. chosen(name) is called from the icon's thread. True when it appeared."""
    if sys.platform != "win32":
        return False
    result, ready = [False], threading.Event()
    threading.Thread(target=_run, args=(chosen, labels, result, ready), daemon=True).start()
    ready.wait(10)
    return result[0]


def _run(chosen, labels, result, ready):
    try:
        _loop(chosen, labels, result, ready)
    finally:
        ready.set()


def _loop(chosen, labels, result, ready):
    user, shell, kernel = ctypes.WinDLL("user32"), ctypes.WinDLL("shell32"), ctypes.WinDLL("kernel32")
    handle, uint, ptr = ctypes.c_void_p, wintypes.UINT, ctypes.c_size_t
    proc_type = ctypes.WINFUNCTYPE(ctypes.c_ssize_t, handle, uint, ptr, ctypes.c_ssize_t)

    class WindowClass(ctypes.Structure):
        _fields_ = [("style", uint), ("proc", proc_type), ("cls_extra", ctypes.c_int), ("wnd_extra", ctypes.c_int),
                    ("instance", handle), ("icon", handle), ("cursor", handle), ("background", handle),
                    ("menu", wintypes.LPCWSTR), ("name", wintypes.LPCWSTR)]

    class IconData(ctypes.Structure):
        _fields_ = [("size", wintypes.DWORD), ("window", handle), ("id", uint), ("flags", uint),
                    ("message", uint), ("icon", handle), ("tip", ctypes.c_wchar * 128),
                    ("state", wintypes.DWORD), ("state_mask", wintypes.DWORD), ("info", ctypes.c_wchar * 256),
                    ("version", uint), ("title", ctypes.c_wchar * 64), ("info_flags", wintypes.DWORD),
                    ("guid", ctypes.c_byte * 16), ("balloon_icon", handle)]

    def declare(dll, name, result_type, *args):
        fn = getattr(dll, name)
        fn.restype, fn.argtypes = result_type, args
        return fn

    default = declare(user, "DefWindowProcW", ctypes.c_ssize_t, handle, uint, ptr, ctypes.c_ssize_t)
    register = declare(user, "RegisterClassW", wintypes.ATOM, ctypes.POINTER(WindowClass))
    create = declare(user, "CreateWindowExW", handle, wintypes.DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR,
                     wintypes.DWORD, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                     handle, handle, handle, handle)
    module = declare(kernel, "GetModuleHandleW", handle, wintypes.LPCWSTR)(None)
    load_icon = declare(user, "LoadIconW", handle, handle, handle)
    extract = declare(shell, "ExtractIconW", handle, handle, wintypes.LPCWSTR, uint)
    notify = declare(shell, "Shell_NotifyIconW", wintypes.BOOL, wintypes.DWORD, ctypes.POINTER(IconData))
    new_menu = declare(user, "CreatePopupMenu", handle)
    append = declare(user, "AppendMenuW", wintypes.BOOL, handle, uint, ptr, wintypes.LPCWSTR)
    track = declare(user, "TrackPopupMenu", ctypes.c_int, handle, uint, ctypes.c_int, ctypes.c_int,
                    ctypes.c_int, handle, handle)
    destroy_menu = declare(user, "DestroyMenu", wintypes.BOOL, handle)
    cursor = declare(user, "GetCursorPos", wintypes.BOOL, ctypes.POINTER(wintypes.POINT))
    foreground = declare(user, "SetForegroundWindow", wintypes.BOOL, handle)
    post = declare(user, "PostMessageW", wintypes.BOOL, handle, uint, ptr, ctypes.c_ssize_t)
    get = declare(user, "GetMessageW", wintypes.BOOL, ctypes.POINTER(wintypes.MSG), handle, uint, uint)
    dispatch = declare(user, "DispatchMessageW", ctypes.c_ssize_t, ctypes.POINTER(wintypes.MSG))

    def on_message(window, message, wparam, lparam):
        if message == WM_APP and lparam in (CLICK, DOUBLE):
            chosen("show")
        elif message == WM_APP and lparam == RIGHT:
            menu, point = new_menu(), wintypes.POINT()
            for number, name in ITEMS:
                append(menu, 0, number, labels[name])
            cursor(ctypes.byref(point))
            foreground(window)  # otherwise the menu would not close when clicked away
            picked = track(menu, 0x0100 | 0x0002, point.x, point.y, 0, window, None)
            post(window, WM_NULL, 0, 0)
            destroy_menu(menu)
            if picked:
                chosen(dict(ITEMS)[picked])
        return default(window, message, wparam, lparam)

    callback = proc_type(on_message)
    cls = WindowClass(proc=callback, instance=module, name="SIDownloaderTray")
    register(ctypes.byref(cls))
    window = create(0, cls.name, "SI Downloader", 0, 0, 0, 0, 0, None, None, module, None)
    icon = extract(module, sys.executable, 0) or load_icon(None, 32512)
    data = IconData(size=ctypes.sizeof(IconData), window=window, id=1, flags=0x1 | 0x2 | 0x4,
                    message=WM_APP, icon=icon, tip="SI Downloader")
    result[0] = bool(window and notify(0, ctypes.byref(data)))
    ready.set()
    message = wintypes.MSG()
    while result[0] and get(ctypes.byref(message), None, 0, 0) > 0:
        dispatch(ctypes.byref(message))
