class_name ChestShow
extends Control
## The opening of a chest in the Shop (owner, 2026-12-28): the page goes dark, the key turns, light creeps out under the lid and climbs through the ranks to the best
## one inside, the lid is thrown open, and the piece rises over the chest (x1) or all ten fly to their places, the best last (x10). An SSS has a dark beat before the lid
## goes and the black sun behind it. What is shown is already in the bag: this is only the picture. A tap jumps to the end, CONTINUE closes it.

signal closed

const KEY_IN: Vector2 = Vector2(0.2, 0.52)     # the key flies to the lock
const CLICK: float = 0.72
const CLIMB: float = 0.9
const STEP: float = 0.26                       # a rank
const DARK: float = 0.5                        # the beat before an SSS
const POWER: Array[float] = [0.45, 0.68, 0.92, 1.15, 1.35]   # the light by the best rank
const SPARKS: Array[int] = [60, 90, 140, 210, 300]
const COINS: Array[int] = [8, 14, 26, 44, 64]

var button: SlateButton

var _best: int = 0
var _open_at: float = 0.0
var _t: float = 0.0
var _kick: float = 0.0                         # a flash of the rays that dies away
var _climbed: int = -1
var _beats: Dictionary = {}                    # sounds and events that have happened
var _sky: ColorRect
var _mat: ShaderMaterial
var _back: HomeScenery
var _front: HomeScenery
var _box: ChestBox
var _key: Sprite2D
var _sparks: ChestSparks
var _prizes: ChestPrizes
var _from: Vector2                             # the chest's foot in the Shop, and here
var _foot: Vector2
var _px: float = 14.0


## `at`: where the Shop's picture of the chest lies on the screen.
func open_for(results: Array[Dictionary], picture: String, at: Rect2) -> void:
	name = "ChestShow"
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	var sorted: Array[Dictionary] = results.duplicate()
	sorted.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return RankStyle.gear_index(str(a["rank"])) < RankStyle.gear_index(str(b["rank"])))
	_best = RankStyle.gear_index(str((sorted.back() as Dictionary)["rank"]))
	_open_at = CLIMB + STEP * float(_best + 1) + 0.12 + (DARK if _best == 4 else 0.0)
	_sky = ColorRect.new()
	_sky.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_sky.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_mat = ShaderMaterial.new()
	_mat.shader = load("res://assets/shaders/chest_light.gdshader") as Shader
	_sky.material = _mat
	add_child(_sky)
	_back = HomeScenery.new()
	add_child(_back)
	_box = ChestBox.new(picture)
	add_child(_box)
	_front = HomeScenery.new()
	_front.front = true
	add_child(_front)
	_key = Sprite2D.new()
	_key.texture = UiKit.icon(str(UiKit.CURRENCY_ICONS["goldenKeys" if picture == "chest_gold" else "standardKeys"]))
	_key.scale = Vector2.ONE * 96.0 / float(maxi(1, _key.texture.get_width()))
	_key.visible = false
	add_child(_key)
	_sparks = ChestSparks.new()
	add_child(_sparks)
	_prizes = ChestPrizes.new(sorted)
	_prizes.came.connect(_on_came)
	add_child(_prizes)
	button = SlateButton.new().setup("CONTINUE", "", "play", 38)
	button.name = "ContinueBtn"
	button.visible = false
	button.pressed.connect(close)
	add_child(button)
	_px = at.size.x * 172.0 / 176.0 / _box.wide()   # the picture's own pixel there
	_from = Vector2(at.get_center().x, at.position.y + at.size.y * 0.95)
	_tint(0)
	resized.connect(_place)
	_place()
	UiTap.view(self)
	_step(0.0)


## Everything by the screen's size: the chest stays where the Shop had it as long as there is room over it and under it.
func _place() -> void:
	var w: float = size.x
	var h: float = size.y
	var tall: float = 46.0 * _px   # the open chest
	var need: float = 150.0 + _prizes.room()
	_foot = Vector2(w * 0.5, clampf(_from.y, minf(need + tall, h - 250.0), h - 250.0))
	_prizes.place(w, _foot.y - tall)
	button.size = Vector2(460.0, 112.0)
	button.position = Vector2((w - 460.0) * 0.5, minf(h - 136.0, _foot.y + 150.0)).round()
	_mat.set_shader_parameter("area", size)
	_mat.set_shader_parameter("spot", _prizes.spot)


func _dais_scale() -> float: return maxf(2.0, roundf(HomeDais.U * 1.75 * clampf(_px * _box.wide() / 450.0, 0.75, 1.1) / 1.5))   # as HomeDais.place


## The light takes the colour of a rank.
func _tint(rank: int) -> void:
	var col: Color = Color("ff5e3a") if rank >= 4 else RankStyle.gear_color(RankStyle.GEAR_ORDER[maxi(rank, 0)])   # the red one burns
	var hot: Color = Color("ffcf98") if rank >= 4 else col.lightened(0.55)
	var deep: Color = Color("6b1408") if rank >= 4 else col.darkened(0.68)
	_sparks.mid = col; _sparks.hot = hot; _sparks.deep = deep
	for p: Array in [["mid", col], ["hot", hot], ["deep", deep]]: _mat.set_shader_parameter(str(p[0]), p[1])


func _process(delta: float) -> void:
	_t += minf(delta, 0.05)
	_kick = maxf(0.0, _kick - delta * 1.5)
	_step(delta)


func _once(what: String, sound: String = "") -> bool:
	if _beats.has(what): return false
	_beats[what] = true
	if not sound.is_empty(): _sound(sound)
	return true


func _sound(key: String) -> void: get_tree().root.get_node("AudioManager").call("play_key", key)


func _step(delta: float) -> void:
	var since: float = _t - _open_at
	var climb: int = clampi(floori((_t - CLIMB) / STEP), -1, _best)
	if climb > _climbed and since < 0.0:
		_climbed = climb
		_tint(climb)
		_once("climb%d" % climb, "chest_climb%d" % (climb + 1))
	var dark: bool = _best == 4 and since < 0.0 and since > -DARK
	# the chest: it slides to its place, shakes harder with every rank and stands still in the dark
	var at: Vector2 = _from.lerp(_foot, smoothstep(0.0, 0.3, _t))
	var rock: float = 0.0
	if _climbed >= 0 and since < 0.0 and not dark:
		var in_step: float = fposmod(_t - CLIMB, STEP) / STEP
		rock = (1.0 - in_step) * float(1 + _climbed) * 0.35
	var shake := Vector2(signf(sin(_t * 71.0)) * roundf(rock), 0.0) * _px
	if since >= 0.0 and since < 0.22 and _best >= 2: shake = Vector2(0.0, signf(sin(_t * 90.0))) * _px * (0.5 if _best < 4 else 1.0)
	_box.position = (at + shake).round()
	_box.scale = Vector2.ONE * _px
	for s: HomeScenery in [_back, _front]: s.place(at - Vector2(0.0, 2.6 * _px), 1.75 * clampf(_px * _box.wide() / 450.0, 0.75, 1.1), [] as Array[Vector2])
	_box.lift = 0.0 if dark or since >= 0.0 else clampf(float(_climbed + 1) * 0.55, 0.0, 2.6)
	_box.pose(0.0 if since < 0.0 else (0.5 if since < 0.05 else 1.0))
	var tone: Color = _sparks.mid
	var charge: float = 0.0 if _climbed < 0 or since >= 0.0 else (0.45 + 0.13 * float(_climbed) + 0.1 * sin(_t * 23.0))
	if dark: charge *= clampf(1.0 - (since + DARK) / 0.18, 0.0, 1.0)
	_box.glow(tone, charge if since < 0.0 else 1.0)
	_back.modulate = Color.WHITE.lerp(tone.lightened(0.3), 0.5 * (charge if since < 0.0 else 0.7)) * (1.0 + (0.0 if since < 0.0 else 0.25 + 0.5 * _kick))
	_step_key()
	if dark:
		_once("dark", "chest_dark")
		if since < -0.12: _sparks.drawn_in(_box.mouth())
	if since >= 0.0: _step_open(since, delta)
	_mat.set_shader_parameter("clock", _t)
	_mat.set_shader_parameter("night", smoothstep(0.0, 0.25, _t) * (0.985 if dark else 0.93))
	_mat.set_shader_parameter("mouth", _box.mouth())
	_mat.set_shader_parameter("column", charge if since < 0.0 else 0.0)


func _step_key() -> void:
	_key.visible = _t > KEY_IN.x and _t < CLICK + 0.1
	if not _key.visible: return
	var k: float = clampf((_t - KEY_IN.x) / (KEY_IN.y - KEY_IN.x), 0.0, 1.0)
	_key.position = Vector2(size.x * 0.5, size.y + 60.0).lerp(_box.lock() + Vector2(0.0, 26.0), 1.0 - pow(1.0 - k, 3.0)).round()
	var full: float = absf(_key.scale.y)
	_key.scale.x = full * (1.0 if _t < CLICK - 0.14 else maxf(0.25, 1.0 - (_t - CLICK + 0.14) / 0.14))   # it turns in the lock
	if k >= 1.0: _once("key", "chest_key")


func _step_open(since: float, delta: float) -> void:
	if _once("open", "chest_open_great" if _best >= 3 else "chest_open"):
		_tint(_best)
		_kick = 1.0
		var top: Vector2 = HomeDais.TOP * _dais_scale()
		_sparks.ground = Rect2(_foot - Vector2(0.0, 2.6 * _px) - top, top * 2.0)
		_sparks.burst(_box.mouth(), SPARKS[_best], 1050.0 + 210.0 * float(_best))
		_sparks.pour(_box.mouth(), COINS[_best], 1150.0 + 110.0 * float(_best))
	for i: int in range(3 + _best):
		if randf() < delta * (3.0 + float(_best)): _sparks.ember(_box.mouth())
	if randf() < delta * (3.0 + 3.0 * float(_best)): _sparks.star_round(_box.mouth() - Vector2(0.0, 170.0), 60.0, 330.0)
	var rest: float = 0.42
	var run: float = since / 0.75   # the wave the lid throws out
	_mat.set_shader_parameter("wave_at", run * 1500.0)
	_mat.set_shader_parameter("wave_on", clampf(1.0 - run, 0.0, 1.0) * (0.5 + 0.14 * float(_best)))
	_mat.set_shader_parameter("rays", smoothstep(0.0, 0.07, since) * POWER[_best] * (rest + (1.0 - rest) * clampf(_kick * 1.3, 0.0, 1.0)))
	_prizes.step(since, _box.mouth(), _sparks)
	var piece: float = _prizes.best_at()
	if since > piece + 0.2 and randf() < delta * (2.0 + 2.5 * float(_best)): _sparks.star_round(_prizes.spot, 110.0, 270.0)
	if _best >= 3:
		var on: float = smoothstep(piece, piece + 0.22, since)
		_mat.set_shader_parameter("sun", on * ((156.0 if _prizes.is_ten() else 205.0) if _best == 4 else (112.0 if _prizes.is_ten() else 150.0)) * (1.0 + 0.012 * sin(_t * 2.4)))
		_mat.set_shader_parameter("gilt", 1.0 if _best == 3 else 0.0)
		_mat.set_shader_parameter("flare", on * (0.74 + 0.4 * _kick))
	else:
		_mat.set_shader_parameter("halo", smoothstep(piece, piece + 0.4, since) * (0.25 + 0.17 * float(_best)))
	button.visible = since >= _prizes.ends


## A piece has arrived; a great one sets the light off again.
func _on_came(great: bool, at: Vector2) -> void:
	_sound("chest_land_great" if great else "chest_land")
	if great and _prizes.is_ten():
		_kick = 1.0
		_sparks.burst(at, 60, 700.0)
		_sparks.pour(_box.mouth(), 18, 1250.0)
		for i: int in 5: _sparks.star_round(at, 40.0, 150.0)


## Everything has come: what a tap jumps to.
func skip() -> void:
	if is_done(): return
	var opened: bool = _beats.has("open")
	for w: String in ["key", "dark"]: _beats[w] = true
	_prizes.finish()
	_t = _open_at + _prizes.ends
	_sparks.clear()
	_step(0.0)
	if not opened: _kick = 0.6
	UiTap.turn()   # the tap that skipped does not press CONTINUE too


func is_done() -> bool: return _t >= _open_at + _prizes.ends


func _gui_input(ev: InputEvent) -> void:
	var tap: InputEventMouseButton = ev as InputEventMouseButton
	if tap != null and tap.pressed and tap.button_index == MOUSE_BUTTON_LEFT: skip()


## The pieces where they lie now, for Harvest.
func things() -> Array[Dictionary]: return _prizes.things()


func close() -> void:
	if is_queued_for_deletion(): return
	skip()
	closed.emit()
	queue_free()


func _notification(what: int) -> void:
	if what != NOTIFICATION_WM_GO_BACK_REQUEST or not is_inside_tree() or is_queued_for_deletion(): return   # the phone's Back
	if is_done(): close()
	else: skip()
