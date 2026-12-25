class_name TreasureSheet
extends ScenePage
## Treasure Hunt's vaults (TreasureRun), opened from its Modes poster: three gates in a crypt wall, each darker and richer than the one before. The hero stands before
## the gate that is picked; under it its name, how strong its foes are and how rich its chests. A gate that is not open yet shows a lock and what opens it.

signal started(tier: int)

const GATE := Vector2(328.0, 760.0)
const FOOT: float = 420.0
const ACTOR: PackedScene = preload("res://scenes/battle/UnitActor.tscn")

var gates: Array[Button] = []
var _tier: int = 1
var _hero: Node2D
var _foot: Control
var _floor: TextureRect
var _start: Button


func open() -> void:
	_tier = TreasureRun.top_tier()
	_shell("TREASURE HUNT", "res://assets/sprites/ui/scene_crypt.png", Color(0.8, 0.8, 0.85))
	set_marks([["chest_gold", str(TreasureRun.maps_left())], ["hourglass", TreasureRun.new_day_text()]])
	_floor = TextureRect.new()
	_floor.texture = load("res://assets/sprites/ui/scene_floor.png") as Texture2D
	_floor.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_floor.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_floor.mouse_filter = Control.MOUSE_FILTER_IGNORE
	page.add_child(_floor)
	for d: Variant in TreasureRun.cfg().get("tiers", []) as Array:
		var g: Button = _gate(d as Dictionary)
		page.add_child(g)
		gates.append(g)
	_foot = Control.new()
	_foot.name = "Foot"
	_foot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	page.add_child(_foot)
	_hero = Node2D.new()
	page.add_child(_hero)
	var who: UnitActor = ACTOR.instantiate() as UnitActor
	_hero.add_child(who)
	who.setup_unit(str(get_tree().root.get_node("SaveManager").get("data").get("roster", {}).get("activeHeroId", "hero_aldric_veyr")), true, false)
	_arrange()


func pick(t: int) -> void:
	_tier = t
	var was: Vector2 = _hero.position
	_arrange()
	var to: Vector2 = _hero.position
	_hero.position = was
	create_tween().tween_property(_hero, "position", to, 0.35).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)


func _lay(s: Vector2) -> void:
	if _foot == null: return
	var k: float = minf(1.0, (s.x - 16.0) / (GATE.x * 3.0))
	var room: float = s.y - TOP - FOOT
	var y: float = TOP + maxf(0.0, room - GATE.y * k - 250.0) * 0.6
	for i: int in gates.size():
		var t: int = i + 1
		gates[i].scale = Vector2(k, k)
		gates[i].position = Vector2(roundf(s.x * 0.5 + (float(i) - 1.5) * GATE.x * k), roundf(y))
		tone(gates[i], Color.WHITE if t == _tier else (Color(0.52, 0.52, 0.58) if TreasureRun.tier_open(t) else Color(0.3, 0.3, 0.36)))
	var broad: float = maxf(270.0 * PX, get_viewport_rect().size.x)   # to the edges of the screen, under the notch too
	_floor.size = Vector2(broad, 240.0 * broad / 270.0)
	_floor.position = Vector2((s.x - broad) * 0.5, roundf(y + GATE.y * k - 10.0))
	_hero.position = Vector2(s.x * 0.5 + (float(_tier) - 2.0) * GATE.x * k, minf(y + GATE.y * k + 190.0, s.y - FOOT - 16.0))
	_foot.position = Vector2(0.0, s.y - FOOT); _foot.size = Vector2(s.x, FOOT)
	_fill_foot()


func _gate(d: Dictionary) -> Button:
	var t: int = int(d["id"])
	var b: Button = tap("TreasureTier_%d" % t, "a vault gate: picked = lit, shut = dark with a lock", pick.bind(t))
	b.size = GATE
	b.disabled = not TreasureRun.tier_open(t)
	b.add_child(art("GATE_%d" % t))
	if b.disabled:
		pic(b, "lock", 120.0, Vector2(104.0, 380.0), Color(2.2, 2.2, 2.2))
		line(b, str(d.get("label", "LOCKED")), 32, Color(2.6, 2.4, 2.0), Rect2(60.0, 510.0, 208.0, 60.0))
	return b


func _fill_foot() -> void:
	clear(_foot)
	var d: Dictionary = TreasureRun.tier_def(_tier)
	var w: float = minf(_foot.size.x - 60.0, 960.0)
	var x: float = (_foot.size.x - w) * 0.5
	line(_foot, Loc.up(str(d.get("name", ""))), 60, UiKit.GOLD, Rect2(x, 20.0, w, 80.0))
	var row := HBoxContainer.new()
	row.name = "Facts"
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 34)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	put(_foot, row, Rect2(x, 116.0, w, 100.0))
	row.add_child(ModeTile.mark("skull", str(d.get("refStage", d.get("stage", ""))).replace(":", "-"), 84.0))   # the campaign stage its foes are as strong as
	row.add_child(ModeTile.mark("chest_gold", "x%.1f" % float(d.get("loot", 1.0)), 84.0))
	put(_foot, MoreButton.make("TreasureMoreBtn", _tell), Rect2(x + w - UiTokens.TOUCH, 136.0, UiTokens.TOUCH, MoreButton.TILE_H))
	_start = go(_foot, "TreasureStart", "START HUNT", "primary", Rect2(x, 262.0, w, 130.0), 46, func() -> void:
		if not TreasureRun.can_start(_tier): return
		started.emit(_tier)
		queue_free())
	_start.disabled = not TreasureRun.can_start(_tier)


func _tell() -> void:
	var d: Dictionary = TreasureRun.tier_def(_tier)
	tell(Loc.t(str(d.get("name", ""))), UiKit.GOLD, [["skull", "", Loc.t("Foes as strong as stage %s  •  Loot x%.1f") % [str(d.get("refStage", "")).replace(":", "-"), float(d.get("loot", 1.0))]],
		["chest_gold", "", "Battles, traps, chests, a merchant and an altar lie between you and its keeper; his chest is the richest. A fall keeps half the bag."]])
