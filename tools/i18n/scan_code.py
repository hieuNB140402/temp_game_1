#!/usr/bin/env python3
"""Candidate player-visible string literals of GDScript (heuristic): python3 tools/i18n/scan_code.py <dir or file> [...] [--json out.json]
A literal is a candidate when it has a letter, is not an id / path / node name / format of a log line, and looks like text (a space, or an UPPERCASE word of 3+ letters, or a capitalised word).
Prints file:line  literal  [pattern flags]. Flags: FMT (has %d %s %f), UP (the line calls .to_upper()), BB (BBCode), NL (a newline), VI (Vietnamese letters)."""
import json, os, re, sys

LIT = re.compile(r'"((?:[^"\\\n]|\\.)*)"')
VI = re.compile('[ạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹĂăÂâĐđÊêÔôƠơƯư]')
SKIP_LINE = re.compile(r'^\s*(#|##|print\(|push_warning\(|push_error\(|assert\(|const [A-Z_]+_PATH|preload\(|load\()')
SKIP_CALL = re.compile(r'(get_node(_or_null)?\(|\$"|has_signal|connect\(|emit_signal|add_theme_|get_meta|set_meta|has_meta|call\("|call_deferred|\.get\(|\.has\(|name = |class_name|group|InputMap|is_in_group|add_to_group|meta\(|"res://|theme_type_variation|get_stylebox|add_user_signal|begins_with|ends_with)')
IDLIKE = re.compile(r'^[a-z0-9_./:@#%-]+$|^[A-Z0-9_]+$|^res://|^user://|^#[0-9a-fA-F]{3,8}$|^[A-Za-z0-9_]+\.[a-z]+$')


def candidates(path):
    out = []
    for n, line in enumerate(open(path, encoding='utf-8').read().split('\n'), 1):
        if SKIP_LINE.match(line): continue
        code = line.split('#')[0] if '"#' not in line else line
        for m in LIT.finditer(code):
            s = m.group(1)
            if len(s) < 2 or not re.search('[A-Za-zÀ-ỹ]', s): continue
            if IDLIKE.match(s) and not re.match(r'^[A-Z]{3,}$', s): continue
            if re.match(r'^[A-Z][A-Z0-9_]+$', s) and '_' in s: continue
            before = code[:m.start()]
            if SKIP_CALL.search(before[-40:]) or code[m.end():m.end() + 1] == ':' and before.rstrip().endswith(('{', ',')): continue
            if not (' ' in s or re.search('[A-Z]{3,}', s) or re.match(r'^[A-Z][a-z]', s) or VI.search(s)): continue
            flags = []
            if re.search(r'%[-+0-9.]*[dsf]', s): flags.append('FMT')
            if '.to_upper()' in code or '.to_lower()' in code or '.capitalize()' in code: flags.append('UP')
            if '[color' in s or '[b]' in s: flags.append('BB')
            if '\\n' in s: flags.append('NL')
            if VI.search(s): flags.append('VI')
            out.append((path, n, s, flags))
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    js = sys.argv[sys.argv.index('--json') + 1] if '--json' in sys.argv else None
    if js: args = [a for a in args if a != js]
    rows = []
    for a in args:
        if os.path.isdir(a):
            for d, _, fs in os.walk(a):
                for f in sorted(fs):
                    if f.endswith('.gd'): rows += candidates(os.path.join(d, f))
        else: rows += candidates(a)
    for p, n, s, fl in rows: print('%s:%d  %s  %s' % (p, n, json.dumps(s, ensure_ascii=False), ' '.join(fl)))
    print('%d candidates, %d distinct' % (len(rows), len({r[2] for r in rows})), file=sys.stderr)
    if js: json.dump([[p, n, s, fl] for p, n, s, fl in rows], open(js, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
