#!/usr/bin/env python3
"""The code read before the splash screen shows: the autoloads, Splash.gd and every script they name (a class_name, an autoload or a preload is read with the
script that names it). One name of a battle class there brings in the whole battle, 2 MB and some 5 s on the Pixel 3 (Tasks 20.115 and 20.202).
Also: a bare free() compiles in the editor and in a debug build but not in a release build, where the script and all that name it then fail to load.
usage: python3 tests/test_start_code.py   (from the project folder)"""
import collections
import os
import re
import sys

LIMIT_KB = 520
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
raw, names = {}, {}
for top in ("autoload", "scenes", "tests/autoplay"):
    for folder, _, files in os.walk(os.path.join(ROOT, top)):
        for f in files:
            if f.endswith(".gd"):
                path = os.path.relpath(os.path.join(folder, f), ROOT)
                raw[path] = open(os.path.join(folder, f), encoding="utf-8").read()
                m = re.search(r"^class_name (\w+)", raw[path], re.M)
                if m:
                    names[m[1]] = path
autoloads = dict(re.findall(r'^(\w+)="\*res://(.+)"$', open(os.path.join(ROOT, "project.godot"), encoding="utf-8").read(), re.M))
names.update(autoloads)


def code(path):
    return re.sub(r"#.*", "", re.sub(r'"(?:\\.|[^"\\\n])*"', '""', raw[path]))


def named(path):
    out = {names[w] for w in re.findall(r"\b[A-Z]\w+\b", code(path)) if w in names and names[w] != path}
    for q in re.findall(r'preload\("res://([^"]+)"\)', raw[path]):
        if q in raw:
            out.add(q)
        elif q.endswith(".tscn"):
            out |= {s for s in re.findall(r'path="res://([^"]+\.gd)"', open(os.path.join(ROOT, q), encoding="utf-8").read()) if s in raw}
    return out


came = {p: None for p in list(autoloads.values()) + ["scenes/boot/Splash.gd"] if p in raw}
queue = collections.deque(came)
while queue:
    a = queue.popleft()
    for b in sorted(named(a)):
        if b not in came:
            came[b] = a
            queue.append(b)
kb = sum(len(raw[p].encode()) for p in came) // 1024
bad = 0
print(f"read before the splash screen: {len(came)} scripts, {kb} KB (at most {LIMIT_KB})")
if kb > LIMIT_KB:
    bad += 1
    way = next((p for p in came if p == "scenes/battle/BattleFSM.gd"), max(came, key=lambda p: len(raw[p])))
    chain = [way]
    while came[chain[-1]]:
        chain.append(came[chain[-1]])
    print("  FAIL too much; for example " + " < ".join(chain))
for p in raw:
    for i, line in enumerate(code(p).split("\n"), 1):
        if re.search(r"(?<![.\w])free\(\)", line):
            bad += 1
            print(f"  FAIL {p}:{i} a bare free() does not compile in a release build: queue_free()")
print("test_start_code: " + ("%d failed" % bad if bad else "passed"))
sys.exit(1 if bad else 0)
