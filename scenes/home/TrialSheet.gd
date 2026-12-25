class_name TrialSheet
extends ScenePage
## The Trial Tower (TrialRun), opened from its Modes poster: this week's ten floors as the tiers of a tower, the first at its foot. A tier shows its foe (a black shape
## until it is reached) and its rules; the next one stands out as a balcony with the rules in words, what it pays and FIGHT, a beaten one can be played again.
## A tap on a tier tells it in full. Without tries left the balcony offers one more for an ad.

signal started(floor_num: int)

const LOW: float = 132.0    # a tier's height, at least and at most
const HIGH: float = 172.0
const NEXT_MORE: float = 116.0

var tiers: Array[Button] = []
var _roof: TextureRect
var _ad: Button


func open() -> void:
	_shell("TRIAL TOWER", "res://assets/sprites/backgrounds/bg_ch4_sky.png", Color(0.62, 0.62, 0.72))
	_roof = art("ROOF")
	page.add_child(_roof)
	refresh()
	var bus: Node = get_tree().root.get_node_or_null("EventBus")
	if bus != null: bus.connect("ad_reward_granted", _on_ad)


func refresh() -> void:
	set_marks([["heart", str(maxi(0, TrialRun.tries_left()))], ["hourglass", TrialRun.reset_text()]])
	for t: Button in tiers: t.free()
	tiers.clear()
	_ad = null
	for f: int in range(TrialRun.floors(), 0, -1):
		var t: Button = tap("Floor_%d" % f, "a tier of the tower: a tap tells it in full (its FIGHT / REPLAY is the role button)", _tell.bind(f))
		page.add_child(t)
		tiers.append(t)
	_arrange()


func _lay(s: Vector2) -> void:
	if tiers.is_empty(): return
	var open_one: bool = TrialRun.next_floor() <= TrialRun.floors()
	var room: float = s.y - TOP - (NEXT_MORE if open_one else 0.0)
	var h: float = floorf(clampf((room - 190.0) / float(tiers.size()), LOW, HIGH) / PX) * PX
	var top: float = s.y - h * float(tiers.size()) - (NEXT_MORE if open_one else 0.0)
	_roof.position = Vector2(roundf((s.x - _roof.size.x) * 0.5), top - _roof.size.y + 8.0)
	var y: float = top
	for i: int in tiers.size():
		var f: int = TrialRun.floors() - i
		var next: bool = f == TrialRun.next_floor()
		var w: float = 560.0 + 44.0 * float(i)
		if next: w = maxf(w, 940.0)
		w = floorf(minf(w, s.x - 24.0) / 8.0) * 8.0
		var tall: float = h + (NEXT_MORE if next else 0.0)
		tiers[i].position = Vector2(roundf((s.x - w) * 0.5), y)
		tiers[i].size = Vector2(w, tall)
		_fill(tiers[i], f, next)
		y += tall


func _fill(t: Button, f: int, next: bool) -> void:
	clear(t)
	var s: Vector2 = t.size
	var past: bool = TrialRun.is_cleared(f)
	var d: Dictionary = TrialRun.floor_def(f)
	var stone := NinePatchRect.new()
	stone.texture = load(SHEET) as Texture2D
	stone.region_rect = CELLS["TIER"]
	stone.patch_margin_left = 12; stone.patch_margin_right = 12; stone.patch_margin_top = 8; stone.patch_margin_bottom = 8
	stone.axis_stretch_horizontal = NinePatchRect.AXIS_STRETCH_MODE_TILE; stone.axis_stretch_vertical = NinePatchRect.AXIS_STRETCH_MODE_TILE
	stone.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	stone.mouse_filter = Control.MOUSE_FILTER_IGNORE
	stone.scale = Vector2(PX, PX)
	stone.modulate = Color(1.25, 1.12, 0.92) if next else (Color(0.86, 0.80, 0.72) if past else Color(0.62, 0.64, 0.72))
	put(t, stone, Rect2(Vector2.ZERO, s / PX))
	var in_y: float = 30.0
	var tall: float = s.y - in_y - 10.0
	line(t, str(f), 60 if next else 48, UiKit.CREAM if next else (UiKit.GOLD if past else Color("9aa0ae")), Rect2(20.0, in_y, 78.0, tall))
	var hole := Panel.new()   # the window its foe looks out of
	hole.add_theme_stylebox_override("panel", _window(next, past))
	hole.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var wide: float = minf(tall, 210.0) * (1.0 if next else 1.16)
	put(t, hole, Rect2(104.0, in_y, wide, tall))
	var who: TextureRect = foe(str(d["enemyId"]), next or past)
	put(hole, who, Rect2(8.0, 6.0, wide - 16.0, tall - 12.0))
	if past: who.modulate = Color(0.5, 0.5, 0.56)
	if str(d["role"]) != "NORMAL": pic(t, "skull", 46.0, Vector2(100.0, in_y - 6.0))
	var x: float = 104.0 + wide + 24.0
	if next: _balcony(t, f, d, x, in_y, tall)
	else:
		var side: float = minf(68.0, tall - 12.0)
		var n: int = 0
		for r: Variant in d["rules"] as Array:
			pic(t, str((r as Dictionary).get("icon", "skull")), side, Vector2(x + (side + 16.0) * float(n), in_y + (tall - side) * 0.5), Color.WHITE if past else Color(0.72, 0.72, 0.78))
			n += 1
		if past: go(t, "TrialReplay_%d" % f, "REPLAY", "secondary", Rect2(s.x - 212.0, in_y + (tall - 80.0) * 0.5, 180.0, 80.0), 26, func() -> void: started.emit(f)).disabled = not TrialRun.can_start(f)
		else: pic(t, "lock", 52.0, Vector2(s.x - 88.0, in_y + (tall - 52.0) * 0.5), Color(0.85, 0.85, 0.9))


## The next floor: its rules in words, what it pays (or the ad for one more try) and FIGHT.
func _balcony(t: Button, f: int, d: Dictionary, x: float, y: float, tall: float) -> void:
	var fight_w: float = 240.0
	var rules: Array = d["rules"] as Array
	var words: float = t.size.x - x - fight_w - 52.0
	var step: float = minf(64.0, (tall - 74.0) / float(maxi(1, rules.size())))
	for i: int in rules.size():
		var r: Dictionary = rules[i] as Dictionary
		var at: float = y + step * float(i) + (tall - 74.0 - step * float(rules.size())) * 0.5
		pic(t, str(r.get("icon", "skull")), 54.0, Vector2(x, at + (step - 54.0) * 0.5))
		line(t, str(r.get("name", "")), 32, UiKit.CREAM, Rect2(x + 66.0, at, words - 66.0, step), false)
	var broke: bool = TrialRun.tries_left() <= 0
	pay_row(t, TrialRun.reward(f), 26, Rect2(x, y + tall - 68.0, t.size.x - x - 30.0, 64.0)).alignment = BoxContainer.ALIGNMENT_BEGIN
	var b: Button = go(t, "TrialFight_%d" % f, "FIGHT", "primary", Rect2(t.size.x - fight_w - 32.0, y + 8.0, fight_w, 116.0), 44, func() -> void: started.emit(f))
	b.disabled = not TrialRun.can_start(f)
	if not broke or not TrialRun.ad_available(): return
	b.visible = false
	var ad: SlateButton = SlateButton.new().setup("+1", "ad", "reward", 44)
	ad.name = "TrialAdBtn"
	ad.pressed.connect(func() -> void:
		var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
		if mon != null: mon.call("show_rewarded_ad", "trial_retry")
		else: _on_ad("trial_retry"))
	put(t, ad, Rect2(b.position, b.size))
	_ad = ad


static func _window(next: bool, past: bool) -> StyleBoxFlat:
	var w := StyleBoxFlat.new()
	w.bg_color = Color("3a2a1a") if next else (Color("1c1a1c") if past else Color("353c4c"))
	w.border_color = Color("e0b450") if next else Color("0b0d12")
	w.set_border_width_all(4)
	return w


func _tell(f: int) -> void:
	var d: Dictionary = TrialRun.floor_def(f)
	var role: String = str(d["role"])
	var known: bool = f <= TrialRun.next_floor()
	var lines: Array = []
	if known: lines.append(["", "", Loc.t("Enemy: %s") % Loc.t(str((get_tree().root.get_node("DataManager").call("get_enemy", str(d["enemyId"])) as Dictionary).get("name", "")))])
	for v: Variant in d["rules"] as Array: lines.append([(v as Dictionary).get("icon", "skull"), (v as Dictionary).get("name", ""), (v as Dictionary).get("desc", "")])
	var paid: bool = TrialRun.is_claimed(f)
	var again: int = roundi(float(TrialRun.reward(f).get("gold", 0)) * float(TrialRun.cfg().get("replayGoldPct", 0.2)))
	tell(Loc.t("FLOOR %d%s") % [f, "" if role == "NORMAL" else "  •  " + Loc.t(role)], TrialOverlay.STEEL.lightened(0.2), lines, {"gold": again} if paid else TrialRun.reward(f),
		"Replay: a loss still costs a try." if paid else "First clear of the week. A win gives the try back.")


func _on_ad(placement_id: String) -> void:
	if placement_id != "trial_retry" or not is_inside_tree(): return
	TrialRun.add_ad_retry()
	refresh.call_deferred()   # the button that led here goes with the old tiers
