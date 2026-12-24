extends "res://tools/rig/buttons_screens_base.gd"
## The hero levels (docs/ai_specs/14_hero_levels.md): the Hero tab, the level screen in its states, the EXP card at the end of a run, the gifts in the ARCHIVE.
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/level_shot.gd -- <out dir> [hero fight archive]

const ALD: String = "hero_aldric_veyr"


func _tag() -> String: return "level"
func _groups() -> Array[String]: return ["hero", "fight", "archive"]


func _open(tab: HeroGearTab) -> StatsDialog:
	tab.call("_on_stats_pressed")
	await _wait(20)
	return last_of(GearInfo.popup_host(tab), "StatsDialog") as StatsDialog


func g_hero() -> void:
	rich_save()
	HeroLevels.grant(ALD, HeroLevels.xp_at(12) + 280)
	HeroLevels.spend(ALD, {"attack": 5, "maxHp": 3})
	HeroLevels.take_gifts(ALD)
	HeroLevels.grant(ALD, 0)
	var home: MainHome = await make_home("HERO")
	var tab: HeroGearTab = hero_tab(home)
	snap(1, "hero_tab")
	var d: StatsDialog = await _open(tab)
	snap(2, "level_points")
	d.call("_move", "attack", 1); d.call("_move", "critRate", 1)
	await _wait(6)
	snap(3, "level_preview")
	d.close()
	await _wait(6)
	HeroLevels.grant(ALD, 999999)
	HeroLevels.spend(ALD, {"attack": 10, "maxHp": 4, "defense": 4, "critRate": 3})
	d = await _open(tab)
	snap(4, "level_max")
	d.close()
	await _wait(6)
	tab.call("_activate_trial_hero", "hero_hellfire_samurai")
	await _wait(10)
	d = await _open(tab)
	snap(5, "level_locked")


## A won last fight (30 frames a second from the kill), then the end of an Abyss run.
func g_fight() -> void:
	rich_save()
	HeroLevels.grant(ALD, HeroLevels.xp_at(8) + 200)
	em.call("start_stage_expedition", 1, 9)
	var last: int = (em.get("nodes") as Array).size() - 1
	em.set("node_index", last); em.set("contract_prompted_for_node", last)
	var sc: Node = await make_battle(40)
	var got: Dictionary = HeroLevels.grant(ALD, 560)
	HeroLevels._run = {"hero": ALD, "from": got["from"], "to": got["to"], "gain": 560}
	var fsm: BattleFSM = battle_fsm(sc)
	fsm.enemy_hp = 0
	fsm._enter_post_action_check()
	for i: int in range(80):
		await _wait(2)
		snap(100 + i, "end")
	sc.queue_free()
	await _wait(6)
	em.call("start_abyss")
	sc = await make_battle(40)
	fsm = battle_fsm(sc)
	got = HeroLevels.grant(ALD, 90)
	HeroLevels._run = {"hero": ALD, "from": got["from"], "to": got["to"], "gain": 90}
	AbyssOverlay.finish(sc.find_children("*", "ExpeditionOverlay", true, false).front() as ExpeditionOverlay, true, false)
	await _wait(90)
	snap(20, "abyss_end")


func g_archive() -> void:
	rich_save()
	HeroLevels.grant(ALD, HeroLevels.xp_at(12) + 280)
	var home: MainHome = await make_home("ARCHIVE")
	var page := ArchiveEntry.new()
	home.add_child(page)
	page.open_for("HEROES", ALD)
	await _wait(20)
	snap(30, "archive_hero")
	page.claim_btn.pressed.emit()
	await _wait(10)
	snap(31, "archive_claimed")
