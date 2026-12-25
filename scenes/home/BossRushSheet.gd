class_name BossRushSheet
extends ScenePage
## Boss Rush (BossRushRun), opened from its Modes poster: the bosses of the run stand on the wall, under them hang four war banners, one for each variant, with its
## record. A tap takes a banner down a little: under it stand its rule, what it pays (with the first clear's extra) and CHALLENGE. A shut one shows a lock.

signal started(variant: String)

const BANNER := Vector2(240.0, 600.0)
const FOOT: float = 420.0   # the rule, the pay and the button under the banners

var picked: String = ""
var banners: Dictionary = {}   # variant -> Button
var _foes: Array[TextureRect] = []
var _foot: Control


func open() -> void:
	_shell("BOSS RUSH", "res://assets/sprites/backgrounds/bg_ch5_sky.png", Color(0.72, 0.68, 0.7))
	var ids: Array[String] = BossRushRun.roster()
	for i: int in ids.size():
		var t: TextureRect = foe(ids[i])
		t.modulate = Color.WHITE if i == ids.size() - 1 else Color(0.78, 0.74, 0.76)
		_foes.append(t)
	for t: TextureRect in _foes: page.add_child(t)
	_foot = Control.new()
	_foot.name = "Foot"
	_foot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	page.add_child(_foot)
	picked = _first()
	refresh()


## The banner in hand when the page opens: the first that still pays, or the first of all.
static func _first() -> String:
	for v: Dictionary in BossRushRun.variants():
		if BossRushRun.can_start(str(v["id"])) and not BossRushRun.is_claimed(str(v["id"])): return str(v["id"])
	return str(BossRushRun.variants()[0]["id"])


func refresh() -> void:
	set_marks([["st_fear", "%d/%d" % [BossRushRun.claimed_count(), BossRushRun.variants().size()]], ["hourglass", BossRushRun.reset_text()]])
	for b: Variant in banners.values(): (b as Node).free()
	banners.clear()
	for v: Dictionary in BossRushRun.variants():
		var b: Button = _banner(v)
		page.add_child(b)
		banners[str(v["id"])] = b
	_arrange()


func pick(id: String) -> void:
	picked = id
	_arrange()


func _lay(s: Vector2) -> void:
	if banners.is_empty(): return
	var foot_y: float = s.y - FOOT
	var hang: float = foot_y - BANNER.y - 26.0
	var gap: float = minf(20.0, (s.x - 40.0 - BANNER.x * 4.0) / 3.0)
	var x: float = (s.x - BANNER.x * 4.0 - gap * 3.0) * 0.5
	for id: String in banners:
		var b: Button = banners[id]
		b.position = Vector2(roundf(x), hang + (22.0 if id == picked else -22.0))
		tone(b, Color.WHITE if id == picked else Color(0.58, 0.56, 0.6))
		x += BANNER.x + gap
	var tall: float = hang + 40.0 - TOP   # the bosses fill what is over the banners, the last of them in the middle
	var n: int = _foes.size()
	for i: int in n:
		var last: bool = i == n - 1
		var h: float = tall if last else tall * 0.86
		var w: float = minf(h * 1.25, s.x * (0.62 if last else 0.5))
		var at: float = 0.5 if last else (0.17 if i % 2 == 0 else 0.83)
		_foes[i].size = Vector2(w, h)
		_foes[i].position = Vector2(s.x * at - w * 0.5, TOP + tall - h)
		_foes[i].flip_h = not last and i % 2 == 0
	_foot.position = Vector2(0.0, foot_y); _foot.size = Vector2(s.x, FOOT)
	_fill_foot()


func _banner(v: Dictionary) -> Button:
	var id: String = str(v["id"])
	var col: Color = Color(str(v.get("color", "#ffffff")))
	var open_: bool = BossRushRun.is_unlocked(id)
	var b: Button = tap("Rush_%s" % id, "a war banner: a tap takes the variant", pick.bind(id))
	b.size = BANNER
	var cloth: TextureRect = art("BANNER")
	cloth.modulate = (col * Color(0.62, 0.52, 0.52)).lerp(Color("5a1f1c"), 0.35) * Color(1.5, 1.5, 1.5) if open_ else Color(0.5, 0.5, 0.55)
	b.add_child(cloth)
	pic(b, str(v.get("icon", "swords")), 116.0, Vector2(62.0, 74.0), Color.WHITE if open_ else Color(0.5, 0.5, 0.55))
	line(b, str(v.get("name", "")), 42, UiKit.CREAM if open_ else Color("9a98a2"), Rect2(38.0, 204.0, 164.0, 60.0), true, 22)
	var best: int = BossRushRun.best_hits(id)
	if not open_: pic(b, "lock", 84.0, Vector2(78.0, 290.0))
	elif BossRushRun.is_claimed(id): pic(b, "check", 96.0, Vector2(72.0, 276.0))
	if best >= 0:
		var m: Control = ModeTile.mark("st_astral_might" if BossRushRun.is_flawless(id) else "heart", str(best), 56.0)
		b.add_child(m)
		m.position = Vector2(66.0, 392.0)
	return b


func _fill_foot() -> void:
	clear(_foot)
	var v: Dictionary = BossRushRun.variant_def(picked)
	var w: float = minf(_foot.size.x - 60.0, 960.0)
	var x: float = (_foot.size.x - w) * 0.5
	var plate := Panel.new()
	plate.add_theme_stylebox_override("panel", HomeChrome.make("chip"))
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	put(_foot, plate, Rect2(x, 8.0, w, 246.0))
	var rule: Label = ArchiveArt.text(str(v.get("desc", "")), 30, UiKit.CREAM, true, true)
	rule.name = "Rule"
	put(_foot, rule, Rect2(x + 110.0, 26.0, w - 220.0, 110.0))
	rule.set_deferred("size", Vector2(w - 220.0, 110.0))
	var more: MoreButton = MoreButton.make("RushMoreBtn", _tell)
	put(_foot, more, Rect2(x + w - UiTokens.TOUCH - 18.0, 54.0, UiTokens.TOUCH, MoreButton.TILE_H))
	var open_: bool = BossRushRun.is_unlocked(picked)
	var paid: bool = BossRushRun.is_claimed(picked)
	if not open_: line(_foot, "CLEAR BOSS RUSH FIRST", 30, UiTokens.EMBER_LIGHT, Rect2(x + 40.0, 160.0, w - 80.0, 70.0))
	elif paid: line(_foot, "CLAIMED THIS WEEK", 30, UiKit.GOLD, Rect2(x + 40.0, 160.0, w - 80.0, 70.0))
	else: pay_row(_foot, pay_of(picked), 32, Rect2(x + 30.0, 154.0, w - 60.0, 80.0))
	var b: Button = go(_foot, "RushGo_%s" % picked, "CHALLENGE", "secondary" if paid else "primary", Rect2(x, 272.0, w, 126.0), 46, func() -> void: started.emit(picked))
	b.disabled = not BossRushRun.can_start(picked)


## What a clear pays now: the week's reward and, the first time ever, its extra.
static func pay_of(id: String) -> Dictionary:
	var out: Dictionary = BossRushRun.reward(id).duplicate()
	if BossRushRun.first_done(id): return out
	var extra: Dictionary = BossRushRun.first_reward(id)
	for k: String in extra: out[k] = int(out.get(k, 0)) + int(extra[k]) if k != "relic" else extra[k]
	return out


func _tell() -> void:
	var v: Dictionary = BossRushRun.variant_def(picked)
	var lines: Array = [["", "", str(v.get("desc", ""))]]
	if int(v.get("curses", 0)) > 0: lines.append(["", "", Loc.t("%d Curses out of %d, drawn when the run starts.") % [int(v["curses"]), ModeCatalog.curses().size()]])
	var dm: Node = get_tree().root.get_node("DataManager")
	var nodes: Array[Dictionary] = BossRushRun.boss_nodes(picked, BountyRun.level())
	for i: int in nodes.size():
		var n: Dictionary = nodes[i]
		var who: String = Loc.t(str(n.get("name", (dm.call("get_enemy", str(n["enemyId"])) as Dictionary).get("name", ""))))
		lines.append(["", "", Loc.t("%s  •  strength x%.2f  •  %d shields") % ["%d. %s" % [i + 1, who], float(n["statScale"]), int(n["shieldLayers"])]])
	lines.append(["", "", "After each boss but the last: a RARE Blessing, a rest or the spoils."])
	tell(BossRushOverlay.title_of(picked), Color(str(v.get("color", "#ffffff"))).lightened(0.15), lines, {}, "A fall pays nothing (one Second Wind a run).")
