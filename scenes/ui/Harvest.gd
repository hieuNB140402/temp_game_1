class_name Harvest
extends CanvasLayer
## What a claim outside a fight gives, on its way into the wallet: a handful of icons jumps out of the place where it was taken and is drawn into the chip of
## that resource, which nods and counts up (HarvestBits flies them). A resource without a chip on the screen gets one that hangs down from the top edge on two
## chains and goes up again; gear and Relics go into a bag that comes the same way.
##   var was: Dictionary = Harvest.purse()   # before the claim
##   ...the claim...
##   Harvest.play(self, Harvest.rect_of(btn), was, wallet)
## What came in is read off the save (now less `was`), so nothing plays when nothing was paid. The save is right at once, only the number shown lags: a screen
## that writes its chips again while something flies asks `shown` for the number. When the screen hides or goes, every chip stands at the save's number.

const ITEMS: Array[String] = ["gear", "relic"]   # counted like a currency: pieces in the bag, Relics owned
const HOLD: float = 0.6      # a hanging chip stays that long after the last icon
const RISE: float = 0.2
const DARK: Color = Color(0.4, 0.4, 0.45)   # a chip under a dialog's dim, before it is lifted out of it
const HANG_W: float = 210.0
const HANG_GAP: float = 8.0
const EDGE: float = 18.0
const CHAIN: float = 14.0

static var _live: Harvest = null


class Slot:
	var cur: String
	var chip: Control
	var hung: bool = false   # it hangs here only for this
	var under_dim: bool = false
	var lit: float = 0.0
	var n: float = 0.0       # the number shown
	var flying: int = 0
	var nod: float = 0.0
	var wrote: int = -1


class Hang:
	extends Control
	## A chip on two chains.
	func _draw() -> void:
		for x: float in [26.0, size.x - 32.0]:
			var y: float = -300.0
			while y < 4.0:
				draw_rect(Rect2(x, y, 6.0, 9.0), UiTokens.IRON_DARK)
				draw_rect(Rect2(x + 1.0, y + 1.0, 2.0, 6.0), UiTokens.IRON_LIGHT)
				y += 12.0


var slots: Dictionary = {}   # currency id (or "gear", "relic") -> Slot
var bits: HarvestBits
var sound: HarvestSound

var _host: Control
var _room: Control           # clips the hanging chips at the edge they come from
var _rest: float = 0.0       # since everything arrived
var _leaving: bool = false


## Everything a claim can add to: the currencies, the pieces of gear, the Relics owned.
static func purse() -> Dictionary:
	var data: Dictionary = _sm().get("data") as Dictionary
	var out: Dictionary = (data.get("currencies", {}) as Dictionary).duplicate()
	out["gear"] = (data.get("inventory", []) as Array).size()
	out["relic"] = ((data.get("relics", {}) as Dictionary).get("owned", {}) as Dictionary).size()
	return out


static func rect_of(c: Control) -> Rect2: return c.get_global_transform_with_canvas() * Rect2(Vector2.ZERO, c.size)


## The number a chip of `cur` shows now: the save's, or what has arrived so far.
static func shown(cur: String, real: int) -> int:
	return roundi((_live.slots[cur] as Slot).n) if is_instance_valid(_live) and _live.slots.has(cur) else real


## `wallet`: currency id -> its chip on this screen (CurrencyChip, CostChip or a Label). `things`: the gear and Relics that came, each {"item": instance} or
## {"relic": id}, maybe with the "rect" it lies in on the screen now (then it leaves from there at once).
static func play(host: Control, from: Rect2, was: Dictionary, wallet: Dictionary = {}, things: Array[Dictionary] = []) -> void:
	var now: Dictionary = purse()
	var got: Dictionary = {}
	for cur: String in now:
		if int(now[cur]) > int(was.get(cur, 0)): got[cur] = int(now[cur]) - int(was.get(cur, 0))
	if got.is_empty() or not host.is_visible_in_tree(): return
	if is_instance_valid(_live) and (_live._host != host or _live._leaving): _live.stop()
	if not is_instance_valid(_live):
		_live = Harvest.new()
		_live._host = host
		host.add_child(_live)
	_live._take(from, got, was, wallet, things)


## Ends the harvest that runs, if there is one (for tests and captures that read a screen at rest).
static func finish() -> void:
	if is_instance_valid(_live): _live.stop()


static func _sm() -> Node: return (Engine.get_main_loop() as SceneTree).root.get_node("SaveManager")


func _init() -> void:
	name = "Harvest"
	layer = 60   # over every screen and dialog of Home, under the curtain of UiRouter
	_room = Control.new()
	_room.clip_contents = true
	_room.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_room)
	bits = HarvestBits.new()
	bits.landed.connect(_on_landed)
	add_child(bits)
	sound = HarvestSound.new()
	add_child(sound)


func _take(from: Rect2, got: Dictionary, was: Dictionary, wallet: Dictionary, things: Array[Dictionary]) -> void:
	_rest = 0.0
	sound.leave()
	var money: Array = got.keys().filter(func(c: String) -> bool: return not ITEMS.has(c))
	var most: int = [8, 8, 6, 4][mini(money.size(), 3)]
	for cur: String in got:
		var s: Slot = slots.get(cur) as Slot
		if s == null:
			s = Slot.new()
			s.cur = cur
			s.n = float(int(was.get(cur, 0)))
			slots[cur] = s
			_seat(s, wallet.get(cur) as Control, wallet)
		s.flying += int(got[cur])
		_write(s)
		if not ITEMS.has(cur): bits.burst(cur, int(got[cur]), clampi(int(got[cur]), 1, most), from)
	_line_up()
	var i: int = 0
	for t: Dictionary in things:
		var cur: String = "relic" if t.has("relic") else "gear"
		if got.has(cur): bits.throw_thing(t, cur, from, i); i += 1
	for cur: String in ITEMS:   # more came than was shown: it counts at once
		if got.has(cur): (slots[cur] as Slot).flying = mini((slots[cur] as Slot).flying, bits.count_of(cur))


## The chip of the screen when it can be seen, else one on chains.
func _seat(s: Slot, chip: Control, wallet: Dictionary) -> void:
	if chip != null and _in_sight(chip):
		s.chip = chip
		s.under_dim = _host is PlinthBoard and not _host.is_ancestor_of(chip)
		if s.under_dim: chip.z_index = 1; chip.modulate = DARK
		return
	s.hung = true
	var hang := Hang.new()
	var c: CostChip = CostChip.new().setup("gold" if ITEMS.has(s.cur) else s.cur, int(purse().get(s.cur, 0)), 32)
	if ITEMS.has(s.cur): (c.get_child(0).get_child(0) as TextureRect).texture = UiKit.icon("bag")
	c.custom_minimum_size.x = HANG_W
	hang.add_child(c)
	if _room.get_child_count() == 0:
		var edge: float = 0.0
		for w: Variant in wallet.values():   # under the top bar of Home, when that is what holds the wallet
			if w is CurrencyChip and (w as Control).is_visible_in_tree(): edge = maxf(edge, rect_of(w as Control).end.y + 24.0)
		_room.position = Vector2(0.0, edge)
	_room.add_child(hang)
	sound.chain(true)
	hang.size = c.get_combined_minimum_size()
	hang.position = Vector2(0.0, -hang.size.y - 20.0)
	s.chip = c


func _in_sight(c: Control) -> bool:
	if not c.is_visible_in_tree(): return false
	var r: Rect2 = rect_of(c)
	var p: Node = c.get_parent()
	while p != null:
		if p is ScrollContainer and not rect_of(p as Control).grow(2.0).encloses(r): return false
		p = p.get_parent()
	return Rect2(Vector2.ZERO, _host.get_viewport_rect().size).encloses(r)


## The hanging chips one under the other at the right edge, across from BACK, where no title is covered; each comes down to its place.
func _line_up() -> void:
	var view: Vector2 = _host.get_viewport_rect().size
	_room.size = view
	if _room.get_child_count() == 0: return
	var safe: Node = get_tree().root.get_node_or_null("SafeArea")
	var column: Rect2 = safe.call("content_rect", view) as Rect2 if safe != null else Rect2(Vector2.ZERO, view)
	var y: float = CHAIN + (column.position.y if _room.position.y <= 0.0 else 0.0)
	for h: Node in _room.get_children():
		var hang: Hang = h as Hang
		hang.position.x = column.end.x - hang.size.x - EDGE
		hang.create_tween().tween_property(hang, "position:y", y, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		y += hang.size.y + HANG_GAP


func _process(delta: float) -> void:
	if not is_instance_valid(_host) or not _host.is_visible_in_tree(): stop(); return
	var busy: bool = not bits.is_empty()
	var real: Dictionary = purse()
	for s: Slot in slots.values():
		if not is_instance_valid(s.chip): stop(); return
		var goal: float = float(maxi(0, int(real.get(s.cur, 0)) - s.flying))
		if s.n > goal or goal - s.n < 0.6: s.n = goal
		else: s.n = minf(goal, s.n + maxf((goal - s.n) * (1.0 - exp(-13.0 * delta)), 0.5))
		busy = busy or s.n < goal
		_write(s)
		s.nod *= exp(-10.0 * delta)
		if s.under_dim: s.lit = move_toward(s.lit, 0.0 if _leaving else 1.0, delta / RISE)
		var glow: float = 1.0 + 0.4 * s.nod
		s.chip.modulate = (DARK.lerp(Color.WHITE, s.lit) if s.under_dim else Color.WHITE) * Color(glow, glow, glow, 1.0)
		s.chip.pivot_offset = s.chip.size * 0.5
		s.chip.scale = Vector2(1.0 + 0.05 * s.nod, 1.0 + 0.12 * s.nod)
		bits.aim[s.cur] = _aim(s)
	if busy: _rest = 0.0; return
	_rest += delta
	if not _leaving and _rest > HOLD:
		_leaving = true
		if _room.get_child_count() > 0: sound.chain(false)
		for h: Node in _room.get_children(): h.create_tween().tween_property(h, "position:y", (h as Control).position.y - 300.0, RISE).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	elif _leaving and _rest > HOLD + RISE + 0.05: stop()


## The icon of a chip, or the middle of a number.
func _aim(s: Slot) -> Vector2:
	if s.chip is Label: return rect_of(s.chip).get_center()
	return rect_of(s.chip.get_child(0).get_child(0) as Control).get_center()


func _on_landed(cur: String, worth: int) -> void:
	var s: Slot = slots.get(cur) as Slot
	if s == null: return
	s.flying = maxi(0, s.flying - worth)
	s.nod = 1.0
	sound.land(cur, s.flying == 0)


func _write(s: Slot) -> void:
	var v: int = roundi(s.n)
	if v == s.wrote and s.hung: return   # nobody else writes on a hanging chip
	s.wrote = v
	if s.chip is CurrencyChip: (s.chip as CurrencyChip).set_value(UiKit.fmt_int(v))
	elif s.chip is CostChip: (s.chip as CostChip).set_amount(v)
	elif s.chip is Label: (s.chip as Label).text = "×%s" % UiKit.fmt_int(v)


## Ends it now, wherever things are: every chip stands at the save's number.
func stop() -> void:
	_settle()
	queue_free()


func _settle() -> void:
	if _live == self: _live = null
	var real: Dictionary = purse()
	for s: Slot in slots.values():
		if not is_instance_valid(s.chip): continue
		s.n = float(int(real.get(s.cur, 0)))
		_write(s)
		s.chip.modulate = Color.WHITE
		s.chip.scale = Vector2.ONE
		if s.under_dim: s.chip.z_index = 0
	slots.clear()
	var bar: HomeTopBar = (Engine.get_main_loop() as SceneTree).get_first_node_in_group(&"home_top_bar") as HomeTopBar
	if bar != null: bar.set_currencies(real)   # it may lie hidden under this screen, written while something still flew
	set_process(false)
	visible = false


func _exit_tree() -> void:
	if not slots.is_empty(): _settle()
