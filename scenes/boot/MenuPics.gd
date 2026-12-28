class_name MenuPics
extends RefCounted
## The large pictures only Home's pages show (the SKILLS screen, the ARCHIVE, the pages before a mode, the paintings of the heroes), 20 MB of those the splash read: let go while a fight
## goes on (UiRouter) and read again on worker threads once Home stands (MainHome). A page opened sooner reads its own itself.

const UI: String = "res://assets/sprites/ui/"
const FILES: Array[String] = ["archive_papers", "crypt_map", "scene_crypt", "scene_wall", "scene_floor", "mode_scenes"]
const AFTER: int = 40   # pictures of the screen: Home has faded in

static var _job: AssetLoad
static var _wait: int = 0
static var _gone: bool = false


static func _ours(path: String) -> bool:
	if path.begins_with(UI + "skills/"): return not path.ends_with("_s.png") and not path.ends_with("_w.png")   # those two are the battle panel's
	return path.begins_with(UI + "archive/") or path.begins_with(UI + "heroes/") or path.get_file().get_basename() in FILES


static func away() -> void:
	if _job != null:
		_job.stop()
		_end()
	if AssetLoad.kept.is_empty(): return   # a game that began without the splash
	for p: String in AssetLoad.kept.keys():
		if _ours(p): AssetLoad.kept.erase(p)
	_gone = true


static func back() -> void:
	if not _gone: return
	_gone = false
	var tree: SceneTree = Engine.get_main_loop() as SceneTree
	var hero: String = str(((tree.root.get_node("SaveManager").get("data") as Dictionary).get("roster", {}) as Dictionary).get("selectedHeroId", SaveMigration.DEFAULT_HERO))
	var skills: String = str(tree.root.get_node("DataManager").call("get_skill_tree", hero))
	_job = AssetLoad.new(AssetLoad.kept)
	_job.add(AssetLoad.pictures(UI).filter(func(p: String) -> bool: return _ours(p) and Splash._wanted(p, skills)))
	_wait = AFTER
	tree.process_frame.connect(_read_on)


static func _read_on() -> void:
	_wait -= 1
	if _wait <= 0 and _job.step(): _end()


static func _end() -> void:
	_job = null
	(Engine.get_main_loop() as SceneTree).process_frame.disconnect(_read_on)
