class_name BountySheet
extends ScenePage
## Bounty Hunt's board (BountyRun), opened from its Modes poster: today's three wanted papers nailed to a wall, Easy to Hard. A paper shows the target, its trait, the
## conditions, the reward and FIGHT (a mark over it once it is paid today); a tap on it tells everything in full. The scrap beside the lowest one is the bonus for all three.

signal started(index: int)

const PAPER := Vector2(496.0, 784.0)
const INKS: Array[Color] = [Color("2f5b26"), Color("8a4a08"), Color("8c1a1c")]   # Easy to Hard, dark enough for paper

var papers: Array[Button] = []
var scrap: Control


func open() -> void:
	_shell("BOUNTY HUNT", "res://assets/sprites/ui/scene_wall.png", Color.WHITE)
	refresh()


func refresh() -> void:
	set_marks([["st_corrupted", "%d/%d" % [BountyRun.claimed_count(), BountyRun.count()]], ["hourglass", BountyRun.reset_text()]])
	for old: Control in papers: old.free()
	papers.clear()
	if scrap != null: scrap.free()
	for b: Dictionary in BountyRun.today():
		var p: Button = _paper(b)
		page.add_child(p)
		papers.append(p)
	scrap = _scrap()
	page.add_child(scrap)
	_arrange()


## Two papers side by side, the third under them; all in a row where the page is broad enough. Spare height goes into the steps between them.
func _lay(s: Vector2) -> void:
	if papers.size() < 3: return
	var room: float = s.y - TOP - 12.0
	var broad: bool = s.x >= PAPER.x * 3.0 + 60.0
	var k: float = minf(1.0, minf(room / (PAPER.y * (1.0 if broad else 2.0)), s.x / (PAPER.x * 2.0 + 40.0)))
	var one: Vector2 = PAPER * k
	var spare: float = maxf(0.0, room - one.y * (1.0 if broad else 2.0))
	var mid: float = s.x * 0.5
	var at: Array[Vector2] = [Vector2(mid - one.x - 12.0, TOP + spare * 0.12), Vector2(mid + 12.0, TOP + spare * 0.40), Vector2(mid - one.x * 0.5, TOP + one.y + spare * 0.92)]
	if broad: at = [Vector2(mid - one.x * 1.5 - 20.0, TOP + spare * 0.4), Vector2(mid - one.x * 0.5, TOP + spare * 0.6), Vector2(mid + one.x * 0.5 + 20.0, TOP + spare * 0.4)]
	for i: int in 3:
		papers[i].scale = Vector2(k, k)
		papers[i].position = at[i].round()
	scrap.scale = Vector2(k, k)
	scrap.position = Vector2(maxf(4.0, (mid - one.x * 0.5 - scrap.size.x * k) * 0.5), at[2].y + one.y * 0.36) if not broad else Vector2(mid - scrap.size.x * k * 0.5, TOP)


func _paper(b: Dictionary) -> Button:
	var i: int = int(b["index"])
	var paid: bool = BountyRun.is_claimed(i)
	var p: Button = tap("Bounty_%d" % i, "a wanted paper: a tap tells it in full (its FIGHT is the role button)", _tell.bind(b))
	p.size = PAPER
	p.add_child(art("PAPER"))
	ink(p, Loc.up(str(b["tierName"])), 54, Rect2(60.0, 44.0, 376.0, 66.0), true, INKS[clampi(i, 0, 2)])
	var who: TextureRect = foe(str(b["enemyId"]))
	who.modulate = Color(str((b["trait"] as Dictionary).get("tint", "#ffffff")))
	who.modulate = who.modulate * Color(1.45, 1.4, 1.4)   # they stand in the dark of the frame
	put(p, who, Rect2(74.0, 132.0, 342.0, 278.0))
	ink(p, Loc.up(str(b["name"])), 38, Rect2(36.0, 438.0, 424.0, 50.0))
	var y: float = 492.0
	var tr: Dictionary = b["trait"] as Dictionary
	for r: Array in [[tr.get("icon", "skull"), tr.get("name", ""), Color("7a2a10")]] + _conditions(b):
		pic(p, str(r[0]), 46.0, Vector2(40.0, y))
		var says := Rect2(98.0, y - 5.0, 362.0, 56.0)
		var l: Label = ink(p, str(r[1]), 28, says, false, r[2] as Color)
		if l.get_theme_font_size("font_size") < 27:   # a long one takes two lines
			l.add_theme_font_size_override("font_size", 24)
			l.add_theme_constant_override("line_spacing", -7)
			l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			l.set_deferred("size", says.size)
		y += 53.0
	if paid:
		pic(p, "check", 220.0, Vector2(138.0, 160.0))
		tone(p, Color(0.5, 0.47, 0.46))
	else:
		var many: bool = (b["reward"] as Dictionary).size() > 3   # Hard pays four things: smaller chips, closer together
		pay_row(p, b["reward"] as Dictionary, 20 if many else 26, Rect2(70.0, 354.0, 350.0, 60.0)).add_theme_constant_override("separation", 4 if many else 10)
		go(p, "BountyFight_%d" % i, "FIGHT", "primary", Rect2(74.0, 654.0, 348.0, 104.0), 40, func() -> void: started.emit(i)).disabled = not BountyRun.can_start(i)
	return p


static func _conditions(b: Dictionary) -> Array:
	var out: Array = []
	for v: Variant in b["conditions"] as Array:
		var c: Dictionary = v as Dictionary
		out.append([c.get("icon", "star"), c.get("name", "") if c.has("rule") else c.get("short", c.get("desc", "")), Color("35190f")])
	return out


## The bonus for all three: a mark for each paid, and what the three pay together.
func _scrap() -> Control:
	var c := Control.new()
	c.name = "AllThree"
	c.size = CELLS["SCRAP"].size * PX
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.add_child(art("SCRAP"))
	for i: int in BountyRun.count(): pic(c, "check" if BountyRun.is_claimed(i) else "skull", 52.0, Vector2(44.0 + 60.0 * float(i), 44.0), Color.WHITE if BountyRun.is_claimed(i) else Color(0.25, 0.16, 0.12, 0.75))
	var y: float = 108.0
	var all: Dictionary = BountyRun.all_clear()
	for k: String in PAY:
		if int(all.get(k, 0)) <= 0: continue
		pay_row(c, {k: all[k]}, 24, Rect2(30.0, y, 200.0, 50.0))
		y += 56.0
	return c


func _tell(b: Dictionary) -> void:
	var i: int = int(b["index"])
	var ts: float = float(b.get("tierScale", 1.0))
	var tr: Dictionary = b["trait"] as Dictionary
	var lines: Array = [["", "", Loc.t("%s  •  %s, as strong as at stage %s%s") % [Loc.up(str(b["tierName"])), Loc.t(str(b["baseName"])), BountyRun.level_name(), "" if is_equal_approx(ts, 1.0) else " (%+d%%)" % roundi((ts - 1.0) * 100.0)]],
		[tr.get("icon", "skull"), tr.get("name", ""), tr.get("desc", "")]]
	for v: Variant in b["conditions"] as Array:
		var c: Dictionary = v as Dictionary
		lines.append([c.get("icon", "star"), c.get("name", ""), Loc.t(str(c.get("desc", ""))) + ("" if c.has("rule") else "\n" + Loc.t("Break it and the hunt fails at once."))])
	tell(Loc.up(str(b["name"])), (b["color"] as Color).lightened(0.15), lines, {} if BountyRun.is_claimed(i) else b["reward"] as Dictionary, "CLAIMED TODAY" if BountyRun.is_claimed(i) else "Tries are free.")
