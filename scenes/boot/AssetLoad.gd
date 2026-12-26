class_name AssetLoad
extends RefCounted
## Reads a list of files behind a screen that shows how far it is (Splash, LoadingScreen): pictures and sounds on worker threads, some at a time, rigs (rig.json) as data.
## What it read stays in memory as long as `kept` (the game's own: menus, icons, backgrounds, sounds, for good) or `run` (the units of this run, until the next Home) holds it.
## Headless, or with threads that will not start, the files are read here, for a few ms a picture.

const AT_ONCE: int = 24   # most files are tiny, and a finished one is only collected at the next picture
const SLICE_US: int = 6000

static var kept: Dictionary = {}   # path -> Resource
static var run: Dictionary = {}

var total: int = 0
var done: int = 0
var _into: Dictionary
var _todo: Array[String] = []
var _flying: Array[String] = []
var _rigs: Dictionary = {}   # rig.json path -> [task, the rig]


## True when this start goes through the splash screen: not in the tests and tools (-s).
static func by_splash(tree: SceneTree) -> bool:
	return tree.get_script() == null and str(ProjectSettings.get_setting("application/run/main_scene")).contains("Splash")


func _init(into: Dictionary) -> void: _into = into


func add(paths: Array[String]) -> void:
	for p: String in paths:
		var rig: bool = p.ends_with(".json")
		if p in _todo or _into.has(p) or (rig and RigFile.has(p)): continue
		if not (FileAccess.file_exists(p) if rig else ResourceLoader.exists(p)): continue
		_todo.append(p)
		total += 1


## Every picture under `dir`.
static func pictures(dir: String) -> Array[String]:
	var out: Array[String] = []
	for f: String in ResourceLoader.list_directory(dir):   # knows the exported names too
		if f.ends_with("/"): out.append_array(pictures(dir + f))
		elif f.get_extension() in ["png", "webp", "jpg"]: out.append(dir + f)
	return out


## The sounds of a hero or an enemy (data/audio.json): only those of the fight at hand are in memory.
static func sounds(id: String) -> Array[String]:
	var map: Dictionary = ((Engine.get_main_loop() as SceneTree).root.get_node("DataManager").call("get_audio_map")) as Dictionary
	var out: Array[String] = []
	_files_in(((map.get("heroes", {}) as Dictionary).get(id, (map.get("enemies", {}) as Dictionary).get(id, {}))), map.get("sounds", {}) as Dictionary, out)
	return out


static func _files_in(v: Variant, sounds_of: Dictionary, out: Array[String]) -> void:
	if v is String:
		if sounds_of.has(v): out.append(str((sounds_of[v] as Dictionary).get("file", "")))
	elif v is Array:
		for x: Variant in v as Array: _files_in(x, sounds_of, out)
	elif v is Dictionary:
		for x: Variant in (v as Dictionary).values(): _files_in(x, sounds_of, out)


## What a fighter is drawn from: his rig and its pictures.
static func unit(id: String) -> Array[String]:
	var dir: String = "res://assets/sprites/units/%s/rig/" % id
	var out: Array[String] = [dir + "rig.json"]
	out.append_array(pictures(dir))
	return out


## Reads nothing more: what is on its way is waited for and let go.
func stop() -> void:
	_todo.clear()
	for p: String in _flying: ResourceLoader.load_threaded_get(p)
	_flying.clear()


func part() -> float: return 1.0 if total == 0 else float(done) / float(total)


## Goes on for one picture of the screen; true when everything is there.
func step() -> bool:
	if DisplayServer.get_name() == "headless": return _step_here()
	for p: String in _rigs.keys():
		var got: Array = _rigs[p] as Array
		if not WorkerThreadPool.is_task_completed(int(got[0])): continue
		WorkerThreadPool.wait_for_task_completion(int(got[0]))
		_rigs.erase(p)
		RigFile.keep(p, got[1] as Dictionary)
		done += 1
	for p: String in _flying.duplicate():
		if ResourceLoader.load_threaded_get_status(p) == ResourceLoader.THREAD_LOAD_IN_PROGRESS: continue
		_flying.erase(p)
		_keep(p, ResourceLoader.load_threaded_get(p))
	while not _todo.is_empty() and _flying.size() + _rigs.size() < AT_ONCE:
		var p: String = _todo.pop_front()
		if p.ends_with(".json"):
			var got: Array = [0, {}]
			got[0] = WorkerThreadPool.add_task(RigFile.fetch.bind(p, got))
			_rigs[p] = got
		elif ResourceLoader.load_threaded_request(p) == OK: _flying.append(p)
		else: _keep(p, load(p))
	return _todo.is_empty() and _flying.is_empty() and _rigs.is_empty()


func _step_here() -> bool:
	var t0: int = Time.get_ticks_usec()
	while not _todo.is_empty() and Time.get_ticks_usec() - t0 < SLICE_US:
		var p: String = _todo.pop_front()
		if p.ends_with(".json"): RigFile.read(p); done += 1
		else: _keep(p, load(p))
	return _todo.is_empty()


func _keep(p: String, r: Resource) -> void:
	if r != null: _into[p] = r
	done += 1
