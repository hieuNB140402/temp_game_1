"""The other suites' lists and counts of the normal enemies, with the Welltaster in them. Usage: python3 -I tests.py <project>. Safe to run twice."""
import sys
from pathlib import Path

T = Path(sys.argv[1]) / "tests"; P, W = '"enemy_pyre_eater"', '"enemy_welltaster"'
SUBS = [(P + "]   # chapters 2 and 3", P + ", " + W + "]   # chapters 2 and 3"), ("([" + P + "] if int", "([" + P + ", " + W + "] if int"), (P + ', "enemy_eclipsed_knight"', P + ", " + W + ', "enemy_eclipsed_knight"'), (P + ': "B", "enemy_eclipsed_knight"', P + ': "B", ' + W + ': "B", "enemy_eclipsed_knight"'),
        ("(l as Array).size() == 11 and", "(l as Array).size() == 12 and"), ("with the other ten", "with the other eleven"), ("the eleven B enemies", "the twelve B enemies"), ("(eight from chapter 2)", "(nine from chapter 2)"), ("about an eighth of the time", "about a ninth of the time"),
        ('seven in chapter 1 (1-1 opens with the Gravelayer alone), eight in 2 and 3', 'seven in chapter 1 (1-1 opens with the Gravelayer alone), nine in 2 and 3'), ('== 1 else 8 if int(st["chapter"]) <= 3', '== 1 else 9 if int(st["chapter"]) <= 3'),
        ('"enemy_syzareth": 4.8}', '"enemy_syzareth": 4.8, ' + W + ": 1.65}")]
for f in sorted(T.glob("test_*.gd")):
    if f.name == "test_welltaster.gd": continue
    s = o = f.read_text()
    for a, b in SUBS: s = s.replace(a, b)
    if s != o: f.write_text(s); print("edited", f.name)
