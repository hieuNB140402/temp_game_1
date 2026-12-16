import sys, os, re
sys.path.insert(0, ".")
from mcpc import Client
c = Client("/home/hieunb/Android/Game/temp_game_1", "art_src/pixel-art-mcp")
def ok(r, l):
    if "error" in r or r.get("isError"): print("!!", l, r.get("error") or r["text"]); sys.exit(1)
    return r
HEX = ["#0f1117", "#1b191c", "#343136", "#58545a", "#78707a", "#7a2412", "#c8340e", "#f46212", "#ff9a1e", "#ffd042", "#fff096",
       "#7a5414", "#c88c1e", "#ffc83c", "#ffeb96", "#184c6e", "#2c8cbe", "#6ed7f0", "#c8f5ff", "#464c5c", "#788094", "#b4bccc",
       "#462c1e", "#704628", "#a06e3c", "#286e3c", "#5ac864", "#c8b896", "#ebdebe"]
ok(c.call("load_palette", name="ui_dark", source=HEX), "pal")

def frame(name, ring_hi, ring_lo, fill, fill_hi, fill_lo, stud=None):
    r = ok(c.call("create_document", name=name, kind="sprite", width=24, height=24, paletteId="ui_dark"), "doc")
    d = re.search(r'doc_\d+', r["text"][0]).group(0)
    def R(x, y, w, h, col): ok(c.call("draw_rect", docId=d, x=x, y=y, w=w, h=h, c=col, filled=True), "rect")
    def Ln(x0, y0, x1, y1, col): ok(c.call("draw_line", docId=d, x0=x0, y0=y0, x1=x1, y1=y1, c=col), "line")
    R(0, 0, 24, 24, 1)                    # outer outline
    R(1, 1, 22, 22, ring_lo)              # bevel ring (shadow side)
    Ln(1, 1, 21, 1, ring_hi); Ln(1, 1, 1, 21, ring_hi)   # lit top/left edges
    R(2, 2, 20, 20, 1)                    # inner dark line
    R(3, 3, 18, 18, fill)
    Ln(3, 3, 19, 3, fill_hi); Ln(3, 3, 3, 19, fill_hi)
    Ln(4, 20, 20, 20, fill_lo); Ln(20, 4, 20, 20, fill_lo)
    s = stud if stud is not None else ring_hi
    for (x, y) in [(3, 3), (4, 3), (3, 4), (20, 3), (19, 3), (20, 4), (3, 20), (4, 20), (3, 19), (20, 20), (19, 20), (20, 19)]:
        ok(c.call("set_pixels", docId=d, pixels=[{"x": x, "y": y, "c": s}]), "stud")
    ok(c.call("set_pixels", docId=d, pixels=[{"x": 0, "y": 0, "c": 0}, {"x": 23, "y": 0, "c": 0}, {"x": 0, "y": 23, "c": 0}, {"x": 23, "y": 23, "c": 0}]), "corners")
    ok(c.call("export_png", docId=d, name="ui_frames/" + name), "export")
    return d

frame("panel",      14, 12, 2, 3, 1, stud=13)      # gold bevel, dark stone
frame("btn",        22, 20, 3, 4, 2, stud=21)      # steel bevel, stone button
frame("btn_press",  20, 21, 2, 1, 3, stud=20)      # pressed: inverted bevel
frame("btn_hot",    14, 12, 7, 8, 6, stud=15)      # PLAY: red lacquer, gold bevel
frame("nav_active", 9, 8, 6, 7, 2, stud=10)        # selected tab: ember glow
frame("chip",       4, 2, 2, 3, 1, stud=4)         # currency chip: subtle dark bevel
c.call("save_project"); c.close(); print("frames ok")
