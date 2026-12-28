class_name Torches
extends RefCounted
## The Torches: what a run of the campaign costs (data/economy.json `torches`, spec 02). `max` at most, one comes back every `minutesEach` minutes, also while the
## game is closed; an ad lights them all, `adsPerDay` times a day. Entering a stage takes one, and only a game that was closed before the first fight of the run was
## over gives it back (`owed`, Task 20.189: a phone closes games by itself). The stages up to `freeUpTo` (1-4: no mode is open before 1-5) are always free, and so is everything
## that is not a campaign stage.
## Save `torches` {left, part, seen, day, ads, owed}.
##
## The clock: `seen` is the latest wall time already counted, `part` the seconds the next torch has burned in. A wall clock set back pays nothing for time that was
## counted before, and does not stop the torches either: until it has caught up they grow by the time the game is open (Time.get_ticks_msec).

const OFFER: String = "torch_refill"   # the ad placement

static var _ticks: int = -1            # Time.get_ticks_msec at the last count


static func cfg() -> Dictionary: return Economy.cfg().get("torches", {}) as Dictionary
static func most() -> int: return maxi(1, int(cfg().get("max", 5)))
static func each_sec() -> int: return maxi(1, int(cfg().get("minutesEach", 30)) * 60)
static func ads_limit() -> int: return int(cfg().get("adsPerDay", 0))
static func _sm() -> Node: return (Engine.get_main_loop() as SceneTree).root.get_node("SaveManager")


## A new player's, and an older save's: all of them burn.
static func fresh() -> Dictionary: return {"left": -1, "part": 0, "seen": 0, "day": "", "ads": 0, "owed": false}


## The save's record, counted up to now. `now` and `ticks` (ms): for tests.
static func store(now: int = -1, ticks: int = -1) -> Dictionary:
	var data: Dictionary = _sm().get("data") as Dictionary
	if typeof(data.get("torches")) != TYPE_DICTIONARY: data["torches"] = fresh()
	var s: Dictionary = data["torches"] as Dictionary
	var wall: int = int(_sm().call("get_now_unix", now))
	var t: int = ticks if ticks >= 0 else Time.get_ticks_msec()
	var open_sec: int = maxi(0, floori(float(t - _ticks) / 1000.0)) if _ticks >= 0 else 0
	if _ticks < 0 or t < _ticks: _ticks = t
	else: _ticks += open_sec * 1000   # the rest of a second is kept
	var seen: int = int(s.get("seen", 0))
	if int(s.get("left", -1)) < 0 or seen <= 0:
		s["left"] = most(); s["part"] = 0; s["seen"] = wall
		return s
	var gain: int = open_sec if wall < seen else wall - seen
	s["seen"] = maxi(seen, wall)
	if int(s["left"]) >= most():
		s["left"] = most(); s["part"] = 0
		return s
	var part: int = int(s.get("part", 0)) + gain
	var lit: int = mini(floori(float(part) / float(each_sec())), most() - int(s["left"]))
	s["left"] = int(s["left"]) + lit
	s["part"] = 0 if int(s["left"]) >= most() else part - lit * each_sec()
	return s


static func left(now: int = -1) -> int: return int(store(now)["left"])


## Seconds until the next torch burns, 0 when all do.
static func next_in(now: int = -1) -> int:
	var s: Dictionary = store(now)
	return 0 if int(s["left"]) >= most() else each_sec() - int(s["part"])


## "29:41"
static func clock_text(secs: int) -> String: return "%d:%02d" % [floori(float(secs) / 60.0), secs % 60]


# ------------------------------------------------------------------ Entering a stage

## The first stages, won or not: whoever is still there has no mode to play while the Torches burn again, and a stage won before pays next to nothing.
static func is_free(ch: int, st: int) -> bool:
	var upto: Dictionary = cfg().get("freeUpTo", {}) as Dictionary
	return ch < int(upto.get("chapter", 0)) or (ch == int(upto.get("chapter", 0)) and st <= int(upto.get("stage", 0)))


## Whether the player has come to a stage that costs one; before that Home does not show them.
static func needed() -> bool:
	var prog: Dictionary = (_sm().get("data") as Dictionary).get("progression", {}) as Dictionary
	return not is_free(int(prog.get("highestChapter", 1)), int(prog.get("highestStage", 1)))


## Takes the Torch a run of stage `ch`-`st` costs, and saves; false when none is left (nothing is taken then).
static func enter(ch: int, st: int, now: int = -1) -> bool:
	if is_free(ch, st): return true
	var s: Dictionary = store(now)
	if int(s["left"]) <= 0: return false
	s["left"] = int(s["left"]) - 1
	s["owed"] = true
	_sm().call("save_game", now)
	return true


## The first fight of the run is over (won or lost), or the player is back on Home: from here on closing the game gives nothing back.
static func settle() -> void:
	var s: Dictionary = store()
	if not bool(s.get("owed", false)): return
	s["owed"] = false
	_sm().call("save_game")


## The game starts and the save still owes a Torch: it was closed in the middle of a run's first fight. Never more than all of them. True when one came back.
static func give_back(now: int = -1) -> bool:
	var s: Dictionary = store(now)
	if not bool(s.get("owed", false)): return false
	s["owed"] = false
	if int(s["left"]) < most(): s["left"] = int(s["left"]) + 1
	if int(s["left"]) >= most(): s["part"] = 0
	_sm().call("save_game", now)
	return true


# ------------------------------------------------------------------ The ad

static func ads_left(now: int = -1) -> int:
	var s: Dictionary = store(now)
	var day: String = str(_sm().call("get_day_key", int(_sm().call("get_now_unix", now))))   # never goes back (GameClock)
	if str(s.get("day", "")) != day: s["day"] = day; s["ads"] = 0
	return maxi(0, ads_limit() - int(s.get("ads", 0)))


static func can_refill(now: int = -1) -> bool: return ads_left(now) > 0 and left(now) < most()


## The ad was watched: all of them burn. False when today's are used up, or none was out.
static func refill(now: int = -1) -> bool:
	if not can_refill(now): return false
	var s: Dictionary = store(now)
	s["ads"] = int(s["ads"]) + 1
	s["left"] = most(); s["part"] = 0
	(Engine.get_main_loop() as SceneTree).root.get_node("RetentionSystem").call("record_ad_watched", now)
	_sm().call("save_game", now)
	return true
