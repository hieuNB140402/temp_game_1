import sys, os, json, base64, re
sys.path.insert(0, ".")
from mcpc import Client

ROOT = "/home/hieunb/Android/Game/temp_game_1"
c = Client(ROOT, "art_src/pixel-art-mcp")
SCR = "/tmp/claude-1000/s/076808565212/scratchpad/pam/"

def say(r, label):
    if "error" in r or r.get("isError"):
        print("!!", label, r.get("error") or r["text"]); sys.exit(1)
    return r
def shot(name, tool="render_preview", **kw):
    r = say(c.call(tool, docId=doc, **kw), name)
    for i, img in enumerate(r["images"]):
        open(f"{SCR}{name}{i}.png", "wb").write(base64.b64decode(img))
def RL(spec, width):
    """Run-length row: 'o1 l5 _3' -> 'oLLLLL___'."""
    out = "".join(tok[0] * int(tok[1:]) for tok in spec.split())
    assert len(out) == width, (spec, len(out), width)
    return out

HEX = ["#0f1117", "#1b191c", "#343136", "#58545a", "#78707a",
       "#7a2412", "#c8340e", "#f46212", "#ff9a1e", "#ffd042", "#fff096"]
say(c.call("load_palette", name="hellfire", source=HEX), "palette")
say(c.call("define_ramp", paletteId="hellfire", name="fire", indices=[6, 7, 8, 9, 10, 11]), "ramp")
r = say(c.call("create_document", name="hell_ember_icon", kind="icon", width=32, height=32, paletteId="hellfire"), "doc")
doc = re.search(r'doc_\d+', r["text"][0]).group(0)
say(c.call("rename_layer", docId=doc, layerId="layer_1", name="coal"), "rename")
L = {"o": 1, "d": 2, "m": 3, "l": 4, "h": 5, "r": 6, "R": 7, "O": 8, "L": 9, "y": 10, "w": 11}

# ---- coal body (x = 5..27, y = 13..29), light from the top-left
coal = [
 "_7 o8 _8",
 "_5 o1 h2 l4 m2 d2 o1 _6",
 "_3 o1 h3 l5 m4 d2 o1 _4",
 "_2 o1 h2 l8 m4 d2 o1 _3",
 "_1 o1 h1 l9 m6 d2 o1 _2",
 "_1 o1 h1 l8 m8 d2 o1 _1",
 "o1 h1 l8 m9 d2 o1 _1",
 "o1 l8 m11 d2 o1",
 "o1 l6 m13 d2 o1",
 "o1 l5 m13 d3 o1",
 "o1 l4 m14 d3 o1",
 "o1 l2 m15 d3 o1 _1",
 "_1 o1 l1 m14 d4 o1 _1",
 "_2 o1 m13 d4 o1 _2",
 "_3 o1 m11 d4 o1 _3",
 "_5 o1 m4 d7 o1 _5",
 "_7 o8 _8",
]
say(c.call("draw_grid", docId=doc, x=5, y=13, legend=L, rows=[RL(s, 23) for s in coal]), "coal")
# facet edges (dark creases) and chips of highlight
def path(pts, col, w=1):
    say(c.call("draw_path", docId=doc, points=[{"x": x, "y": y} for x, y in pts], c=col, width=w, curve=False), "path")
path([(8, 19), (11, 21), (13, 24), (12, 27)], 2)
path([(21, 15), (20, 18), (22, 21)], 2)
path([(10, 16), (12, 17)], 5)
path([(8, 21), (9, 23)], 5)
# ---- lava cracks: dark ember edge, bright orange body, hot core line near the centre
cracks = [
 [(16, 22), (14, 20), (14, 18), (12, 17), (12, 15)],
 [(16, 22), (18, 20), (20, 19), (21, 17), (23, 16)],
 [(16, 22), (18, 24), (19, 26), (21, 27)],
 [(16, 22), (13, 23), (11, 25), (9, 25), (8, 23)],
 [(16, 22), (15, 25), (14, 27)],
]
for cr in cracks:
    path(cr, 7)
for cr in cracks:
    path(cr[:4], 8)
for cr in cracks[:2]:
    path(cr[:3], 10)
say(c.call("draw_grid", docId=doc, x=13, y=20, legend=L, rows=[
    "..OO..", ".OLLO.", "OLyyLO", "OLywLO", ".OLLO.", "..OO.."]), "core")
say(c.call("set_pixels", docId=doc, pixels=[{"x": 12, "y": 21, "c": 6}, {"x": 20, "y": 22, "c": 6}, {"x": 17, "y": 26, "c": 6},
    {"x": 10, "y": 19, "c": 6}, {"x": 22, "y": 18, "c": 6}, {"x": 13, "y": 26, "c": 6}]), "embers")

# ---- flame layer (above the coal), 17 wide, anchored at x=8, y=1
say(c.call("add_layer", docId=doc, name="flame"), "layer")
W = 17
frows = [
 "________R________",
 "_______RR________",
 "_______ROR_______",
 "______ROOR_______",
 "_R____ROLOR______",
 "_RO___ROLLOR_R___",
 "_ROR__ROLLLOR_R__",
 "_ROOR_ROLLLLOROR_",
 "_RROLRROLLyLLOOR_",
 "_ROOLLOLLyyLLLOR_",
 "_ROLLLLLyywyLLLR_",
 "__ROLLLyywwyyLLR_",
 "__ROLLLyywwyLLR__",
 "___RROLLyyyLLRR__",
]
for r in frows: assert len(r) == W, (r, len(r))

def sheared(rows, lean, drop_top=0):
    out = []
    n = len(rows)
    for r, row in enumerate(rows):
        s = round(lean * (n - 1 - r) / (n - 1))
        row = ("_" * s + row)[:W] if s >= 0 else (row[-s:] + "_" * (-s))
        out.append(row)
    return out[drop_top:] if drop_top else out
variants = [(0, 0), (1, 0), (0, 1), (-1, 0)]
def paint_flame(frame, lean, drop):
    rows = ["_" * W] * 14
    body = sheared(frows, lean, drop)
    rows = (rows[: 14 - len(body)] + body)
    say(c.call("draw_grid", docId=doc, layerId="flame", frame=frame, x=8, y=1, legend=L, rows=rows), "flame")
paint_flame(0, *variants[0])
for f in (1, 2, 3):
    say(c.call("add_frame", docId=doc, copyFrom=0, durationMs=110), "frame")
    paint_flame(f, *variants[f])
spark = [[(13, 3), (19, 5)], [(20, 2), (11, 6)], [(12, 4), (18, 1)], [(19, 3), (10, 5)]]
for f, pts in enumerate(spark):
    say(c.call("set_pixels", docId=doc, layerId="flame", frame=f, pixels=[{"x": x, "y": y, "c": 10 if (x + f) % 2 else 9} for x, y in pts]), "spark")
say(c.call("set_frame_duration", docId=doc, frame=0, ms=110, to=3), "dur")
say(c.call("tag_frames", docId=doc, tag="idle", **{"from": 0, "to": 3}, direction="forward"), "tag")
shot("c_f0", scale=14, frame=0)
shot("c_frames", tool="render_frames", scale=8)
v = say(c.call("validate_document", docId=doc), "validate"); print("validate:", v["text"][0][:600])
c.call("save_project")
print("done", doc)
c.close()
