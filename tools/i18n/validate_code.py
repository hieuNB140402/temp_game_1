#!/usr/bin/env python3
"""Every player-visible literal of the GDScript files must have a Vietnamese entry: python3 tools/i18n/validate_code.py <dir or file> [...]
Candidates come from scan_code.py (heuristic). A literal passes when it is a key of data/i18n/vi_*.json, in keep.json ("keep" or "words" only), or in data/i18n/code_ignore.json
({"ignore": [exact literals that are not player text: node names, ids, signal names...]}). A format literal passes by its template (the text with %d / %s as written in the code).
Exit code 1 while anything is untranslated."""
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scan_code import candidates

root = os.getcwd()
table, keep, words, ignore = set(), set(), set(), set()
for f in glob.glob(os.path.join(root, 'data', 'i18n', 'vi_*.json')):
    table |= {k for k in json.load(open(f, encoding='utf-8')) if not k.startswith('_')}
kp = os.path.join(root, 'data', 'i18n', 'keep.json')
if os.path.exists(kp):
    d = json.load(open(kp, encoding='utf-8')); keep = set(d.get('keep', [])); words = set(d.get('words', []))
ip = os.path.join(root, 'data', 'i18n', 'code_ignore.json')
if os.path.exists(ip): ignore = set(json.load(open(ip, encoding='utf-8')).get('ignore', []))
paths = []
for a in sys.argv[1:]:
    if os.path.isdir(a):
        for d_, _, fs in os.walk(a):
            paths += [os.path.join(d_, f) for f in sorted(fs) if f.endswith('.gd')]
    else: paths.append(a)
bad = 0
seen = set()
for p in paths:
    for path, n, s, flags in candidates(p):
        s = s.replace('\\n', '\n').replace('\\"', '"')
        if s in table or s in keep or s in ignore or s in seen: continue
        ws = [w for w in __import__('re').findall(r'[A-Za-z]+', s)]
        if ws and all(w in words or w in keep for w in ws): continue
        seen.add(s); bad += 1
        print('UNTRANSLATED %s:%d  %s  %s' % (path, n, json.dumps(s, ensure_ascii=False), ' '.join(flags)))
print('%d untranslated literals in %d files' % (bad, len(paths)))
sys.exit(1 if bad else 0)
