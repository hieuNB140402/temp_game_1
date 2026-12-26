"""Writes tools/audio/auremont_cues.json: when each of King Auremont's sounds starts, from the contact ("hit") of his clips in rig.json, so a retimed clip only needs this run again.
  python3 tools/audio/make_auremont_cues.py [rig.json]"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RIG = json.loads(Path(sys.argv[1] if len(sys.argv) > 1 else HERE.parents[1] / "assets/sprites/units/enemy_auremont/rig/rig.json").read_text())["anims"]
A = lambda move, *n: [f"atk_{move}_{i}" for i in n]
# id: (clips, start: ms from the clip's start, or "-s" = so many seconds before the contact, length s, dB, moment, feel, priority)
CUES = {
    "wake": (A("decree", 1) + A("grasp", 1) + A("tribute", 1) + A("nights", 1), 20, 0.7, -9, "Ông bắt đầu cử động: áo choàng, giáp, một hơi thở", "trầm, bình thản", 2),
    "hurt": (["hurt", "hurt_stunned"], 0, 0.5, -4, "Trúng đòn: giáp rung, hơi nén lại", "ngắn, cứng", 1),
    "stagger": (["stagger"], 10, 1.4, -1, "Vỡ thế rồi quỳ xuống ở 0,62 giây", "nặng, hụt hơi", 1),
    "rise": (["recover"], 20, 1.1, -4, "Đứng dậy", "giáp siết lại, lửa bùng", 1),
    "take": (A("decree", 1), 200, 1.24, -4, "Lấy mặt trời khỏi trời", "lò lửa hạ xuống", 1),
    "press": (A("decree", 1, 2), "-0.13", 0.95, 0, "Mặt trời đè xuống", "khối nặng ấn, đá nứt", 1),
    "lift": (A("decree", 3), 380, 0.92, -4, "Nâng nó lên cao", "gồng, hút vào rồi tắt", 1),
    "fall": (A("decree", 3), "-0.3", 1.9, 1, "Kéo nó xuyên qua nền", "rơi, nổ sâu, lửa phun", 1),
    "light": (A("grasp", 1), 430, 0.8, -6, "Mặt trời nhỏ sáng lên trong lòng tay", "bùng, cuộn", 2),
    "palm": (A("grasp", 1, 2), "-0.16", 0.65, 0, "Lòng bàn tay đánh trúng", "lửa vút, đập dày", 1),
    "down": (A("grasp", 3), "-0.22", 0.8, 0, "Nắm đấm giáng xuống", "nặng hơn", 1),
    "clench": (A("grasp", 4), 270, 1.02, -3, "Siết mặt trời trong nắm tay", "sắt rít, ánh sáng bị hút", 1),
    "through": (A("grasp", 4), "-0.12", 1.6, 1, "Đấm xuyên qua", "nổ sâu, dài", 1),
    "ask": (A("tribute", 1), 230, 0.6, -8, "Ngửa bàn tay đòi", "giáp xoay, hơi gió", 2),
    "hand": (A("tribute", 1), "-0.85", 1.45, -1, "Bàn tay khổng lồ tới và nắm lại", "sắt trượt, khép sập", 1),
    "snatch": (A("tribute", 2, 3), "-0.32", 0.85, -1, "Chộp nhanh", "sắt trượt gấp, khép sập", 1),
    "pit": (A("tribute", 4), 10, 1.15, -3, "Hố mở, bàn tay trồi lên", "đá nứt, sắt kéo", 1),
    "crush": (A("tribute", 4), "-0.14", 1.4, 1, "Bóp nát", "khối sắt siết, nổ trầm", 1),
    "throne": (A("throne", 1), 580, 1.7, -1, "Ngai trồi lên từng khối, ông ngồi xuống", "đá nghiến, sập khớp", 1),
    "tap_two": (A("throne", 2), "-0.18", 1.0, 0, "Gõ lần hai, nốt thấp hơn", "phiến đá và một nốt phong cầm", 1),
    "tap_three": (A("throne", 3), "-0.18", 1.1, 0, "Gõ lần ba, thấp nữa", "phiến đá và một nốt phong cầm", 1),
    "tap": (A("throne", 1), "-0.18", 1.0, 0, "Gõ tay: vết nứt chạy, cột lửa dựng lên", "tiếng đá trầm rồi lửa phụt", 1),
    "tap_big": (A("throne", 4), "-0.18", 1.5, 1, "Nhịp gõ lớn nhất", "sâu, dài", 1),
    "shatter": (A("throne", 5), "-0.62", 2.1, 1, "Ngai vỡ và lao tới", "đá vỡ, sụp, nổ", 1),
    "weigh": (A("nights", 1), 350, 1.3, -5, "Hai bàn tay cân hai vầng", "lửa một bên, đá lạnh một bên", 1),
    "sun_blow": (A("nights", 1, 3), "-0.24", 0.75, 0, "Mặt trời đánh trúng", "lửa dày", 1),
    "moon_two": (A("nights", 4), "-0.17", 0.75, 0, "Mặt trăng đánh lần hai", "băng hồ nứt", 1),
    "moon_three": (A("nights", 5), "-0.17", 0.9, 0, "Mặt trăng đánh lần ba", "băng hồ nứt dài", 1),
    "moon_blow": (A("nights", 2), "-0.17", 0.75, 0, "Mặt trăng đánh trúng", "đá lạnh nứt", 1),
    "spin": (A("nights", 5), 140, 1.0, -4, "Hai vầng xoay nhanh dần", "vòng gió gấp dần", 1),
    "close": (A("nights", 6), "-0.32", 1.7, 1, "Hai vầng khép lại", "nghiến, chập, nổ sâu", 1),
    "sunrise": (A("noon", 1), 330, 2.4, -1, "Mặt trời phá nền mọc lên", "đá vỡ, lò lửa lớn dần", 1),
    "lash_two": (A("noon", 2), "-0.24", 0.7, 0, "Roi thứ hai", "sét khô", 1),
    "lash_hard": (A("noon", 3), "-0.24", 0.8, 0, "Roi thứ ba", "sét gần", 1),
    "lash": (A("noon", 1), "-0.24", 0.7, 0, "Roi lửa quất xuống", "vút dày, cháy", 1),
    "lash_three": (A("noon", 4), "-0.24", 1.1, 1, "Ba roi cùng lúc", "ba lớp chồng nhau", 1),
    "eclipsed": (A("noon", 5), 0, 0.85, -3, "Mặt trời bị che", "bị bóp tắt rồi im", 1),
    "dark_lash": (A("noon", 5, 6, 7, 8), "-0.2", 0.6, 0, "Roi lửa đen", "trầm, rỗng, gấp", 1),
    "draw": (A("noon", 9), 380, 1.02, -2, "Túm mặt trời, gồng giữ", "rên của sắt và lửa, rồi tắt", 1),
    "end_all": (A("noon", 9), "-0.3", 2.4, 2, "Kéo cả mặt trời đen xuống", "lớn nhất, sụp cả sân", 1),
    # his end (KingDawn; the clip starts with the scene)
    "end_kneel": (["defeated"], 0, 1.0, -1, "Trúng đòn cuối, sụp xuống ở 0,5 giây", "nặng, hết hơi", 1),
    "end_leak": (["defeated"], 810, 0.78, -3, "Ánh sáng lọt qua kẽ tay", "từng tia xé, căng dần", 1),
    "end_free": (["defeated"], 1540, 1.5, 0, "Hai tay bung ra, mặt trời bay lên", "mở bung rồi xa dần", 1),
    "end_moon": (["defeated"], 2500, 1.5, -6, "Mặt trăng trượt khỏi mặt trời, tan", "đá nhẹ, bụi", 2),
    "end_dawn": (["defeated"], 2560, 5.4, -4, "Bình minh thật", "ấm, rộng, người thở phào ở xa", 1),
    "end_ash": (["defeated"], 2640, 1.8, -5, "Giáp hoá tro", "than nứt, bay", 1),
    "end_sigh": (["defeated"], 4560, 1.2, -3, "Ông lão thở ra", "một hơi người, nhẹ", 1),
    "end_wind": (["defeated"], 5800, 1.7, -7, "Ông tan theo gió", "tro khô, gió êm", 2),
    # the reveal (KingReveal plays "reveal", then "reveal_shell"; both are only names here, not clips)
    "rv_torn": (["reveal"], 0, 1.7, -1, "Syzareth gục, ánh sáng phá ngực ở 0,84 giây", "hai cổ họng gãy, nổ lửa", 1),
    "rv_burn": (["reveal"], 1080, 1.5, -5, "Nó cháy thành than", "lửa dữ rồi nguội", 1),
    "rv_dawn": (["reveal"], 2050, 1.9, -4, "Bình minh giả", "ấm, rộng, ngắn", 1),
    "rv_knock": (["reveal"], (3260, 3600), 0.45, -2, "Đấm từ bên trong", "trầm, rỗng", 1),
    "rv_fist": (["reveal"], 3880, 0.8, 1, "Nắm đấm phá ngực", "than vỡ, sắt", 1),
    "rv_grip": (["reveal"], 4340, 0.72, -1, "Nắm lấy mặt trời, siết", "lửa bị bóp, rít rồi tắt", 1),
    "rv_beat": (["reveal"], (5390, 5790), 0.45, 0, "Đốm lửa đập", "nhịp tim sâu", 1),
    "rv_shell": (["reveal_shell"], 0, 2.2, 1, "Vỏ than nứt rơi, vua đứng đó", "vỡ, sụp, một hơi thở", 1),
}
HUSH = {"reveal": [[2000, 4400]], "defeated": [[700, 7600]], "atk_decree_3": [[600, 1000]], "atk_grasp_4": [[500, 1000]], "atk_throne_4": [[100, 1500]], "atk_nights_5": [[200, 1200]], "atk_noon_5": [[100, 1500]], "atk_noon_9": [[100, 1900]]}
cues = []
for cid, (clips, at, sec, db, moment, feel, pri) in CUES.items():
    ms = {}
    for c in clips:
        if isinstance(at, str): ms[c] = [max(0, round((RIG[c]["hit"] + float(at)) * 1000))]
        else: ms[c] = list(at) if isinstance(at, tuple) else [at]
    cues.append({"id": cid, "clips": ms, "priority": pri, "moment": moment, "length": f"{sec} s", "feel": feel, "volumeDb": db, "pitchVariance": 0.0 if cid.startswith(("end_", "rv_")) else 0.04})
cues.append({"id": "drain", "event": "tributeDrain", "priority": 1, "moment": "Ánh sáng bị rút khỏi hero", "length": "1.1 s", "feel": "sáng, bị kéo đi", "volumeDb": -3, "pitchVariance": 0.04})
doc = {"silences": ["hurt"], "hush": HUSH, "_doc": "Written by tools/audio/make_auremont_cues.py. Sounds of King Auremont, The Sleepless King: tools/audio/synth_auremont.py mixes them, wire_enemy_cues.py wires them.", "enemy": "enemy_auremont", "cues": cues}
(HERE / "auremont_cues.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"); print(len(cues), "cues")
