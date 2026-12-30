class_name HeroArt
extends Control
## The hero on Home and on the HERO screen as the player likes him: the pixel figure on his dais, or his painting (art_src/hero_pictures/make.py) across the
## screen, its edges lost in the hall. One choice for both screens (save `settings.heroArt`), changed by a small button that shows the face of the other look.

const PAINT: String = "res://assets/sprites/paint/%s.png"      # not under ui/: only the hero in use is ever read
const HEAD: String = "res://assets/sprites/ui/heroes/%s_px.png"
const GROUP: StringName = &"hero_art"
const SWITCH: float = 100.0
const FACE_X: Dictionary = {"hero_aldric_veyr": 0.53, "hero_hellfire_samurai": 0.66, "hero_althea_cineris": 0.53, "hero_valeria_veyr": 0.53}   # what stays in the middle where the sides are cut
const EDGES: String = "shader_type canvas_item;
uniform vec2 room; uniform vec3 fade;   // the sides, top, foot: points
varying vec2 at;
void vertex() { at = VERTEX; }
void fragment() {
	float a = smoothstep(0.0, fade.y, at.y) * smoothstep(0.0, fade.z, room.y - at.y);
	if (fade.x > 0.0) a *= smoothstep(0.0, fade.x, at.x) * smoothstep(0.0, fade.x, room.x - at.x);
	COLOR.a *= a;
}"

static var _shader: Shader

var switch_btn: Button
var _pic: TextureRect
var _thumb: TextureRect
var _hides: Array[CanvasItem] = []
var _id: String = ""


static func painted() -> bool: return str((_save().get("settings", {}) as Dictionary).get("heroArt", "pixel")) == "paint"
static func _save() -> Dictionary: return (Engine.get_main_loop() as SceneTree).root.get_node("SaveManager").get("data") as Dictionary


## `hides`: what stands there in the pixel look only.
static func attach(host: Control, hides: Array[CanvasItem]) -> HeroArt:
	var a := HeroArt.new()
	a._hides = hides
	host.add_child(a)
	host.add_child(a.switch_btn)
	return a


func _init() -> void:
	name = "HeroArt"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_to_group(GROUP)
	if _shader == null:
		_shader = Shader.new()
		_shader.code = EDGES
	_pic = TextureRect.new()
	_pic.name = "Painting"
	_pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_pic.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_pic.material = ShaderMaterial.new()
	(_pic.material as ShaderMaterial).shader = _shader
	add_child(_pic)
	switch_btn = Button.new()
	switch_btn.name = "HeroArtBtn"
	switch_btn.focus_mode = Control.FOCUS_NONE
	ButtonKit.assign(switch_btn, "slate")
	_thumb = TextureRect.new()
	_thumb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_thumb.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_thumb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 14)
	switch_btn.add_child(_thumb)
	switch_btn.pressed.connect(_change)


func _change() -> void:
	var sm: Node = get_tree().root.get_node("SaveManager")
	((sm.get("data") as Dictionary)["settings"] as Dictionary)["heroArt"] = "pixel" if painted() else "paint"
	sm.call("save_game")
	get_tree().call_group(GROUP, "refresh")
	if painted(): UiMotion.fade_in(_pic, 0.25)


func show_hero(id: String) -> void:
	_id = id
	refresh()


func refresh() -> void:
	var on: bool = painted() and ResourceLoader.exists(PAINT % _id)
	_pic.visible = on
	for c: CanvasItem in _hides:
		c.visible = not on
		c.process_mode = Node.PROCESS_MODE_DISABLED if on else Node.PROCESS_MODE_INHERIT
	_pic.texture = null
	if on:
		var part := AtlasTexture.new()
		part.atlas = load(PAINT % _id) as Texture2D
		_pic.texture = part
		_cut()
	var other: String = (HEAD if on else SkillTreeArt.AVATAR) % _id
	switch_btn.visible = ResourceLoader.exists(PAINT % _id)
	if switch_btn.visible: _thumb.texture = load(other) as Texture2D
	_thumb.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST if on else CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS


## The painting fills `room`, or the whole width of the screen (`wide`: nothing cuts the host off there); on a wide screen it keeps its shape in the middle and its sides fade too. `foot`: how much of its lower end is lost in the dark.
func place(room: Rect2, foot: float, button: Vector2, wide: bool = false) -> void:
	if not is_inside_tree(): return
	var screen: float = get_viewport_rect().size.x
	var w: float = minf(screen if wide else room.size.x, room.size.y * 1.9)
	_pic.position = Vector2(room.get_center().x - w * 0.5, room.position.y).round()
	_pic.size = Vector2(w, room.size.y).round()
	var mat: ShaderMaterial = _pic.material as ShaderMaterial
	mat.set_shader_parameter("room", _pic.size)
	mat.set_shader_parameter("fade", Vector3(w * 0.2 if w < screen - 1.0 else 0.0, 44.0, foot))
	switch_btn.position = button.round()
	switch_btn.size = Vector2(SWITCH, SWITCH)
	_cut()


## The part of the painting that has the shape of its room: from the top, round the face.
func _cut() -> void:
	var part: AtlasTexture = _pic.texture as AtlasTexture
	if part == null or _pic.size.x < 50.0 or _pic.size.y < 50.0: return
	var whole: Vector2 = part.atlas.get_size()
	var side: Vector2 = _pic.size * minf(whole.x / _pic.size.x, whole.y / _pic.size.y)
	part.region = Rect2(Vector2(clampf(whole.x * float(FACE_X.get(_id, 0.5)) - side.x * 0.5, 0.0, whole.x - side.x), 0.0), side)
