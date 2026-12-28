class_name ArchiveDrill
extends ArchivePage
## PRACTICE with one enemy, on one paper: the enemy, then a line for every attack with a mark for each of its hits. A tap on a line trains that attack, the button
## under the paper all of them; the fight starts at once (PracticeCoach).

const ROW_MIN: float = 100.0
const ROW_MAX: float = 132.0
const WIN_MIN: float = 440.0

var _enemy: String = ""
var _sheet: Control
var _paper: NinePatchRect
var _stage: ArchiveStage
var _hint: Label
var _rows: Array[Button] = []


func open_for(enemy_id: String) -> void:
	_enemy = enemy_id
	var enemy: Dictionary = ArchiveBook.unit("MONSTERS", enemy_id)
	_build_page(Loc.up(str(enemy.get("name", ""))), ArchivePaper.WOOD, Color(0.95, 0.95, 0.95))
	UiKit.fit_font(title_lbl, 600.0, UiTokens.FS_TITLE, 30)
	_sheet = Control.new()
	_sheet.name = "Sheet"
	_sheet.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_sheet.mouse_filter = Control.MOUSE_FILTER_IGNORE
	body.add_child(_sheet)
	_paper = ArchivePaper.make()
	_sheet.add_child(_paper)
	_stage = ArchiveStage.new()
	_sheet.add_child(_stage)
	_stage.show_unit("MONSTERS", enemy_id)
	_hint = ArchivePaper.ink(_sheet, "It never stops, and you cannot die.", 28, Rect2(0.0, 0.0, 900.0, 44.0))
	var seen: Array[String] = []
	for a: Dictionary in PracticeCoach.trainable(enemy):
		var n: String = str(a.get("name", ""))
		if seen.has(n): continue
		seen.append(n)
		_rows.append(_row(n, a.get("hits", []) as Array, seen.size()))
	var all: SlateButton = _button("ALL ATTACKS", "play", 124.0, "swords")
	all.name = "AllBtn"
	all.label.add_theme_font_override("font", UiTokens.title_font())
	all.label.add_theme_font_size_override("font_size", 50)
	all.pressed.connect(start.bind(enemy_id, ""))
	body.add_child(all)
	_sheet.resized.connect(_place)
	_place()


func _row(attack: String, hits: Array, n: int) -> Button:
	var b: Button = ScenePage.tap("Attack%d" % n, "a line of the paper: trains this attack", start.bind(_enemy, attack))
	_sheet.add_child(b)
	UiPress.ground(b)
	var words: Label = ArchivePaper.ink(b, attack, 42, Rect2(6.0, 0.0, 520.0, ROW_MIN), ArchivePaper.INK, true, false)
	words.name = "Words"
	var marks := HitMarks.new(hits)
	marks.name = "Marks"
	b.add_child(marks)
	var go := TextureRect.new()
	go.name = "Go"
	go.texture = UiKit.chevron(1)
	UiKit.crisp(go)
	go.modulate = ArchivePaper.RED
	go.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	go.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	go.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(go)
	ArchivePaper.rule(b, Rect2(0.0, ROW_MIN - 4.0, 900.0, 4.0))
	return b


func _place() -> void:
	var w: float = _sheet.size.x
	if w < 300.0: return
	var n: float = maxf(1.0, float(_rows.size()))
	var rest: float = _sheet.size.y - 48.0 - 60.0 - 52.0   # the edges of the paper, the line under the window
	var row_h: float = clampf((rest - 640.0) / n, ROW_MIN, ROW_MAX)
	var win: float = clampf(rest - row_h * n, WIN_MIN, 900.0)
	ArchivePaper.fit(_paper, Rect2(0.0, 0.0, w, 48.0 + win + 60.0 + row_h * n + 52.0))
	_stage.position = Vector2(48.0, 48.0); _stage.size = Vector2(w - 100.0, win)
	_hint.position = Vector2(60.0, 48.0 + win + 8.0); _hint.size.x = w - 120.0
	for i: int in range(_rows.size()):
		var b: Button = _rows[i]
		b.position = Vector2(56.0, 48.0 + win + 60.0 + row_h * float(i)); b.size = Vector2(w - 116.0, row_h)
		var marks: Control = b.get_node("Marks") as Control
		marks.size = marks.custom_minimum_size
		marks.position = Vector2(b.size.x - 70.0 - marks.size.x, (row_h - marks.size.y) * 0.5)
		(b.get_node("Words") as Label).size.y = row_h
		var go: Control = b.get_node("Go") as Control
		go.position = Vector2(b.size.x - 48.0, (row_h - 40.0) * 0.5); go.size = Vector2(40.0, 40.0)
		var line: Control = b.get_child(b.get_child_count() - 1) as Control
		line.position.y = row_h - 4.0; line.size.x = b.size.x; line.visible = i < _rows.size() - 1


func start(enemy_id: String, attack: String) -> void:
	get_tree().root.get_node("ExpeditionManager").call("start_practice", PracticeCoach.node(enemy_id, attack))
	get_tree().root.get_node("UiRouter").call("go", "res://scenes/battle/BattleScene.tscn")
