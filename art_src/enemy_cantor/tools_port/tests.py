"""The tests that list the normal enemies learn of the Cantor (after the Eclipsed Knight's port): python tests.py <target project>. Safe to run again."""
import re, sys
from pathlib import Path
R = Path(sys.argv[1]); K = '"enemy_eclipse_cantor"'
for n in "kobold abyss treasure redesign gargoyle spearman skullbeak trial warlock eclipsed".split():
    p = R / f"tests/test_{n}.gd"; s = p.read_text()
    if K in s or "seven B enemies" in s: continue
    s = re.sub(r'"enemy_lantern_warlock"(?=\]|, "enemy_eclipsed_knight")', '"enemy_lantern_warlock", ' + K, s).replace('"enemy_skullbeak", ID]', '"enemy_skullbeak", ID, %s]' % K)
    s = s.replace('"enemy_lantern_warlock": "B",', '"enemy_lantern_warlock": "B", %s: "B",' % K)
    for a, b in (("six B enemies", "seven B enemies"), ("five B enemies", "six B enemies"), ("the other four B", "the other five B"), ("the same five", "the same six"), ("about a fifth of the time", "about a sixth of the time"),
                 (" or the Lantern Warlock;", ", the Lantern Warlock or the Eclipse Cantor;"), ("Lantern Warlock, Eclipsed Knight)", "Lantern Warlock, Eclipse Cantor, Eclipsed Knight)"), ("seen >= tries / 10 ", "seen >= tries / 16 "),
                 ("with the other five\"", "with the other six\""), ("size() == 6 and (l as Array).has(ID)", "size() == 7 and (l as Array).has(ID)"), ("one of the six in every mode", "one of the seven in every mode"),
                 ("the five up to 3-5, three after, or the Eclipsed Knight alone in chapter 5", "the six up to 3-5, three after, or the lead of chapter 4 or 5 alone"), ("(5 if int(st[", "(6 if int(st["),
                 ('or (int(st["chapter"]) == 5 and', 'or (int(st["chapter"]) == 4 and pool == [%s]) or (int(st["chapter"]) == 5 and' % K)): s = s.replace(a, b)
    s = re.sub(r"\bvar five: Array", "var six: Array", s); s = re.sub(r"(==|!=|not|or not) five\b", r"\1 six", s)
    p.write_text(s); print("tests", n)
