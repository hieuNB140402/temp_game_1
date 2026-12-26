class_name TorchBoard
extends PlinthBoard
## The board of the Torches (Torches): one on the candle plinth, how many are left, how long until the next one burns, WATCH AD that lights them all, and today's ads
## that are left as gems. PLAY, RETRY and NEXT STAGE bring it up when none is left; on Home a tap on the Torches opens it too.
## `enter` is the one door into a campaign stage: it takes the Torch, or shows this board.

const GLOW: Color = Color(1.0, 0.5, 0.16, 0.34)
const COLD: Color = Color(0.45, 0.5, 0.65, 0.16)
const PX: float = 3.0
const STEP: float = 0.13   # between two of them as the ad lights them

var torch: TorchStand
var count: Label
var clock: Label
var pips: AdPips
var watch: ShopButton
var _shown: int = -1   # what the number says while it runs up
var _waiting: bool = false
var _wait: float = 0.0


## Takes the Torch a run of `ch`-`st` costs. False: nothing may start, either because a scene is already on its way (a second tap) or because none is left; then
## the board comes up over `host`.
static func enter(host: Control, ch: int, st: int) -> bool:
	if bool(host.get_tree().root.get_node("UiRouter").get("_busy")): return false
	if Torches.enter(ch, st): return true
	open_on(host)
	return false


static func open_on(host: Control) -> TorchBoard:
	var b: TorchBoard = host.get_node_or_null("TorchBoard") as TorchBoard
	if b == null:
		b = TorchBoard.new()
		b.name = "TorchBoard"
		host.add_child(b)
	host.move_child(b, -1)
	b.open()
	return b


## What a button that starts stage `ch`-`st` shows beside its word: a Torch, or nothing where it is free.
static func sign_of(ch: int, st: int) -> String: return "" if Torches.is_free(ch, st) else "torch"


func _ready() -> void:
	_shell(860.0, 520.0)
	title.text = "TORCHES"
	torch = TorchStand.new().setup(PX)
	stage.wide = 0.47
	stage.add_child(torch)
	stage.resized.connect(_place_torch)
	count = ArchiveArt.text("", 76, UiKit.GOLD)
	count.name = "Count"
	body.add_child(count)
	clock = ArchiveArt.text("", 36, UiKit.CREAM)
	clock.name = "NextTorch"
	body.add_child(clock)
	pips = _pips()
	body.add_child(pips)
	watch = ShopButton.new().setup("", "torch", "", "reward", 40)
	watch.name = "WatchBtn"
	ButtonKit.assign(watch, "reward")
	watch.custom_minimum_size.y = 140.0
	watch._icon.custom_minimum_size = UiKit.TORCH_BOX; watch._lead.custom_minimum_size = Vector2(68.0, 68.0)
	(watch._lead.get_parent() as HBoxContainer).add_theme_constant_override("separation", 20)
	watch.pressed.connect(_on_watch)
	UiLive.shine(watch)
	body.add_child(watch)
	var bus: Node = get_tree().root.get_node("EventBus")
	bus.connect("ad_reward_granted", _on_ad)
	bus.connect("ad_failed_or_closed", _on_no_ad)


func open() -> void:
	_waiting = false
	_shown = -1
	visible = true
	refresh()
	HomeModals.animate_popup(self)
	_place_torch.call_deferred()


## It stands on the plinth, its foot a little below the middle of the top.
func _place_torch() -> void:
	torch.position = Vector2((stage.size.x - torch.size.x) * 0.5, stage.size.y * 0.74 - torch.size.y + 26.0).round()


func _process(delta: float) -> void:
	_wait -= delta
	if _wait <= 0.0 and visible: refresh()


func refresh() -> void:
	_wait = 0.25
	var left: int = Torches.left()
	var full: bool = left >= Torches.most()
	var ads: int = Torches.ads_left()
	if _shown < 0: _say(left)
	stage.show_picture("", GLOW if left > 0 else COLD)
	var line: String = "ALL TORCHES ARE LIT" if full else Loc.t("NEXT IN %s") % Torches.clock_text(Torches.next_in())
	if clock.text != line: clock.text = line
	pips.show_left(ads, Torches.ads_limit())
	var online: bool = is_online(self)
	watch.disabled = full or ads <= 0 or not online or _waiting
	if online and ads > 0: watch.set_lead("ad", ""); watch._apart.visible = false; watch.set_content("", "torch", "+%d" % (Torches.most() if left <= 0 or full else Torches.most() - left))   # what it really adds: never more than all of them
	else: watch.set_content("", "", "OFFLINE" if not online else "NO ADS LEFT")


func _on_watch() -> void:
	_waiting = true
	refresh()
	var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
	if mon != null: mon.call("show_rewarded_ad", Torches.OFFER)
	else: _on_ad(Torches.OFFER)


func _on_ad(placement: String) -> void:
	if not _waiting or placement != Torches.OFFER: return
	_waiting = false
	if not Torches.refill(): refresh(); return
	_light_up(int(count.text.get_slice("/", 0)))
	refresh()
	VfxKit.later(self, 1.6, func() -> void: visible = false)   # back to the button that brought him here


func _say(n: int) -> void:
	torch.burn(n > 0)
	count.text = "%d/%d" % [n, Torches.most()]


## The Torch catches fire and the number runs up to all of them.
func _light_up(from: int) -> void:
	_shown = from
	var am: Node = get_tree().root.get_node_or_null("AudioManager")
	for n: int in range(from + 1, Torches.most() + 1):
		VfxKit.later(self, STEP * float(n - from), func() -> void:
			_shown = n
			_say(n)
			if n == from + 1: torch.flare()
			UiMotion.pulse(count, 0.12)
			if am != null: am.call("play_key", "hv_ember%d" % (1 + n % 2)))


func _on_no_ad(placement: String) -> void:
	if _waiting and placement == Torches.OFFER: _waiting = false; refresh()
