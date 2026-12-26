class_name HeroUnlock
extends RefCounted
## Who owns which hero, and how one is bought. The list of heroes (HeroPicker, UNLOCK) and the Shop (BUY) both call this, so the price and the
## roster change live in one place. A hero with unlockType FREE (the first hero) is always open; one with GEMS is bought for
## `unlockCost` Gems, added to `roster.unlockedHeroes` and made the active hero.


static func is_open(hero: Dictionary) -> bool:
	var unlocked: Array = _roster().get("unlockedHeroes", [])
	return unlocked.has(str(hero.get("id", ""))) or str(hero.get("unlockType", "")) == "FREE"


## A locked hero played for free for a while after an ad (roster.heroTrial; SaveManager.expire_hero_trial ends it).
static func on_trial(hero: Dictionary) -> bool:
	var trial: Dictionary = _roster().get("heroTrial", {})
	return not hero.is_empty() and str(trial.get("heroId", "")) == str(hero.get("id", ""))


static func cost(hero: Dictionary) -> int:
	return int(hero.get("unlockCost", 0))


## A closed hero that is sold for Gems (not the FREE one, not a coming-soon placeholder).
static func for_sale(hero: Dictionary) -> bool:
	return not hero.is_empty() and str(hero.get("unlockType", "")) == "GEMS" and not is_open(hero)


static func can_buy(hero: Dictionary) -> bool:
	return for_sale(hero) and int(_sm().call("get_currency", "gems")) >= cost(hero)


## Makes an unlocked hero the active hero (the one the next run uses) and saves.
static func select(hero_id: String) -> void:
	var sm: Node = _sm()
	var roster: Dictionary = _roster()
	roster["selectedHeroId"] = hero_id
	(sm.get("data") as Dictionary)["roster"] = roster
	sm.call("save_game")


## Buys a hero with Gems: false and nothing changed when he is open already, not for sale, or the Gems fall short.
static func unlock(hero_id: String) -> bool:
	var hero: Dictionary = (Engine.get_main_loop() as SceneTree).root.get_node("DataManager").call("get_hero", hero_id) as Dictionary
	if not can_buy(hero):
		return false
	var sm: Node = _sm()
	var roster: Dictionary = _roster()
	var unlocked: Array = roster.get("unlockedHeroes", [])
	unlocked.append(hero_id)
	roster["unlockedHeroes"] = unlocked
	roster["selectedHeroId"] = hero_id
	(sm.get("data") as Dictionary)["roster"] = roster   # the roster is final before the spend announces the new wallet
	return bool(sm.call("spend_currency", "gems", cost(hero)))


## The hero just bought comes in, over everything (HeroUnlockShow; read by its path: Home must not pull the battle's code in). `at`: where his picture was
## on the screen. `back` is called once the player has seen it.
static func present(from: Control, hero_id: String, at: Rect2, back: Callable) -> void:
	var show: Control = (load("res://scenes/home/HeroUnlockShow.gd") as GDScript).new() as Control
	var host: Node = GearInfo.popup_host(from)
	host.add_child(show)
	show.connect("closed", back)
	show.connect("skills_pressed", func() -> void:
		var tree := SkillTreePopup.new()
		host.add_child(tree)
		tree.open_for(hero_id)
		tree.closed.connect(back))
	show.call("open_for", hero_id, at)


static func _roster() -> Dictionary:
	return (_sm().get("data") as Dictionary).get("roster", {}) as Dictionary


static func _sm() -> Node:
	return (Engine.get_main_loop() as SceneTree).root.get_node("SaveManager")
