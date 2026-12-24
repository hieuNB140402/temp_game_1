"""The Cantor's ARCHIVE page and his translations: python story.py <target project>. Safe to run again."""
import json, sys
from pathlib import Path
R = Path(sys.argv[1]); ID = "enemy_eclipse_cantor"
PARTS = [
 ("The One Who Read Aloud", "Người đọc thành tiếng",
  "In the Sanctum of the Waning Moon a verse needed two people. Althea wrote it, and he read it aloud, because ink does nothing by itself. She never praised him. She only left a short space at the end of the last line, and in that space she would speak the closing word with him. He came to live for that one word.",
  "Ở Thánh Vực Tàn Nguyệt, một câu chú cần hai người. Althea viết, còn ông đọc thành tiếng, vì chữ viết tự nó không làm được gì. Cô chưa từng khen ông. Cô chỉ chừa một khoảng ngắn ở cuối dòng cuối cùng, và trong khoảng ấy, cô đọc chữ kết cùng với ông. Dần dần, ông sống chỉ vì một chữ đó."),
 ("One Stroke", "Một nét",
  "On the night of the Hollow Eclipse the walls were burning, and those who had sworn to keep the light were killing one another. Somebody had to finish the verse that held the moon in its place. She was not beside him. He read it alone, too fast, by the light of people on fire, and he read one stroke wrong. The moon came down to the one who had called it. It sank into the head of his staff and went out.",
  "Đêm Nguyệt Thực Đen, những bức tường bốc cháy, và những người từng thề giữ ánh sáng đang giết lẫn nhau. Phải có ai đó đọc nốt câu chú giữ mặt trăng ở lại chỗ của nó. Cô không ở bên cạnh. Ông đọc một mình, quá nhanh, nhờ ánh sáng từ những người đang cháy, và ông đọc sai một nét. Mặt trăng rơi xuống chỗ người đã gọi nó. Nó chìm vào đầu trượng của ông rồi tắt."),
 ("The Space at the End", "Khoảng lặng cuối câu",
  "The verse was right. Only the reading was wrong. So he reads it again, and whoever stands before him dies where the moon should have been. He is sorry each time, and begins once more from the first line. At the end he bows his head and leaves the space open for her voice. It has never come. He takes this to mean that she is still writing.",
  "Câu chú không sai. Chỉ có người đọc sai. Vì thế ông đọc lại, và ai đứng trước mặt ông sẽ chết ở đúng chỗ đáng lẽ là của mặt trăng. Lần nào ông cũng thấy có lỗi, rồi lại bắt đầu từ dòng đầu tiên. Đọc đến cuối, ông cúi đầu, chừa khoảng lặng cho giọng của cô. Giọng ấy chưa bao giờ cất lên. Ông tin như thế nghĩa là cô vẫn đang viết."),
]
if __name__ == "__main__":
    p = R / "data/archive.json"; s = p.read_text(); q = lambda x: json.dumps(x, ensure_ascii=False)
    if f'"{ID}"' not in s:
        b = '  {\n   "id": "%s",\n   "show": 1.0,\n   "parts": [\n%s\n   ]\n  },\n' % (ID, ",\n".join('    {\n     "title": %s,\n     "text": %s\n    }' % (q(t), q(x)) for t, _, x, _ in PARTS))
        k = '  {\n   "id": "enemy_malvok",'; assert s.count(k) == 1; s = s.replace(k, b + k); json.loads(s); p.write_text(s)
    def add(rel, after, pairs):
        p = R / rel; s = p.read_text(); d = json.loads(s); new = [(a, b) for a, b in pairs if a not in d]
        if not new: return
        ls = s.split("\n"); i = next(k for k, l in enumerate(ls) if l.lstrip().startswith(q(after)[:60].rstrip('"'))); ind = ls[i][: len(ls[i]) - len(ls[i].lstrip())]
        comma = ls[i].rstrip().endswith(","); rows = [f"{ind}{q(a)}: {q(b)}," for a, b in new]
        if not comma: ls[i] += ","; rows[-1] = rows[-1][:-1]
        ls[i + 1:i + 1] = rows; s = "\n".join(ls); json.loads(s); p.write_text(s); print(rel, "+", len(new))
    add("data/i18n/vi_archive.json", "The lantern burns blue now, and the demons he calls", [x for t, vt, e, v in PARTS for x in ((t, vt), (e, v))])
    for f in sorted((R / "data/i18n").glob("vi_*.json")):
        d = json.loads(f.read_text())
        if "Lantern Warlock" in d: add(f"data/i18n/{f.name}", "Lantern Warlock", [("Eclipse Cantor", "Kẻ Xướng Nguyệt Thực")])
        if "Hellgate" in d: add(f"data/i18n/{f.name}", "Hellgate", [("Broken Verse", "Câu Chú Gãy"), ("Fallen Moon", "Trăng Rơi"), ("Total Eclipse", "Nguyệt Thực Toàn Phần")])
