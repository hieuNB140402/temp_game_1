class_name ActTag
extends Control
## What has just been done, on a small stone tag over the hero's head: the hourglass turning over as he gives up his turn (skip), or the piece of gear and its passive's name
## as it strikes back (gear), so nobody has to guess where the thorns came from. One tag at a time: the same one again only stays longer.

const H: float = 96.0
const ICON: float = 72.0
const SECS: float = 0.95
const WORD: int = 30
const LIFT: Dictionary = {"skip": 24.0, "gear": 150.0}   # over the head; the gear's stands clear of the damage and the energy a parry brings

var _hud: BattleHUD
var _key: String = ""
var _icon: TextureRect
var _tw: Tween


## SKIP TURN was pressed. The plate comes back even when the enemy, staggered, has no turn of his own: YOUR TURN says that one has gone by.
static func skip(hud: BattleHUD) -> bool:
	if hud.fsm.current_state != BattleFSM.State.PLAYER_DECISION: return false
	hud._turn_plate.again()
	var t: ActTag = _make(hud, "skip", "skip", UiKit.icon("hourglass"), "")
	t._icon.pivot_offset = Vector2(ICON, ICON) * 0.5
	var tw: Tween = t._icon.create_tween().set_ignore_time_scale(true)
	tw.tween_property(t._icon, "rotation", PI, 0.42).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN_OUT).set_delay(0.1)
	hud.get_tree().root.get_node("AudioManager").call("play_sfx", "sfx_ui_click")
	return hud.fsm.skip_turn()


static func gear(hud: BattleHUD, id: String) -> void:
	var sig: Dictionary = hud.fsm.relics.gear.sig.get(id, {}) as Dictionary
	if not sig.is_empty(): _make(hud, id, "gear", StatusBook.picture({"item": str(sig["kind"])}), Loc.t(str(sig["name"])))


## A rule of the place takes its toll (StageTollHud): its picture and its name.
static func rule(hud: BattleHUD, id: String, title: String) -> void:
	_make(hud, id, "gear", UiKit.icon(str(RunBook.MUTATOR_ICONS.get(id, "skull"))), Loc.t(title))


## A debuff of the enemy's takes its share (StageTollHud): its picture and its name.
static func debuff(hud: BattleHUD, kind: String) -> void:
	_make(hud, kind, "gear", StatusBook.icon(kind), Loc.t(str((StatusBook.TEXTS[kind] as Array)[0])))


## A bonus that grows in the fight (Valeria's corrupted form): what it stands at now.
static func grown(hud: BattleHUD, it: Dictionary) -> void:
	_make(hud, "%s %d" % [it["kind"], it["n"]], "gear", StatusBook.picture(it), str(it["show"]))


static func _make(hud: BattleHUD, key: String, lift: String, tex: Texture2D, word: String) -> ActTag:
	var was: ActTag = hud.floating_layer.get_node_or_null("ActTag") as ActTag
	if was != null:
		if was._key == key and key != "skip": was._stay(false); return was
		was.name = "OldTag"; was.queue_free()
	var t := ActTag.new()
	t.name = "ActTag"; t._hud = hud; t._key = key
	t._build(tex, word)
	hud.floating_layer.add_child(t)
	var who: UnitActor = hud.hero_actor
	var x: float = clampf(who._home_pos.x, t.size.x * 0.5 + 16.0, hud.get_viewport().get_visible_rect().size.x - t.size.x * 0.5 - 16.0)
	t.position = Vector2(x - t.size.x * 0.5, who._home_pos.y - float(HitNumbers.HEAD.get(who.unit_id, 300)) - float(LIFT[lift]) - H).round()
	t._stay(true)
	return t


func _build(tex: Texture2D, word: String) -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var f: Font = UiTokens.bold_font()
	var w: float = 0.0 if word.is_empty() else f.get_string_size(word, HORIZONTAL_ALIGNMENT_LEFT, -1, WORD).x + 14.0
	size = Vector2(ICON + 28.0 + w, H)
	pivot_offset = size * 0.5
	var face := Panel.new()
	face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	face.size = size
	face.add_theme_stylebox_override("panel", UiKit.frame_box("card"))
	add_child(face)
	_icon = TextureRect.new()
	_icon.texture = tex
	_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; _icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_icon.position = Vector2(14.0, (H - ICON) * 0.5); _icon.size = Vector2(ICON, ICON)
	_icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiKit.crisp(_icon)
	add_child(_icon)
	if word.is_empty(): return
	var l := Label.new()
	l.text = word
	l.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
	l.position = Vector2(ICON + 22.0, 0.0); l.size = Vector2(w, H)
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.add_theme_font_override("font", f); l.add_theme_font_size_override("font_size", WORD)
	l.add_theme_color_override("font_color", UiTokens.GOLD_LIGHT)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(l)


## In (with a small pop when it is new), a while, out: in real time, a parry's freeze must not hold it.
func _stay(fresh: bool) -> void:
	if _tw != null: _tw.kill()
	_tw = create_tween().set_ignore_time_scale(true)
	modulate.a = 1.0
	if fresh:
		scale = Vector2(0.6, 0.6)
		_tw.tween_property(self, "scale", Vector2.ONE, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_tw.tween_interval(SECS)
	_tw.tween_property(self, "modulate:a", 0.0, 0.18)
	_tw.tween_callback(queue_free)
