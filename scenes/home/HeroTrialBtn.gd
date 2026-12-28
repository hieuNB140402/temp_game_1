class_name HeroTrialBtn
extends Button
## Home, under DAILY: the face of a hero the player does not own and the sign of an ad. While he is on trial an hourglass and the time that is left. A tap
## opens HeroTrialBoard. It hides itself when there is nothing to offer (HeroTrial.shown), and says `changed` when the hero of Home may be another one.

signal changed

const BOX: Vector2 = Vector2(186.0, 200.0)   # as wide as DAILY
const FACE: float = 132.0

var word: Label
var _face: TextureRect
var _ad: TextureRect
var _glass: TextureRect
var _timed: bool = false


func _init() -> void:
	name = "HeroTrialBtn"
	focus_mode = Control.FOCUS_NONE
	visible = false
	size = BOX
	ButtonKit.set_faces(self, "slate")
	_face = TextureRect.new()
	_face.name = "Face"
	_face.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_face.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_face.position = Vector2((BOX.x - FACE) * 0.5, 18.0); _face.size = Vector2(FACE, FACE)
	add_child(_face)
	_ad = _sign("ad")
	_glass = _sign("hourglass")
	word = ArchiveArt.text("", 21, UiKit.CREAM)
	word.name = "Word"
	word.position = Vector2(12.0, BOX.y - 50.0); word.size = Vector2(BOX.x - 24.0, 34.0)
	add_child(word)
	pressed.connect(_open)
	var beat := Timer.new()
	beat.wait_time = 0.5
	beat.autostart = true
	beat.timeout.connect(_beat)
	add_child(beat)


func _sign(icon: String) -> TextureRect:
	var t: TextureRect = UiKit.icon_rect(icon, 58)
	t.position = Vector2(BOX.x - 78.0, 96.0); t.size = Vector2(58.0, 58.0)
	add_child(t)
	return t


func refresh() -> void:
	visible = HeroTrial.shown()
	if not visible: return
	var on: Dictionary = HeroTrial.running()
	_timed = not on.is_empty()
	_face.texture = load(SkillTreeArt.AVATAR % str((on if _timed else HeroTrial.offers()[0])["id"])) as Texture2D
	_ad.visible = not _timed; _glass.visible = _timed
	word.text = Torches.clock_text(HeroTrial.left()) if _timed else "FREE TRIAL"
	word.add_theme_color_override("font_color", UiKit.GOLD if _timed else UiKit.CREAM)
	UiKit.fit_font(word, word.size.x, 28 if _timed else 21, 15)


## The time runs down; at its end Home goes back to a hero of the player's own at once.
func _beat() -> void:
	if not _timed or not is_visible_in_tree(): return
	if HeroTrial.running().is_empty():
		_timed = false
		get_tree().root.get_node("SaveManager").call("expire_hero_trial")
		changed.emit()
		return
	word.text = Torches.clock_text(HeroTrial.left())


func _open() -> void:
	var host: Node = GearInfo.popup_host(self)
	var b: HeroTrialBoard = host.get_node_or_null("HeroTrialBoard") as HeroTrialBoard
	if b == null:
		b = HeroTrialBoard.new()
		host.add_child(b)
		b.changed.connect(changed.emit)
	host.move_child(b, -1)
	b.open()
