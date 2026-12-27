#!/usr/bin/env python3
"""Checks a whole language against the Vietnamese tables, which hold every key of the game: python3 tools/i18n/validate_lang.py <ja|ko|de|...|all> [project dir] [--file battle]
data/i18n/<lang>_<name>.json must have exactly the keys of vi_<name>.json, and <lang>_names.json the keys of NAMES (what Vietnamese leaves in English through keep.json).
Also checked: %d %s %% and {placeholders} the same and in the same ORDER (the code fills them one after the other), the pieces the code cuts at (" | ", " (", ": " in a contract's name), line breaks, BBCode,
no empty text, one translation per key. Exit code 1 on a fault."""
import glob, json, os, re, sys

NAMES = ["Aldric Veyr", "ALDRIC VEYR", "Malvok", "Vaelor", "Veyrath", "Syzareth", "Azkarn", "Auremont", "AUREMONT", "Gargoyle", "HERO", "BOSS", "COUNTERATTACK! %s", "Perfect", "PERFECT",
         "EXECUTE", "EXECUTION", "STAGGERED", "CRIT DMG", "BREAK DMG", "PARRY", "DODGE", "+%d BREAK", "BREAK +%d"]
PH = re.compile(r'\{[A-Za-z0-9_%]+\}|%[-+0-9.]*[dsfx]|%%')


def load(p):
    return {k: v for k, v in json.load(open(p, encoding='utf-8')).items() if not k.startswith('_')}


def check(root, lang, only=None):
    d, bad, table = os.path.join(root, 'data', 'i18n'), [], {}
    files = {os.path.basename(f)[3:-5]: set(load(f)) for f in glob.glob(os.path.join(d, 'vi_*.json'))}
    files['names'] = set(NAMES)
    for name, keys in sorted(files.items()):
        if only and name != only: continue
        p = os.path.join(d, '%s_%s.json' % (lang, name))
        if not os.path.exists(p): bad.append('NO FILE %s' % p); continue
        t = load(p)
        bad += ['MISSING %s: %r' % (name, k) for k in sorted(keys - set(t))] + ['EXTRA %s: %r' % (name, k) for k in sorted(set(t) - keys)]
        for k, v in t.items():
            src = k.split('|', 1)[1] if re.match(r'^[a-z_]+\|', k) else k
            if table.setdefault(k, v) != v: bad.append('CONFLICT %s: %r' % (name, k))
            if not str(v).strip(): bad.append('EMPTY %s: %r' % (name, k)); continue
            if PH.findall(src) != PH.findall(v): bad.append('PLACEHOLDERS %s: %r -> %r' % (name, k, v))
            for cut in (' | ', '\n'):
                if src.count(cut) != v.count(cut): bad.append('PIECES %r %s: %r -> %r' % (cut, name, k, v))
            if ' (' in src and src.endswith(')') and ' (' not in v: bad.append('NO " (" %s: %r -> %r' % (name, k, v))
            if src.startswith('Blood Pact: ') and ': ' not in v: bad.append('NO ": " %s: %r -> %r' % (name, k, v))
            if re.findall(r'\[/?[a-z]+[=\]]', src) != re.findall(r'\[/?[a-z]+[=\]]', v): bad.append('BBCODE %s: %r -> %r' % (name, k, v))
            if (src[:1] == ' ') != (v[:1] == ' ') or (src[-1:] == ' ') != (v[-1:] == ' '): bad.append('EDGE SPACE %s: %r -> %r' % (name, k, v))
    print('\n'.join(bad))
    print('%s: %d entries, %d problems' % (lang, len(table), len(bad)))
    return len(bad)


if __name__ == '__main__':
    a = sys.argv[1:]; only = None
    if '--file' in a: i = a.index('--file'); only = a[i + 1]; del a[i:i + 2]
    root = a[1] if len(a) > 1 else os.getcwd()
    langs = [a[0]] if a[0] != 'all' else sorted({os.path.basename(f).split('_')[0] for f in glob.glob(os.path.join(root, 'data', 'i18n', '??_*.json'))} - {'vi'})
    sys.exit(1 if sum(check(root, l, only) for l in langs) else 0)
