"""The documents: python docs.py <target project>. Safe to run again. The task number is the next free one of PLAN.md."""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); from story import PARTS
R = Path(sys.argv[1]); KN = "enemy_eclipsed_knight" in (R / "data/modes.json").read_text(); N = "seven"
def rd(f): return (R / f).read_text()
def ed(f, a, b, mark="Cantor"):
    s = rd(f)
    if b in s: return
    if s.count(a) != 1: print("BY HAND", f, repr(a[:70]), s.count(a)); return
    (R / f).write_text(s.replace(a, b)); print("ok", f)
p = rd("PLAN.md")
if "art_src/enemy_cantor" not in p:
    t = "20.%d" % (max(int(x) for x in re.findall(r"Task 20\.(\d+)", p)) + 1)
    (R / "PLAN.md").write_text(p.rstrip("\n") + f"""

- [x] **Task {t}: the Eclipse Cantor, a normal enemy who reads a broken verse** DONE 2026-12-24
  - Owner: a new normal enemy from two 64 x 64 pictures, once a fellow of Althea, corrupted, a caster; a name, layers and a rig (one picture fills what the other hides), three skills, medium difficulty. Reviewed step by step.
  - Named Eclipse Cantor ("Kẻ Xướng Nguyệt Thực"), rank B, 230 / 38 / 10 / Break 80 from a sim (spec 11 section 4). He shares every normal node of chapters 1 to 3 and the modes' NORMAL pools, and leads chapter 4 (the first normal fight of every stage and the last one of 4-5 are his alone): the owner chose both.
  - Broken Verse 0.5 + 0.7 (parry or dodge), Fallen Moon 1.1 (dodge), Total Eclipse 0.4 + 0.4 (parry or dodge), a silence, 1.0 (dodge). Stunned or dying he stands upright with his head bowed; he never kneels.
  - `EnemyMoveDirector`: `at` "hero_home", `behind` "enemy", `dim` (spec 04). 20 sounds from the CC0 recordings already in the project. His ARCHIVE page and portrait.
  - How to build him: `art_src/enemy_cantor/design_turns.md`. DoD: `test_cantor`, every suite, layout in both languages, bot, data validation in a copy. Not played on a phone.
""")
    s = rd("docs/TODO.md"); i = s.index("\n**") + 1
    (R / "docs/TODO.md").write_text(s[:i] + f"**Quái thường Eclipse Cantor, Kẻ Xướng Nguyệt Thực (Task {t}, 2026-12-24): đã duyệt, đã vào game.** Việc còn lại:\n- [ ] Trên Pixel 3: nghe 20 âm mới, xem Nguyệt Thực Toàn Phần (nền tối, trăng lớn), đo khung hình.\n\n" + s[i:])
    c = rd("CLAUDE.md"); k = "\n**The ARCHIVE tab, THƯ KHỐ"; assert c.count(k) == 1
    (R / "CLAUDE.md").write_text(c.replace(k, f"""
**The Eclipse Cantor (PLAN Task {t}, 2026-12-24):** a normal B caster, once a fellow of Althea (`art_src/enemy_cantor/`, read its `design_turns.md`), cut from the owner's two 64x64 pictures; Broken Verse, Fallen Moon, Total Eclipse. He stands upright even when stunned or dying ("không chịu khuất phục"), never kneels.
  He is one of **six** B enemies in every normal node of chapters 1 to 3 and of **seven** in the modes' NORMAL pools, and he leads chapter 4 (its first normal fights have no `enemyPool`, only him). His night is the Hollow Eclipse (Nguyệt Thực Đen), not the Black Eclipse.
""" + k))
    print("task", t)
c = rd("CLAUDE.md"); m = re.search(r"\| Tests \((\d+) suites\)", c)
if "`test_cantor`" not in c: c = c.replace(m.group(0), "| Tests (%d suites)" % (int(m.group(1)) + 1)).replace("`test_warlock`", "`test_warlock`, `test_cantor`", 1); (R / "CLAUDE.md").write_text(c); assert "`test_cantor`" in c
f = "docs/story/monsters.md"; s = rd(f)
if "Kẻ Xướng Nguyệt Thực" not in s:
    (R / f).write_text(s.replace("\n## Malvok\n", "\n## Kẻ Xướng Nguyệt Thực\n\n" + "".join("**%s**\n\n%s\n\n" % (vt, v) for _, vt, _, v in PARTS) + "## Malvok\n"))
ed("docs/ai_specs/11_combat_balance.md", "| Lantern Warlock | 4.8 / 4.1 | 0.31 / 0.40 | 8.2 / 7.2 | 9.5% / 10.8% |\n", "| Lantern Warlock | 4.8 / 4.1 | 0.31 / 0.40 | 8.2 / 7.2 | 9.5% / 10.8% |\n| Eclipse Cantor (230 / 38 / 10 / 80, approved 2026-12-24, 40 fights a stage) | 5.2 / 4.3 | 0.19 / 0.28 | 8.5 / 7.5 | 9.5% / 10.8% |\n")
f = "docs/ai_specs/04_ai_asset_and_juice.md"
ed(f, "`behind` draws a sheet behind the hero (a spell with depth is a `_back` and a `_front` sheet)", "`behind` draws a sheet behind the hero (a spell with depth is a `_back` and a `_front` sheet) or, as `\"enemy\"`, behind the enemy; `at: \"hero_home\"` is where the hero stands though a blow or a dodge has him elsewhere; `dim: [alpha, in, hold, out]` darkens the background")
s = rd("docs/ai_specs/10_redesign.md")
if "enemy_eclipse_cantor" not in s:
    s2 = re.sub(r"(`enemy_lantern_warlock`[^|]*?) \|", r"\1, `enemy_eclipse_cantor` (since 2026-12-24) |", s, count=1); assert s2 != s; (R / "docs/ai_specs/10_redesign.md").write_text(s2)
s = rd("docs/ai_specs/09_modes.md")
if "Eclipse Cantor" not in s:
    s = s.replace("the six B enemies:", "the seven B enemies:").replace("since 2026-12-24 the Eclipsed Knight)", "since 2026-12-24 the Eclipsed Knight and the Eclipse Cantor)"); (R / "docs/ai_specs/09_modes.md").write_text(s); print("09", "Eclipse Cantor" in s)
f = "art_src/enemy_sounds/README.md"
if (R / f).exists() and (R / f).resolve().is_relative_to(R.resolve()):
    s = rd(f)
    for i in "207809 234044 211872 438989 414136 515856 222521 347149".split(): s = re.sub(r"(freesound\.org/s/%s/.*?)( \|)\n" % i, lambda m: m.group(1) + ("" if "cantor" in m.group(1) or "all" in m.group(1).split("|")[-1] else ", cantor") + " |\n", s)
    (R / f).write_text(s)

ed("CLAUDE.md", "Every normal node of chapters 1 to 3 draws one of **five** B enemies.", "Every normal node of chapters 1 to 3 draws one of **six** B enemies.")
ed("CLAUDE.md", "is one of **six** in the modes' NORMAL pools", "is one of **seven** in the modes' NORMAL pools")
ed("CLAUDE.md", "old enemies that of the Eclipse Cantor, who belongs to chapter 4 only; the Eclipsed Knight leads chapter 5 (Task 20.58).", "the Eclipse Cantor leads chapter 4 (and also meets the hero in chapters 1 to 3), the Eclipsed Knight chapter 5 (Task 20.58).")
f = "docs/ai_specs/11_combat_balance.md"
ed(f, "Solve again when Ysmera, Morvane and the Eclipse Cantor come in.\n", "Solve again when Ysmera and Morvane come in.\n- The Eclipse Cantor is the first normal fight of 4-1 to 4-5 and the last one of 4-5, on the `hpScale` above and an `atkScale` of his own (7.25 / 7.95 / 8.65 / 9.30 / 9.90, approved 2026-12-24: on the shared scale he took 9.5 attacks to kill, the aim is 8). At sigma 90: 6.7 to 7.1 actions (Aldric), 5.5 to 5.9 (the Samurai), 100% won, worst hit 10.0 / 10.8%. `ch45_ramp.py` writes the shared scale: run `art_src/enemy_cantor/tools_port/ch4_atk.py <project>` after it.\n")
ed("docs/ai_specs/10_redesign.md", "normal nodes draw from the five B enemies", "normal nodes draw from the six B enemies")
f = "docs/TODO.md"; s = rd(f); s2 = re.sub(r"- \[ \] Khi Kẻ Xướng Nguyệt Thực vào game: [^\n]*\n", "", s)
if s2 != s: (R / f).write_text(s2); print("ok TODO chapter 4 line")
