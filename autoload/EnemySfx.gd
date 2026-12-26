class_name EnemySfx
extends Node
## An enemy's own sounds (data/audio.json "enemies", read by SfxBank.enemy_layers), a child of AudioManager that plays them through its play_key:
## - a rig clip's timeline as the clip starts (EventBus.enemy_clip_started). Delays are clip time: divided by the clip's speed (Frenzy), and the
##   timers follow the game's time scale (hit-stop) and stop while the game is paused, so the sounds stay on the clip's frames;
## - the enemy's battle events: its passives (EnemyPassives: bleed, rust, rustHeal, carapaceOn, carapaceHit; Veyrath's miasma). A stagger has one sound
##   for every enemy, AudioManager's "enemy_break" (the owner, 2026-12-22); the groans under "staggered" in the data are not played.
## A clip heard again within REPEAT_SEC stays quiet (a combo's quick hits each set the hurt pose). The death clip drops the layers still
## waiting (a combo cut short); so do a new fight and the hero's fall.

const REPEAT_SEC: float = 0.35
const PASSIVE_EVENTS: Dictionary = {"bleed": "bleed", "rust": "rust", "rust_heal": "rustHeal", "carapace_hit": "carapaceHit", "miasma": "miasma",
	"rend_bleed": "bleed", "rend_daze": "daze", "rend_daze_drain": "daze", "rend_burst": "bleedBurst", "rend_armor": "armorBreak",   # Veyrath: VeyrathRend
	"blind": "blind", "buff_torn": "buffTorn",   # VeyrathGale
	"souleye_bind": "souleyeBind", "souleye_break": "souleyeBreak", "souleye_drain": "souleyeDrain", "souleye_heal_block": "souleyeHealBlock",
	"souleye_weaken": "souleyeWeaken",   # VeyrathSoulEye
	"frenzy_shield": "frenzyShield", "frenzy_absorb": "frenzyAbsorb", "frenzy_break": "frenzyBreak", "frenzy_rend": "frenzyRend",   # VeyrathFrenzy
	"grave_buffs": "graveBuffs",   # VeyrathGrave
	"nightfall_drain": "nightfallDrain", "nightfall_fear": "nightfallFear",   # VeyrathNightfall
	"roar_ring": "roarRing",   # Vaelor: VaelorRoar (a sonic ring landed)
	"wave_break": "waveBreak", "wave_break_big": "waveBreakBig",
	"arrow_burst": "arrowBurst", "arrow_stone": "arrowStone", "arrow_through": "arrowThrough", "arrow_drawn": "arrowDrawn", "blood_torn": "bloodTorn", "blood_great": "bloodGreat", "blood_chop": "bloodChop", "blood_spat": "bloodSpat", "grave_laid": "graveLaid", "grave_tamped": "graveTamped", "well_scooped": "wellScooped", "well_drunk": "wellDrunk", "rope_hooked": "ropeHooked", "rope_lashed": "ropeLashed", "wind_struck": "windStruck", "well_up": "wellUp", "flesh_cloven": "fleshCloven", "flesh_ripped": "fleshRipped", "blood_pierced": "bloodPierced", "blood_impaled": "bloodImpaled", "knife_through": "knifeThrough", "knife_fallen": "knifeFallen", "knife_severed": "knifeSevered", "sun_burst": "sunBurst",
	"tribute_drain": "tributeDrain", "gold_on": "goldOn", "gold_coat": "goldCoat", "gold_through": "goldThrough", "gold_shell": "goldShell",   # King Auremont
	"blood_cut": "bloodCut", "blood_through": "bloodThrough",   # Bloodmail
	"stone_break": "stoneBreak", "stone_split": "stoneSplit", "stone_past_by": "stonePast"}   # the Gravelayer; the Sunpiercer in the line above Bloodmail, the line above the Black Tide Caller: an "event" of his effect rows (EnemyMoveDirector._fx)

var play: Callable   # AudioManager.play_key(key, extra_delay, extra_db)
var enemy_id: String = ""   # the enemy whose clips were heard last: its events are looked up under it
var _serial: int = 0
var _last: Dictionary = {}   # clip -> Time.get_ticks_msec() of its last start


static func make(player: Callable) -> EnemySfx:
	var es := EnemySfx.new()
	es.name = "EnemySfx"
	es.play = player
	return es


func _ready() -> void:
	var bus: Node = get_tree().root.get_node_or_null("EventBus")
	if bus == null: return
	bus.connect("enemy_clip_started", _on_clip)
	bus.connect("enemy_passive", _on_passive)
	bus.connect("battle_state_changed", _on_state)


## Whether this enemy keeps one of the game's shared sounds quiet (data/audio.json "enemies".<id>.silences).
func silences(event: String) -> bool:
	var all: Dictionary = DataManager.get_audio_map().get("enemies", {}) as Dictionary
	return event in ((all.get(enemy_id, {}) as Dictionary).get("silences", []) as Array)


func _on_clip(enemy: String, clip: String, speed: float) -> void:
	enemy_id = enemy
	var layers: Array = SfxBank.enemy_layers(DataManager.get_audio_map(), enemy, "clips", clip)
	if layers.is_empty(): return
	var now: int = Time.get_ticks_msec()
	if now - int(_last.get(clip, -100000)) < int(REPEAT_SEC * 1000.0): return
	_last[clip] = now
	if clip == "defeated": _serial += 1
	_schedule(layers, maxf(speed, 0.05))


func _on_passive(kind: String, value: int) -> void:
	if kind == "carapace":
		if value > 0: _event("carapaceOn")
	elif PASSIVE_EVENTS.has(kind):
		_event(str(PASSIVE_EVENTS[kind]))


func _on_state(state: int) -> void:
	if state == BattleFSM.State.BATTLE_INIT or state == BattleFSM.State.BATTLE_DEFEAT:
		drop()


## The fight is left: nothing it still had to play is heard.
func drop() -> void: _serial += 1; _last.clear()


func _event(event: String) -> void:
	if not enemy_id.is_empty(): _schedule(SfxBank.enemy_layers(DataManager.get_audio_map(), enemy_id, "events", event), 1.0)


func _schedule(layers: Array, speed: float) -> void:
	for layer: Variant in layers:
		var l: Dictionary = layer as Dictionary
		var delay: float = float(l["delayMs"]) / 1000.0 / speed
		if delay <= 0.0: play.call(str(l["key"]), 0.0, float(l["volumeDb"]))
		else: get_tree().create_timer(delay, false).timeout.connect(_fire.bind(_serial, str(l["key"]), float(l["volumeDb"])))


func _fire(serial: int, key: String, db: float) -> void:
	if serial == _serial: play.call(key, 0.0, db)
