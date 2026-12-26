"""The Welltaster in the documents. Usage: python3 -I docs.py <project>. Every anchor must be there once; safe to run twice."""
import json
import sys
from pathlib import Path

R = Path(sys.argv[1]); HERE = Path(__file__).resolve().parent; TASK = "20.159"


def add(path: str, anchor: str, new: str, before: bool = False) -> None:
    """a line after (or before) the line that starts with `anchor`"""
    p = R / path; L = p.read_text().split("\n")
    if new.strip("\n").split("\n")[0] in L: return
    at = [i for i, x in enumerate(L) if x.startswith(anchor)]; assert len(at) == 1, (path, anchor[:60], len(at)); i = at[0]
    if not before:
        i += 1
        while anchor.startswith("**") and i < len(L) and L[i].strip(): i += 1
    L.insert(i, new); p.write_text("\n".join(L)); print("edited", path)


def sub(path: str, a: str, b: str) -> None:
    p = R / path; s = p.read_text()
    if b in s: return
    assert s.count(a) == 1, (path, a[:60], s.count(a)); p.write_text(s.replace(a, b)); print("edited", path)


plan = (R / "PLAN.md").read_text()
if "The Welltaster, a normal enemy" not in plan:
    assert f"Task {TASK}:" not in plan, "the task number is taken"
    (R / "PLAN.md").write_text(plan.rstrip("\n") + "\n" + (HERE / "plan.md").read_text())
add("docs/ai_specs/11_combat_balance.md", "- The Pyre Eater (Task 20.158", f"- The Welltaster (Task {TASK}, 250 / 36 / 12 / 120, approved 2026-12-26) shares the normal nodes of chapters 2 and 3 on the same scales. Sigma 130, 2-2 / 3-3: Aldric keeps 81% / 75% of his HP, the Samurai 78% / 76%, as against the Skullbeak (79% / 72%, 77% / 72%); 6.0 / 7.4 actions, 6.2 to 7.0 undefended moves.")
sub("docs/ai_specs/09_modes.md", "the eleven B enemies: Gargoyle", "the twelve B enemies: Gargoyle"); sub("docs/ai_specs/09_modes.md", "since 2026-12-26 the Gravelayer and the Pyre Eater)", "since 2026-12-26 the Gravelayer, the Pyre Eater and the Welltaster)")
add("docs/ai_specs/04_ai_asset_and_juice.md", "  - **The Pyre Eater** (`synth_pyre_eater.py`", "  - **The Welltaster** (`synth_welltaster.py`, 2026-12-26) speaks through water: a deep throat whose loudness is moved by a slowed drain (`voice`, `gargle`). Water strikes as one broad, burning mass (`splash`), never as drops or bubbles; each stroke of the wings is one deep push of leather (`stroke`), kept over 95 Hz so that a phone plays it. The one clear water he has is his last mouthful.")
add("docs/TODO.md", "- [ ] Trên Pixel 3: Kẻ Nuốt Giàn Thiêu", f"- [ ] Trên Pixel 3: Kẻ Thử Nước (Task {TASK}), ải 2-1 đến 3-5: xem hình, FPS lúc cột nước Đáy Giếng trào lên, màn ra sân từ giếng, và nghe giọng nghẹn nước có rõ không.", True)
add("docs/story/canon.md", "- **Kẻ Nuốt Giàn Thiêu**", "- **Kẻ Thử Nước** (thêm 2026-12-26). Người uống ngụm nước giếng đầu tiên mỗi sáng thay cho cả làng (chương 2); trưa còn sống thì rung chuông. Tro ngấm vào giếng, ông không chết vì không ai còn chết được, và ông đã rung chuông. Giờ nước giếng cháy xanh trong ngực ông; ông chìa tay mời từng người, mong có một người uống xong mà chết, để biết giếng đã sạch.")
p = R / "docs/story/monsters.md"; s = p.read_text()
if "## Kẻ Thử Nước" not in s: p.write_text(s.rstrip("\n") + "\n\n## Kẻ Thử Nước (Welltaster, duyệt 2026-12-26)\n\n" + "\n\n".join(f"**{q['vtitle']}**\n\n{q['vtext']}" for q in json.loads((HERE / "story.json").read_text())) + "\n"); print("edited monsters.md")
add("CLAUDE.md", "**The Pyre Eater (PLAN Task 20.158", """
**The Welltaster (PLAN Task %s, 2026-12-26):** a normal B enemy, the man who drank first from the village well, a winged demon with burning green water in his hand (`art_src/enemy_welltaster/`, read its `design_turns.md`; `build.sh` rebuilds him), from the owner's 128 grid picture; A Sip, The Well Rope, The Bottom of the Well.
  He shares every normal node of chapters 2 and 3 (**nine** enemies there, seven in chapter 1) and the modes' NORMAL pools (**twelve**). Water before the hero plays on a HIT only.
  The owner's taste: wings beat in time, one stroke carries him straight to the hero and one stroke goes with each blow; a tail tapers and waves like a whip, with a hook that is seen; an entrance shows the labour (1.6 s, longer than rank B's 1.3).""" % TASK)
sub("CLAUDE.md", "(the latest is Task 20.158)", f"(the latest is Task {TASK})"); sub("CLAUDE.md", "`test_pyre_eater` (`--fixed-fps 60`)", "`test_pyre_eater`, `test_welltaster` (`--fixed-fps 60`)")
