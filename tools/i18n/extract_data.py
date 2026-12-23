#!/usr/bin/env python3
"""Lists every player-visible text of data/*.json: python3 tools/i18n/extract_data.py [project dir] [--json out.json]
The English text of a field is the translation KEY (data/i18n/vi_*.json maps it to Vietnamese; Godot's TranslationServer looks it up when a Label / Button shows it, and
Loc.t() looks it up for a text the code builds)."""
import json, os, sys

FILES = ['skills', 'skill_tree', 'heroes', 'enemies', 'equipment', 'lootboxes', 'stages', 'quests', 'relics', 'expedition', 'modes', 'archive']
TEXT_KEYS = ('name', 'title', 'desc', 'info', 'label', 'short', 'epithet', 'archetype', 'text')
SKIP_KEYS = ('_doc', 'gimmick')


def walk(node, path, out):
    if isinstance(node, dict):
        for k, v in node.items():
            if k in SKIP_KEYS or k.startswith('_'): continue
            if isinstance(v, str):
                if k in TEXT_KEYS and v.strip(): out.append((path + '.' + k, v))
            else:
                walk(v, path + '.' + k, out)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            ident = v.get('id') if isinstance(v, dict) and isinstance(v.get('id'), str) else str(i)
            walk(v, path + '.' + ident, out)


def extract(root):
    out = []
    for f in FILES:
        p = os.path.join(root, 'data', f + '.json')
        if os.path.exists(p): walk(json.load(open(p, encoding='utf-8')), f, out)
    return out


if __name__ == '__main__':
    root = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else os.getcwd()
    rows = extract(root)
    if '--json' in sys.argv:
        json.dump(rows, open(sys.argv[sys.argv.index('--json') + 1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    uniq = {}
    for p, t in rows: uniq.setdefault(t, []).append(p)
    print('%d fields, %d distinct texts' % (len(rows), len(uniq)))
    per = {}
    for p, t in rows: per[p.split('.')[0]] = per.get(p.split('.')[0], 0) + 1
    print(per)
