extends RefCounted
## Performance probe for the autoplay bot. It times every frame (real time between frames) and, once a second, reads
## draw calls, video memory, Godot's static memory and the node count, then judges them against
## tests/autoplay/perf_budget.json. The budgets are for Android (the Pixel 3): on another platform, or for a metric
## this run cannot measure (headless draws nothing), the verdict is NOT ASSESSED, never a pass. Device memory (PSS)
## is sampled from outside the app by tools/android/autoplay.sh.

const BUDGET_PATH: String = "res://tests/autoplay/perf_budget.json"
const WORST_KEEP: int = 6

var budget: Dictionary = {}
var status: String = "missing"
var enforce: String = "warn"
var over: int = 0                       # OVER verdicts in the last lines() call
var frame_ms: PackedFloat32Array = []
var proc_ms: PackedFloat32Array = []
var draw_calls: PackedFloat32Array = []
var peaks: Dictionary = {"draw": 0.0, "video_mb": 0.0, "static_mb": 0.0, "nodes": 0.0}
var worst: Array[Dictionary] = []       # {"ms", "t", "after"}: the slowest frames, one per moment
var hitches: int = 0                    # slow frames that do not carry a scene change (Home taps, popups, battle)
var load_hitches: int = 0               # slow frames that carry a scene change (and the first frame after it)
var longest_load: float = 0.0
var causes: Dictionary = {}             # what those hitches came after -> count
var _scene_id: int = 0
var _load_frames: int = 0
var _last_us: int = 0
var _next_sample: float = 0.0
var _start_t: float = -1.0
var _last_t: float = 0.0
var _android: bool = OS.has_feature("android")
var _headless: bool = DisplayServer.get_name() == "headless"


func _init() -> void:
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(BUDGET_PATH))
	if parsed is Dictionary:
		var d: Dictionary = parsed
		status = str(d.get("status", "proposed"))
		enforce = str(d.get("enforce", "warn"))
		var a: Variant = d.get("android", {})
		if a is Dictionary:
			budget = a


## Once per frame, with the bot's clock and its last action (to say what the slowest frames came after).
func sample(t: float, after: String) -> void:
	var now: int = Time.get_ticks_usec()
	if _start_t < 0.0:
		_start_t = t
	_last_t = t
	var tree: SceneTree = Engine.get_main_loop() as SceneTree
	var sid: int = tree.current_scene.get_instance_id() if tree != null and tree.current_scene != null else 0
	if sid != _scene_id:
		_scene_id = sid
		_load_frames = 2   # the frame that swapped the scene, and the first draw of the new one
	if _last_us > 0:
		var ms: float = float(now - _last_us) / 1000.0
		frame_ms.append(ms)
		var loading: bool = _load_frames > 0
		if loading:
			longest_load = maxf(longest_load, ms)
		if ms >= _num("hitch_ms", 100.0):
			if loading:
				load_hitches += 1
			else:
				hitches += 1
				var key: String = _cause(t, after)
				causes[key] = int(causes.get(key, 0)) + 1
		_keep_worst(ms, t, after + (" [scene change]" if loading else ""))
	_last_us = now
	_load_frames = maxi(0, _load_frames - 1)
	if t < _next_sample:
		return
	_next_sample = t + 1.0
	proc_ms.append(float(Performance.get_monitor(Performance.TIME_PROCESS)) * 1000.0)   # Godot keeps the max of the last second
	var dc: float = float(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
	draw_calls.append(dc)
	_peak("draw", dc)
	_peak("video_mb", float(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED)) / 1048576.0)
	_peak("static_mb", float(Performance.get_monitor(Performance.MEMORY_STATIC)) / 1048576.0)
	_peak("nodes", float(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)))


func lines() -> PackedStringArray:
	over = 0
	var out: PackedStringArray = []
	var where: String = "Android" if _android else "%s, %s" % [OS.get_name(), "headless" if _headless else "rendered"]
	out.append("== performance (%s; budgets %s, %s: tests/autoplay/perf_budget.json)" % [where, status, enforce])
	if frame_ms.is_empty():
		out.append("  no frames measured")
		return out
	var fs: PackedFloat32Array = frame_ms.duplicate()
	fs.sort()
	var p95: float = _pct(fs, 0.95)
	out.append("  frame ms: p50 %.1f  p95 %.1f  p99 %.1f  max %.0f  (%d frames)  %s" % [_pct(fs, 0.5), p95,
			_pct(fs, 0.99), fs[fs.size() - 1], fs.size(), _verdict("frame_ms_p95", p95)])
	var hitch: int = int(_num("hitch_ms", 100.0))
	out.append("  scene changes: longest frame %.0f ms, %d frames >= %d ms  %s" % [longest_load, load_hitches, hitch,
			_verdict("load_ms_max", longest_load)])
	var rate: float = float(hitches) / maxf(0.05, (_last_t - _start_t) / 60.0)
	out.append("  other hitches >= %d ms (not at a scene change): %d (%.2f a minute)  %s" % [hitch, hitches, rate,
			_verdict("hitches_per_min_max", rate)])
	var keys: Array = causes.keys()
	keys.sort_custom(func(a: Variant, c: Variant) -> bool: return int(causes[a]) > int(causes[c]))
	var top: PackedStringArray = []
	for k: Variant in keys.slice(0, 8):
		top.append("%s %d" % [str(k), int(causes[k])])
	if not top.is_empty():
		out.append("    after: " + ", ".join(top))
	out.append("  slowest frames:")
	for w: Dictionary in worst:
		out.append("    %.0f ms at %.1fs, after: %s" % [float(w["ms"]), float(w["t"]), str(w["after"])])
	var ps: PackedFloat32Array = proc_ms.duplicate()
	ps.sort()
	out.append("  CPU ms, slowest frame of each second: p50 %.1f  p95 %.1f  (info)" % [_pct(ps, 0.5), _pct(ps, 0.95)])
	var ds: PackedFloat32Array = draw_calls.duplicate()
	ds.sort()
	var drawn: bool = not _headless and float(peaks["draw"]) > 0.0
	out.append("  draw calls a frame: p95 %.0f  peak %.0f  %s" % [_pct(ds, 0.95), float(peaks["draw"]),
			_verdict("draw_calls_max", float(peaks["draw"])) if drawn else "NOT ASSESSED (nothing drawn in this run)"])
	var vid: float = float(peaks["video_mb"])
	out.append("  video memory peak: %.0f MB  %s" % [vid, _verdict("video_mem_mb_max", vid) if vid > 0.0
			else "NOT ASSESSED (not reported in this run)"])
	out.append("  nodes peak: %.0f  %s" % [float(peaks["nodes"]), _verdict("nodes_max", float(peaks["nodes"]))])
	out.append("  Godot static memory peak: %.0f MB  (info; device PSS is measured by autoplay.sh)" % float(peaks["static_mb"]))
	return out


func _verdict(key: String, value: float) -> String:
	if not _android:
		return "NOT ASSESSED (budgets are for Android)"
	var b: Variant = budget.get(key)
	if b == null:
		return "NOT ASSESSED (no budget)"
	var lim: float = float(b)
	if value > lim:
		over += 1
		return "OVER (budget %s)" % str(b)
	if value > lim * 0.9:
		return "WARNING (budget %s)" % str(b)
	return "OK (budget <= %s)" % str(b)


## What a hitch outside a scene change came after: the kind of the bot's last tap ("skill", "home-modal", ...) when it was under 1.5 s
## before, else nothing the player did (enemy turn, effects, timers).
static func _cause(t: float, after: String) -> String:
	var at: float = after.get_slice("s ", 0).to_float()
	if after.is_empty() or t - at > 1.5:
		return "no tap in the last 1.5 s"
	return after.get_slice(" ", 1).get_slice(":", 0)


func _num(key: String, fallback: float) -> float:
	var b: Variant = budget.get(key)
	return fallback if b == null else float(b)


func _peak(key: String, v: float) -> void:
	peaks[key] = maxf(float(peaks[key]), v)


static func _pct(sorted: PackedFloat32Array, q: float) -> float:
	if sorted.is_empty():
		return 0.0
	return sorted[clampi(int(ceil(q * sorted.size())) - 1, 0, sorted.size() - 1)]


## Keeps the slowest frames, one per moment: a frame within half a second of a kept one replaces it if slower.
func _keep_worst(ms: float, t: float, after: String) -> void:
	if worst.size() >= WORST_KEEP and ms <= float(worst[worst.size() - 1]["ms"]):
		return
	for i: int in worst.size():
		if absf(float(worst[i]["t"]) - t) < 0.5:
			if ms > float(worst[i]["ms"]):
				worst[i] = {"ms": ms, "t": t, "after": after}
				worst.sort_custom(func(a: Dictionary, c: Dictionary) -> bool: return float(a["ms"]) > float(c["ms"]))
			return
	worst.append({"ms": ms, "t": t, "after": after})
	worst.sort_custom(func(a: Dictionary, c: Dictionary) -> bool: return float(a["ms"]) > float(c["ms"]))
	if worst.size() > WORST_KEEP:
		worst.pop_back()
