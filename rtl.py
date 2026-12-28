"""Right-to-left layout: flips a finished window for Arabic, Persian and Urdu."""
from tkinter import ttk
import lang

FLIP = {"left": "right", "right": "left"}
ANCHORS = {"w": "e", "e": "w", "nw": "ne", "ne": "nw", "sw": "se", "se": "sw"}  # "center" stays


def on():
    return lang.current[0] in lang.RTL


def mirror(widget):
    if on():
        _flip(widget)


def _flip(widget):
    grid = []
    for child in widget.winfo_children():
        manager = child.winfo_manager()
        if manager == "pack":
            info = child.pack_info()
            child.pack_configure(side=FLIP.get(str(info["side"]), info["side"]),
                                 anchor=ANCHORS.get(str(info["anchor"]), str(info["anchor"])))
        elif manager == "grid":
            grid.append((child, child.grid_info()))
        if isinstance(child, ttk.Treeview):
            columns = [str(c) for c in child.cget("columns")]
            if columns:
                child.configure(displaycolumns=columns[::-1])
                for column in columns:
                    child.column(column, anchor="e")
                    child.heading(column, anchor="e")
        _flip(child)
    if grid:
        last = max(int(i["column"]) + int(i["columnspan"]) - 1 for _, i in grid)
        for child, info in grid:
            child.grid_configure(column=last - int(info["column"]) - int(info["columnspan"]) + 1,
                                 sticky=str(info["sticky"]).translate(str.maketrans("ew", "we")))
