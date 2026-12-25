@tool
class_name RigPack
extends RefCounted
## The compact form of a rig.json. A track's "keys" ([[t, dx, dy, rot, sx, sy, ease], ...]) become one PackedFloat64Array, STRIDE numbers a key: a rig of 50,000 keys takes 3 MB open
## instead of 30, and RigPose reads it without building arrays. RigFile packs what it reads; the Android export (addons/rig_pack) stores the packed rig itself, under the same
## name, so the phone does not parse a megabyte of text either. rig.json in the project stays plain text: the tools that build it know nothing of this.

const STRIDE: int = 7
const EASES: String = "sliob"   # RigPose.curve: smooth, linear, in, out, back
const MAGIC: String = "RIGB"


static func pack(rig: Dictionary) -> Dictionary:
	for a: Variant in (rig.get("anims", {}) as Dictionary).values():
		for tr: Variant in (a as Dictionary).get("tracks", []) as Array:
			var track: Dictionary = tr as Dictionary
			if track.get("keys") is Array: track["keys"] = _keys(track["keys"] as Array)
	return rig


static func _keys(keys: Array) -> PackedFloat64Array:
	var out: PackedFloat64Array = []
	out.resize(keys.size() * STRIDE)
	var at: int = 0
	for k: Variant in keys:
		var slot: int = 0
		out[at + 4] = 1.0
		out[at + 5] = 1.0
		for v: Variant in k as Array:   # numbers fill t, dx, dy, rot, sx, sy in order; a string anywhere is the ease
			if v is String: out[at + 6] = maxi(0, EASES.find(v as String))
			elif slot < 6:
				out[at + slot] = float(v)
				slot += 1
		at += STRIDE
	return out


static func to_bytes(rig: Dictionary) -> PackedByteArray:
	var raw: PackedByteArray = var_to_bytes(pack(rig))
	var out: PackedByteArray = MAGIC.to_ascii_buffer()
	out.resize(8)
	out.encode_u32(4, raw.size())
	out.append_array(raw.compress(FileAccess.COMPRESSION_ZSTD))
	return out


## A rig file of either form, packed; empty when it is neither.
static func from_bytes(b: PackedByteArray) -> Dictionary:
	if b.size() > 8 and b.slice(0, 4).get_string_from_ascii() == MAGIC:
		var v: Variant = bytes_to_var(b.slice(8).decompress(b.decode_u32(4), FileAccess.COMPRESSION_ZSTD))
		return v as Dictionary if v is Dictionary else {}
	var j: Variant = JSON.parse_string(b.get_string_from_utf8())
	return pack(j as Dictionary) if j is Dictionary else {}
