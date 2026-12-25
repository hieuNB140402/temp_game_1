class_name ShopDoor
extends Button
## A door at the foot of the Shop's first page: a picture (or the faces of the heroes still locked) and the page's name; a red dot when
## something can be taken for free.

const NAMES: Dictionary = {"HEROES": "HEROES", "KEYS": "KEYS", "REWARDS": "FREE"}
const ICONS: Dictionary = {"HEROES": "helmet", "KEYS": "key_gold", "REWARDS": "ad"}
const FACES: int = 3
const FACE: float = 76.0

var dot: TextureRect

var _art: CenterContainer
var _shown: String = "-"
var _page: String = ""


func _init(page: String) -> void:
	_page = page
	name = "Door_%s" % page
	focus_mode = Control.FOCUS_NONE
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	custom_minimum_size = Vector2(0.0, 236.0)
	ButtonKit.set_faces(self, "slate")
	var vb := VBoxContainer.new()
	vb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	vb.offset_left = 30.0; vb.offset_right = -30.0; vb.offset_top = 24.0; vb.offset_bottom = -26.0
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", 6)
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(vb)
	_art = CenterContainer.new()
	_art.custom_minimum_size = Vector2(0.0, 124.0)
	_art.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.add_child(_art)
	var title: Label = ArchiveArt.text(str(NAMES[page]), 36, UiTokens.GOLD_LIGHT, true)
	title.name = "Title"
	UiTokens.style(title, "title", UiTokens.GOLD_LIGHT)
	title.add_theme_font_size_override("font_size", 38)
	vb.add_child(title)
	dot = ArchiveArt.dot(self, false)
	dot.offset_left = -68.0; dot.offset_top = 28.0; dot.offset_right = -28.0; dot.offset_bottom = 68.0   # clear of the rim


func _ready() -> void:
	for state: String in ["normal", "hover", "pressed", "disabled", "hover_pressed"]:   # the thin frame of a card, as on Home
		add_theme_stylebox_override(state, get_theme_stylebox("panel", "Card"))
	button_down.connect(func() -> void: modulate = Color(0.72, 0.72, 0.78))
	button_up.connect(func() -> void: modulate = Color.WHITE)


## The dot, and the pictures (rebuilt only when the heroes still locked change).
func refresh(online: bool) -> void:
	var locked: Array[Dictionary] = []
	match _page:
		"HEROES":
			for h: Dictionary in _node("DataManager").call("get_all_heroes") as Array:
				if not HeroUnlock.is_open(h): locked.append(h)
		"REWARDS":
			var left: int = 0
			for o: Dictionary in ShopAds.offers(): left += int(o["left"])
			dot.visible = (left > 0 and online) or _weekly_waits()
	var key: String = ",".join(locked.map(func(h: Dictionary) -> String: return str(h["id"])))
	if key == _shown: return
	_shown = key
	for c: Node in _art.get_children(): c.queue_free()
	if locked.is_empty():
		var ic: TextureRect = UiKit.icon_rect(str(ICONS[_page]), 116)
		_art.add_child(ic)
		return
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_art.add_child(row)
	for h: Dictionary in locked.slice(0, FACES):
		row.add_child(ShopHeroes.picture(str(h["id"]), true, str(h.get("rank", "")), FACE, 0.0))


func _weekly_waits() -> bool:
	var w: Dictionary = ShopAds.weekly()
	return (w["tiers"] as Array).any(func(t: Dictionary) -> bool: return int(w["watched"]) >= int(t["ads"]) and not (w["claimed"] as Array).has(int(t["ads"])))


func _node(node_name: String) -> Node:
	return (Engine.get_main_loop() as SceneTree).root.get_node(node_name)
