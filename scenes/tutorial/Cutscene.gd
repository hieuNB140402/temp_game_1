class_name Cutscene
extends Control
## A cutscene of data/cutscenes.json played by the game's own fighters (CutsceneStage). It is a row of beats, each with its line (`say`) and its cues at
## their second; a tap goes to the end of the beat at once; what SKIP does is for the one who shows it (Story: hold, end). `finished(skipped)` comes when it is dark again.

signal finished(skipped: bool)
signal skip_pressed
signal titled                   # a cue `title`: the name of the game (Ending)

const BAR: float = 0.055        # the black above and below, of the height
const FADE: float = 0.45
const VOICE: String = "res://assets/audio/voice/vo_%s_%d.wav"
const VOICE_AT: float = 0.35    # the words stand there a moment before they are read

var stage: CutsceneStage
var line: TutorialLine
var skip_btn: SlateButton
var beat: int = -1
var _beats: Array = []
var _t: float = 0.0
var _next: int = 0
var _moves: Dictionary = {}     # number -> [from, to, begun, secs]
var _clock: float = 0.0
var _cover: ColorRect
var _bars: Array[ColorRect] = []
var _load: AssetLoad
var _scene: Dictionary = {}
var _end: float = -1.0
var _skipped: bool = false
var _rest: float = 0.0          # a double tap is one tap
var _voice: AudioStreamPlayer    # the narrator; English in both languages (the owner), the captions follow the language
var _read: bool = false
var _id: String = ""
static var _all: Dictionary = {}


static func scenes() -> Dictionary:
	if _all.is_empty(): _all = (JSON.parse_string(FileAccess.get_file_as_string("res://data/cutscenes.json")) as Dictionary)["scenes"] as Dictionary
	return _all


func open(id: String) -> Cutscene:
	name = "Cutscene"
	_id = id
	_scene = scenes()[id] as Dictionary
	_beats = _scene["beats"] as Array
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	var sheets: Array[String] = []
	var places: Array[String] = []
	if _scene.has("morning"): sheets.append(CutsceneStage.DAY_SUN)
	for b: Variant in _beats:
		for c: Variant in (b as Dictionary)["cues"] as Array:
			if (c as Dictionary).has("place"): places.append(BattleBackdrop.DIR + str((c as Dictionary)["place"]) + ".png")
			if (c as Dictionary).has("fx"): sheets.append("res://assets/sprites/vfx/" + str((c as Dictionary)["fx"]))
	FxFlip.warm(sheets)
	_load = AssetLoad.new(AssetLoad.run)
	var files: Array[String] = [BattleBackdrop.DIR + str(_scene["place"]) + ".png", "res://assets/sprites/vfx/sky/sun.png"]
	if _scene.has("gate"): files.append(CutsceneGate.ART)
	if _scene.has("moon"): files.append(CutsceneStage.PROPS % "day_moon")
	for d: Variant in _scene.get("props", []) as Array: files.append(CutsceneStage.PROPS % str((d as Dictionary)["name"]))
	for m: Variant in _scene.get("men", []) as Array:
		for f: String in AssetLoad.unit(str((m as Dictionary)["unit"])):
			if not files.has(f): files.append(f)
	files.append_array(places)
	_load.add(files)
	return self


func _ready() -> void:
	_cover = _black()
	for i: int in range(2): _bars.append(_black())
	line = TutorialLine.new()
	add_child(line)
	skip_btn = SlateButton.new().setup("SKIP", "", "slate", 28)
	skip_btn.pressed.connect(skip_pressed.emit)
	add_child(skip_btn)
	_voice = AudioStreamPlayer.new()
	add_child(_voice)
	resized.connect(_lay)
	_lay()


func _black() -> ColorRect:
	var r := ColorRect.new()
	r.color = Color("050408")
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(r)
	return r


func _lay() -> void:
	_cover.size = size
	var safe: float = float((load("res://scenes/ui/ResponsiveLayout.gd").call("get_safe_insets", self) as Dictionary).get("top", 0.0))
	var h: float = size.y * BAR + safe
	_bars[0].size = Vector2(size.x, h)
	_bars[1].size = Vector2(size.x, size.y * BAR); _bars[1].position = Vector2(0.0, size.y - size.y * BAR)
	skip_btn.size = Vector2(190.0, 84.0)
	skip_btn.position = Vector2(size.x - 190.0 - 22.0, safe + 14.0)


func _process(delta: float) -> void:
	if stage == null:
		if _load.step() and FxFlip.left() == 0: _begin()
		return
	_rest = maxf(0.0, _rest - delta)
	_clock += delta; _t += delta
	for k: String in _moves.keys():
		var m: Array = _moves[k]
		var u: float = clampf((_clock - float(m[2])) / maxf(0.001, float(m[3])), 0.0, 1.0)
		stage.num[k] = lerpf(float(m[0]), float(m[1]), u if k.ends_with(".x") else smoothstep(0.0, 1.0, u))
		if u >= 1.0: _moves.erase(k)
	line.step(delta)
	if _end >= 0.0:
		_end += delta
		_cover.color.a = clampf(_end / FADE, 0.0, 1.0)
		if _end >= FADE + 0.05: set_process(false); finished.emit(_skipped)
		return
	_cover.color.a = move_toward(_cover.color.a, 0.0, delta / 0.6)
	if beat < 0: _to(0); return
	var b: Dictionary = _beats[beat] as Dictionary
	var cues: Array = b["cues"] as Array
	while _next < cues.size() and float((cues[_next] as Dictionary).get("t", 0.0)) <= _t:
		_cue(cues[_next] as Dictionary, false); _next += 1
	if not _read and _t >= VOICE_AT: _read = true; _tell(VOICE % [_id, beat + 1])
	if _t >= float(b["secs"]): _on()


func _audio() -> Node: return get_tree().root.get_node("AudioManager")


func _tell(path: String) -> void:
	if bool(_audio().get("muted")) or not ResourceLoader.exists(path): return
	_voice.stream = load(path) as AudioStream
	_voice.volume_db = linear_to_db(maxf(0.0001, float(_audio().get("sfx_volume"))))
	_voice.play()


func _quiet() -> void:
	create_tween().tween_property(_voice, "volume_db", -60.0, FADE)
	(_audio().get("music") as MusicPlayer).duck(false)


func _begin() -> void:
	stage = CutsceneStage.new()
	add_child(stage); move_child(stage, 0)
	stage.setup(_scene)
	(_audio().get("music") as MusicPlayer).duck(true)


func _to(i: int) -> void:
	beat = i; _t = 0.0; _next = 0; _read = false
	_voice.stop()
	var txt: String = str((_beats[i] as Dictionary).get("say", ""))
	line.say(txt, maxf(size.y * float((_beats[i] as Dictionary).get("words", 0.72)), minf(stage.ground() + 60.0, size.y * 0.8)), size.x)


func _on() -> void:
	if beat + 1 < _beats.size(): _to(beat + 1)
	else: _end = 0.0; _quiet(); line.say("", 0.0, size.x)


func _cue(c: Dictionary, now: bool) -> void:
	if c.has("set"):
		var k: String = str(c["set"])
		if now or not c.has("in"): _moves.erase(k); stage.num[k] = float(c["to"])
		else: _moves[k] = [float(stage.num[k]), float(c["to"]), _clock, float(c["in"])]
	if c.has("clip"): stage.clip(str(c["who"]), str(c["clip"]), float(c.get("speed", 1.0)), float(c.get("stay", -1.0)), now)
	if c.has("fx"): stage.sheet(c, now)
	if c.has("go"): stage.go(str(c["go"]), now)
	if c.has("on"): stage.on(str(c["on"]))
	if c.has("place"): stage.place(str(c["place"]))
	if c.has("title"): titled.emit()
	if now: return
	if c.has("shake"): stage.shake(float((c["shake"] as Array)[0]), float((c["shake"] as Array)[1]))
	if c.has("bolt"): stage.bolt(c["bolt"], float(c.get("size", 1.0)), float(c.get("secs", 0.5)))
	if c.has("sound"): _audio().call("play_key", str(c["sound"]), 0.0, float(c.get("db", 0.0)))


## A tap: what this beat still had to do is done, the next one begins.
func hurry() -> void:
	if stage == null or beat < 0 or _end >= 0.0 or _rest > 0.0: return
	_rest = 0.3
	for k: String in _moves: stage.num[k] = float((_moves[k] as Array)[1])
	_moves.clear()
	var cues: Array = (_beats[beat] as Dictionary)["cues"] as Array
	while _next < cues.size(): _cue(cues[_next] as Dictionary, true); _next += 1
	_on()


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and (e as InputEventMouseButton).pressed: hurry(); accept_event()


## It stands still while a question is open.
func hold(on: bool) -> void:
	set_process(not on)
	_voice.stream_paused = on
	if stage != null: stage.process_mode = Node.PROCESS_MODE_DISABLED if on else Node.PROCESS_MODE_INHERIT


func end(skipped: bool) -> void:
	hold(false)
	if _end >= 0.0: return
	_skipped = skipped; _end = 0.0; _quiet()
	line.say("", 0.0, size.x)
