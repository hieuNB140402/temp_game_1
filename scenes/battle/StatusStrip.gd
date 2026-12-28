class_name StatusStrip
extends Control
## One side's buffs and debuffs in one row under its HP bar: every status is an icon of the same size, a green rim for a good one and a red
## rim for a bad one, a gold one for the hero's Relics and a violet one for a Survival enemy's affixes, the turns or stacks in the corner. A status that has just
## come, or grown, pops, and so does a Relic or an affix that acts. A long row goes on in a second line. A tap explains the row (StatusSheet).

const CHIP: float = 58.0
const GAP: float = 6.0
const GOOD: Color = Color("4fbf6a")
const BAD: Color = Color("d8424a")
const KEPT: Color = Color("c9a24a")    # a Relic: there all fight
const AFFIX: Color = Color("9a6be0")
const POP_SEC: float = 0.34

var hud: BattleHUD
var on_enemy: bool = false
var items: Array[Dictionary] = []
var _pop: Dictionary = {}      # kind -> seconds left of its pop
var _poll: float = 0.0


static func attach(h: BattleHUD) -> void:
	for side: Array in [[h.hero_card, false], [h.enemy_card, true]]:
		var row: HBoxContainer = (side[0] as Node).get_node("VBox/StatusRow") as HBoxContainer
		var there: StatusStrip = row.get_node_or_null("Strip") as StatusStrip
		if there != null: there._poll = 0.0; continue   # the next fight of a run: the last enemy's marks go with this picture
		var s := StatusStrip.new()
		s.name = "Strip"; s.hud = h; s.on_enemy = bool(side[1])
		row.add_child(s)
		row.move_child(s, 0)


func _init() -> void:
	texture_filter = UiKit.ICON_FILTER
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	custom_minimum_size = Vector2(0.0, CHIP)


static func rim(it: Dictionary) -> Color:
	if it.has("kept"): return AFFIX if str(it["kept"]) == "affix" else KEPT
	return GOOD if bool(it["good"]) else BAD


## A Relic or an affix has just acted.
static func pop(h: BattleHUD, enemy_side: bool, kind: String) -> void:
	var s: StatusStrip = ((h.enemy_card if enemy_side else h.hero_card) as Node).get_node_or_null("VBox/StatusRow/Strip") as StatusStrip
	if s != null: s._pop[kind] = POP_SEC


func _per_line() -> int: return maxi(1, int((size.x + GAP) / (CHIP + GAP)))


## The place of every status, counted in chips from the start of the row: one that shows its number beside the icon ("show") takes two.
func _slots() -> PackedInt32Array:
	var per: int = _per_line()
	var out := PackedInt32Array()
	var at: int = 0
	for it: Dictionary in items:
		var need: int = mini(per, 2 if it.has("show") else 1)
		if at % per + need > per: at += per - at % per
		out.append(at); at += need
	return out


@warning_ignore("integer_division")
func lines() -> int:
	var at: PackedInt32Array = _slots()
	return 0 if at.is_empty() else at[-1] / _per_line() + 1


## The second line hangs under the row (the card keeps its height): it takes taps too.
func _has_point(at: Vector2) -> bool:
	return Rect2(Vector2.ZERO, Vector2(size.x, maxf(size.y, float(lines()) * (CHIP + GAP)))).has_point(at)


func _process(delta: float) -> void:
	if not _pop.is_empty():
		for k: String in _pop.keys():
			_pop[k] = float(_pop[k]) - delta
			if float(_pop[k]) <= 0.0: _pop.erase(k)
		queue_redraw()
	_poll -= delta
	if _poll > 0.0 or hud == null: return
	_poll = 0.08
	var now: Array[Dictionary] = StatusBook.enemy(hud.fsm) if on_enemy else StatusBook.hero(hud.fsm)
	if now == items: return
	var had: Dictionary = {}
	for it: Dictionary in items: had[it["kind"]] = int(it["n"])
	for it: Dictionary in now:
		if not had.has(it["kind"]) or int(it["n"]) > int(had[it["kind"]]):
			_pop[it["kind"]] = POP_SEC
			if it.has("show") and not on_enemy and hud.fsm.current_state != BattleFSM.State.BATTLE_INIT: ActTag.grown(hud, it)
	var was: int = lines()
	items = now
	if lines() != was: HudLayout.place_banner(hud)
	queue_redraw()


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and (event as InputEventMouseButton).pressed and (event as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT and not items.is_empty():
		StatusSheet.open(hud, on_enemy)
		accept_event()


@warning_ignore("integer_division")
func _draw() -> void:
	if items.is_empty(): return
	var per: int = _per_line()
	var f: Font = UiTokens.number_font()
	var slots: PackedInt32Array = _slots()
	const PX: float = CHIP
	for i: int in range(items.size()):
		var it: Dictionary = items[i]
		var x: float = (CHIP + GAP) * float(slots[i] % per)
		if on_enemy: x = size.x - PX - x   # the enemy's side is mirrored
		var c := Vector2(x + PX * 0.5, PX * 0.5 + (CHIP + GAP) * float(slots[i] / per))
		var t: float = float(_pop.get(it["kind"], 0.0)) / POP_SEC
		draw_set_transform(c, 0.0, Vector2.ONE * (1.0 + 0.55 * t * t))
		var r := Rect2(-PX * 0.5, -PX * 0.5, PX, PX)
		draw_rect(r, UiTokens.INK)
		draw_rect(r.grow(-2.0), rim(it))
		draw_rect(r.grow(-5.0), Color("17131a"))
		var tint: Color = (it.get("tint", Color.WHITE) as Color)
		draw_texture_rect(StatusBook.picture(it), Rect2(-24.0, -24.0, 48.0, 48.0), false, tint.lerp(Color(2.2, 2.0, 1.7), t))
		if it.has("show"):   # a number to be read at a glance: large, beside the icon
			var big: String = str(it["show"])
			var spot := Vector2(PX * 0.5 + 3.0, 13.0)
			draw_string_outline(f, spot, big, HORIZONTAL_ALIGNMENT_LEFT, -1, 36, 10, UiTokens.INK)
			draw_string(f, spot, big, HORIZONTAL_ALIGNMENT_LEFT, -1, 36, UiTokens.GOLD_LIGHT if bool(it.get("full", false)) else Color.WHITE)
		elif int(it["n"]) > 0:
			var s: String = str(int(it["n"]))
			var w: float = f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 28).x
			var at := Vector2(PX * 0.5 - w - 1.0, PX * 0.5 - 1.0)
			draw_string_outline(f, at, s, HORIZONTAL_ALIGNMENT_LEFT, -1, 28, 9, UiTokens.INK)
			draw_string(f, at, s, HORIZONTAL_ALIGNMENT_LEFT, -1, 28, Color.WHITE)
	draw_set_transform(Vector2.ZERO)
