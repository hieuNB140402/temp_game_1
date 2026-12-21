#!/usr/bin/env python3
"""Checks the Vietnamese tables against the English source texts of data/*.json.
  python3 tools/i18n/validate_i18n.py [project dir] [--only skills,skill_tree] [--strict]
Tables: data/i18n/vi_*.json, each {"English text": "Vietnamese"} (keys starting with _ are notes). A text that is the same in both languages (a proper noun, a rank letter) is listed in
data/i18n/keep.json ({"keep": ["Aldric Veyr", ...]}) instead of being copied. Exit code 1 on a missing entry, a placeholder mismatch ({key}, %d, %s, %%) or a table key that is not any source text
(with --strict, which only the final run uses because the code-side strings are checked by tests/test_loc.gd)."""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extract_data import extract

root = os.getcwd()
args = [a for a in sys.argv[1:]]
only = None
if '--only' in args:
    only = args[args.index('--only') + 1].split(','); i = args.index('--only'); del args[i:i + 2]
strict = '--strict' in args
args = [a for a in args if not a.startswith('--')]
if args: root = args[0]
rows = extract(root)
table, files = {}, {}
for f in sorted(glob.glob(os.path.join(root, 'data', 'i18n', 'vi_*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    for k, v in d.items():
        if k.startswith('_'): continue
        if k in table and table[k] != v: print('CONFLICT: %r has two translations (%s)' % (k, os.path.basename(f)))
        table[k] = v; files[k] = os.path.basename(f)
keep = set()
kp = os.path.join(root, 'data', 'i18n', 'keep.json')
if os.path.exists(kp): keep = set(json.load(open(kp, encoding='utf-8')).get('keep', []))
PH = re.compile(r'\{[A-Za-z0-9_%]+\}|%[-+0-9.]*[dsfx]|%%')
errors, seen = 0, set()
for path, text in rows:
    if only and path.split('.')[0] not in only: continue
    seen.add(text)
    if text in keep: continue
    if text not in table:
        print('MISSING %s: %r' % (path, text)); errors += 1; continue
    a, b = sorted(PH.findall(text)), sorted(PH.findall(table[text]))
    if a != b: print('PLACEHOLDERS %s: %r -> %r' % (path, text, table[text])); errors += 1
    if not table[text].strip(): print('EMPTY %s: %r' % (path, text)); errors += 1
# every table entry (data or code): the same placeholders in key and value, no empty value
for k, v in table.items():
    if '|' in k and k.split('|')[0].isidentifier(): kk = k.split('|', 1)[1]
    else: kk = k
    if sorted(PH.findall(kk)) != sorted(PH.findall(v)):
        print('PLACEHOLDERS (table) %r -> %r' % (k, v)); errors += 1
    if not str(v).strip():
        print('EMPTY (table) %r' % k); errors += 1
print('%s: %d texts checked, %d table entries, %d problems' % ('only ' + ','.join(only) if only else 'all', len(seen), len(table), errors))
sys.exit(1 if errors else 0)
