class_name TutorialFlow
extends RefCounted
## Where a new player is in the tutorial, kept in the save (`tutorial`): each part begins again where the game was closed.
##   LANG (English or Tiếng Việt) > NIGHT (cutscene) > FIGHT (TutorialCoach) > LEGION (cutscene) > GEAR > SKILLS > PLAY (on Home: HomeGuide) > GATE (cutscene) > DONE
## The parts that are not on Home play in Story.tscn. `again`: a replay from the settings; it is not saved, gives nothing and leaves Home alone.

const STORY: String = "res://scenes/tutorial/Story.tscn"
const HOME: String = "res://scenes/home/MainHome.tscn"
const IN_STORY: Array[String] = ["LANG", "NIGHT", "FIGHT", "LEGION", "GATE"]
const ON_HOME: Array[String] = ["GEAR", "SKILLS", "PLAY"]
const GIFT: String = "eq_sword_r"
const LOOKS: Array[String] = ["SHOP", "QUESTS", "ARCHIVE", "UPGRADE"]   # screens that say one thing the first time they open (HomeGuide)

static var again: String = ""


static func _root(n: String) -> Node: return (Engine.get_main_loop() as SceneTree).root.get_node(n)
static func book() -> Dictionary: return ((_root("SaveManager").get("data") as Dictionary).get("tutorial", {}) as Dictionary)
static func step() -> String: return again if not again.is_empty() else str(book().get("step", "DONE"))


static func to(next: String) -> void:
	if not again.is_empty(): again = "" if next == "DONE" else next; return
	book()["step"] = next
	_root("SaveManager").call("save_game")


## The sword one of the fallen leaves him, once.
static func give() -> void:
	if not again.is_empty() or bool(book().get("gift", false)): return
	book()["gift"] = true
	book()["sword"] = str((_root("InventoryManager").call("add_equipment_instance", GIFT, 1, false) as Dictionary).get("instanceId", ""))


## The whole tutorial is passed over: the sword is his all the same.
static func skip() -> void: give(); to("DONE")


## The teaching fight is over: where to now.
static func after_fight(skipped: bool) -> String:
	if skipped: skip(); return HOME
	to("LEGION")
	return STORY


static func replay() -> void: again = "NIGHT"; _root("UiRouter").call("go", STORY)


## PLAY at the end of the tutorial opens the gate first; true when it did.
static func opens_gate() -> bool:
	if step() != "PLAY": return false
	to("GATE")
	_root("UiRouter").call("go", STORY)
	return true


static func fresh(screen: String) -> bool: return step() == "DONE" and not (book().get("seen", LOOKS) as Array).has(screen)
static func saw(screen: String) -> void: (book()["seen"] as Array).append(screen); _root("SaveManager").call("save_game")
static func guides() -> bool: return ON_HOME.has(step()) or LOOKS.any(fresh)
