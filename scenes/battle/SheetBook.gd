@tool
class_name SheetBook
extends RefCounted
## The descriptions of the effect sheets (sheet.json: where each frame lies). In the project every sheet has its own beside it, as the tools write it; the exported game has them all
## in one packed file instead (addons/game_export), for 1,400 small files of text weigh more in the package than what they say. FxFlip asks here and does not know the difference.

const FILE: String = "res://assets/sprites/vfx/sheets.bin"   # only in an exported game
const STRIDE: int = 9   # a frame: x, y, w, h in the sheet, x, y of what is left of it in its full size, w, h of that size, ms
static var _book: Dictionary = {}   # folder -> the bytes of [frames as numbers, meta], opened when the sheet is asked for
static var _asked: bool = false


static func _open() -> void:
	if _asked: return
	_asked = true
	if FileAccess.file_exists(FILE): _book = from_bytes(FileAccess.get_file_as_bytes(FILE))


static func has(dir: String) -> bool:
	_open()
	return _book.has(dir) or FileAccess.file_exists(dir + "sheet.json")


## What the sheet.json of this folder ("res://.../") says. Ask has() first, on the main thread: this may run on another one.
static func read(dir: String) -> Variant:
	return unpack(bytes_to_var(_book[dir] as PackedByteArray)) if _book.has(dir) else JSON.parse_string(FileAccess.get_file_as_string(dir + "sheet.json"))


## A sheet.json as numbers; one that is written in another way stays as it is.
static func pack(d: Dictionary) -> Variant:
	var fr: Variant = d.get("frames")
	if not fr is Array: return d
	var out: PackedInt32Array = []
	for f: Variant in fr as Array:
		var r: Dictionary = (f as Dictionary).get("frame", {}) as Dictionary
		var t: Dictionary = (f as Dictionary).get("spriteSourceSize", {}) as Dictionary
		var s: Dictionary = (f as Dictionary).get("sourceSize", {}) as Dictionary
		for v: Variant in [r.get("x"), r.get("y"), r.get("w"), r.get("h"), t.get("x"), t.get("y"), s.get("w"), s.get("h"), (f as Dictionary).get("duration")]:
			if not (v is float or v is int) or float(v) != floorf(float(v)): return d
			out.append(int(v))
	return [out, d.get("meta", {})]


static func unpack(v: Variant) -> Dictionary:
	if v is Dictionary: return v as Dictionary
	var n: PackedInt32Array = (v as Array)[0]
	var list: Array = []
	for i: int in range(0, n.size(), STRIDE):
		list.append({"frame": {"x": n[i], "y": n[i + 1], "w": n[i + 2], "h": n[i + 3]}, "spriteSourceSize": {"x": n[i + 4], "y": n[i + 5], "w": n[i + 2], "h": n[i + 3]},
				"sourceSize": {"w": n[i + 6], "h": n[i + 7]}, "duration": n[i + 8]})
	return {"frames": list, "meta": (v as Array)[1]}


static func to_bytes(book: Dictionary) -> PackedByteArray:
	var raw: PackedByteArray = var_to_bytes(book)
	var out: PackedByteArray = []
	out.resize(4)
	out.encode_u32(0, raw.size())
	out.append_array(raw.compress(FileAccess.COMPRESSION_ZSTD))
	return out


static func from_bytes(b: PackedByteArray) -> Dictionary:
	return bytes_to_var(b.slice(4).decompress(b.decode_u32(0), FileAccess.COMPRESSION_ZSTD)) as Dictionary if b.size() > 4 else {}
