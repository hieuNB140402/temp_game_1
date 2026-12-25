"""The Sunpiercer's lines in the project's documents. Usage: python -I docs.py <project>; safe to run twice."""
import sys
from pathlib import Path

R = Path(sys.argv[1])


def put(path: str, anchor: str, new: str, mark: str, before: bool = False) -> None:
    p = R / path; s = p.read_text()
    if mark in s: print("already in", path); return
    if s.count(anchor) != 1: sys.exit("%s: anchor %d times: %s" % (path, s.count(anchor), anchor[:80]))
    p.write_text(s.replace(anchor, new + anchor if before else anchor + new)); print("edited", path)


def swap(path: str, old: str, new: str) -> None:
    p = R / path; s = p.read_text()
    if new in s: print("already in", path); return
    if s.count(old) != 1: sys.exit("%s: %d times: %s" % (path, s.count(old), old[:80]))
    p.write_text(s.replace(old, new)); print("edited", path)


p = R / "PLAN.md"; s = p.read_text()
if "the Sunpiercer, a new normal enemy" not in s:
    p.write_text(s.rstrip("\n") + """

- [x] **Task 20.73: the Sunpiercer, a new normal enemy** DONE 2026-12-24
  - Owner: a rank B monster of medium difficulty with three moves of rising difficulty, from two pictures of an archer; reviewed part by part (layers, idle, hurt, stagger, death, each move, sounds, size, numbers, ARCHIVE page).
  - A drop of the dead sun with ash gathered round it, made after the Black Eclipse to shoot down every dawn. Two pictures (128 grid, kept) on one rig, 8% taller than the Samurai; `art_src/enemy_sunpiercer/design_turns.md`.
  - Emberstring Shot (one arrow), Homing Shaft (the arrow comes back from behind, dodge only), Shoot Down the Sun (three arrows straight down in an uneven rhythm, then the arrow out of his chest, dodge only). He shoots from his place.
  - 25 sounds mixed from the CC0 recordings already in the project (`synth_sunpiercer.py`); three of them play when a blow is settled, by an effect `event`.
  - 250 / 38 / 10 / Break 100 from a sim on the approved scales of chapter 5 (spec 11 section 7b). Chapter 5's own normal fights draw the Eclipsed Knight or him; the modes' NORMAL pools now list eight.
  - DoD: `test_sunpiercer` (new), every suite, layout in both languages, two bots, data and language validation in a merged copy. Not played on a phone.
"""); print("edited PLAN.md")
put("docs/TODO.md", "**Trùm cuối Syzareth (Task 20.72, 2026-12-24): đã duyệt, đã vào game.** Việc còn lại:\n", """**Quái thường Kẻ Bắn Mặt Trời (Sunpiercer, Task 20.73, 2026-12-24): đã duyệt, đã vào game.** Việc còn lại:
- [ ] Trên Pixel 3: xem và nghe cả ba chiêu, đo FPS ở Bắn Rơi Mặt Trời.

""", "Task 20.73", True)
swap("CLAUDE.md", "(the latest is Task 20.72)", "(the latest is Task 20.73)")
swap("CLAUDE.md", "| Tests (56 suites) |", "| Tests (57 suites) |")
swap("CLAUDE.md", "`test_eclipsed`, `test_syzareth`)", "`test_eclipsed`, `test_syzareth`, `test_sunpiercer`)")
put("CLAUDE.md", "**The ARCHIVE tab, THƯ KHỐ (PLAN Task 20.27, 2026-12-23):**", """**The Sunpiercer (PLAN Task 20.73, 2026-12-24):** a normal B archer who shoots from his place (`art_src/enemy_sunpiercer/`, read its `design_turns.md`), an ash servant of the dead sun, from the owner's two 128 grid pictures; Emberstring Shot, Homing Shaft, Shoot Down the Sun.
  Chapter 5's own normal fights draw the Eclipsed Knight or him, and the modes' NORMAL pools list **eight** B enemies with him. The owner's taste: real joints (the elbow slides level behind the shoulder as the bow is drawn, never folded in front of the chest), legs still while he stands, arrows from the sky fall straight down.

""", "**The Sunpiercer (PLAN Task 20.73", True)
swap("docs/ai_specs/09_modes.md", "the seven B enemies: Gargoyle", "the eight B enemies: Gargoyle"); swap("docs/ai_specs/09_modes.md", "the Eclipsed Knight and the Black Tide Caller); never", "the Eclipsed Knight, the Black Tide Caller and the Sunpiercer); never")
put("docs/ai_specs/11_combat_balance.md", "- The modes do not read these stages; their reference stages end at 3-5.\n", """- The Sunpiercer (Task 20.73, 250 / 38 / 10 / 100, approved 2026-12-24) shares those six fights with the Knight (`enemyPool`), on the same scales. 150 fights on 5-1 and 5-5, sigma 90: Aldric 5.6 to 5.9 actions and 0.6 Staggers, the Samurai 5.5 and 0.7, Althea 5.2 and 0.2 to 0.4, Valeria 5.0 and 0.6; 100% won,
  94 to 95% HP left, worst hit 8.8 to 9.8%, about 8 attacks to kill. At sigma 130 Aldric needs 7.3 actions and keeps 78% (the Knight 7.0 and 81%).
""", "The Sunpiercer (Task 20.73", True)
put("docs/ai_specs/04_ai_asset_and_juice.md", "  - **For a phone's speaker:** `bare` lifts", """  - **The Sunpiercer** (`synth_sunpiercer.py`, 2026-12-24) has his own too: a bow that creaks (`creak`), a string that cracks (`snap`), a short dead stab, and the fire only after it (`arrowBurst`, `arrowStone`, `sunBurst`: an effect `event` when the blow is settled). His voice is a furnace, not a throat.
""", "**The Sunpiercer** (`synth", True)
put("docs/story/canon.md", "- **Malvok, Người Canh Giữ Xương Gỉ.** Hắn cầm chìa khóa", "- **Kẻ Bắn Mặt Trời** (thêm 2026-12-24). Chưa bao giờ là người: giọt lửa cuối của mặt trời chết rơi xuống Vết Nứt, tro người bám quanh thành hình. Thứ sau Vết Nứt giao cho hắn cây cung để đêm nào cũng bắn rơi bình minh. Hết thứ để bắn trên trời, hắn săn những gì còn sáng và còn ấm.\n", "**Kẻ Bắn Mặt Trời**", True)
import json
st = json.loads((Path(__file__).parent / "story.json").read_text())["parts"]
put("docs/story/monsters.md", "## Malvok\n", "## Kẻ Bắn Mặt Trời\n\n" + "".join("**%s**\n\n%s\n\n" % (x["vi_title"], x["vi"]) for x in st), "## Kẻ Bắn Mặt Trời", True)
