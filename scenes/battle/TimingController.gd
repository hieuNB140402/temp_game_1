class_name TimingController
extends RefCounted
## Millisecond-accurate evaluation for Perfect Parry, Parry, Dodge, Delayed Feints, and the recovery after a defence that met nothing.

## A dodge or a parry is a whole move (like Clair Obscur: Expedition 33): pressed at the wrong moment it plays out and the hero must recover before the
## next one. A press while recovering starts the recovery again, so mashing never defends (at 250 ms and no restart, blind tapping defended 80 to 100%).
## A single slip never costs the hit after the missed one: the recovery ends NEXT_LEAD_MS before that hit's window opens, however fast the combo (the Kobold Mage's
## fireballs come 450 ms apart). Only a second press while recovering takes the whole RECOVERY_MS. A press within AFTER_MS of a good defence is a double tap: ignored.
const RECOVERY_MS: int = 600
const NEXT_LEAD_MS: int = 100
const AFTER_MS: int = 180
## A dodge is the easy answer, to learn an enemy's moves before parrying them (the owner, 2026-12-25): it takes a press this much earlier than the hero's dodge window,
## so pressing as the cue lights up often does (80 until the late presses went, see TOUCH_MS). Never more than half the way back to the hit before, or a fast combo could be mashed through. Late presses gain nothing.
const DODGE_EARLY_MS: int = 120
## A blow costs HP as it touches the hero: this long after its impact it is settled and no press answers it (until 2026-12-26 it waited for the last late press, 0.2 s, with the
## blade standing in his middle). A PERFECT parry fits in it whole; what a plain parry loses behind the blow it gains before it, and the light on the buttons comes as much sooner.
const TOUCH_MS: int = 60
const PARRY_EARLY_MS: int = 120      # at most so much (the windows of the teaching fight are very wide)
const AIM_MS: Dictionary = {"PARRY": -80.0, "DODGE": -120.0}   # where a player who goes by the light presses (ms from the impact): it comes so much sooner than it did; bots and sims aim here
static var touch_ms: int = TOUCH_MS   # tools only: another value to compare
const PERFECT_PARRY_WINDOW_MS: int = 60
const PERFECT_DODGE_WINDOW_MS: int = 85

var _combo_start_ms: int = 0
var _parry_window_ms: int = 120
var _dodge_window_ms: int = 200
var _lockout_until_ms: int = -1
var _lockout_len_ms: int = RECOVERY_MS
var _lost_impact_ms: int = -1    # the hit a slip has given away: it cannot be defended late, from the shortened recovery
var _good_ms: int = -100000      # the last good defence
var _spent_ms: int = -1          # a blow that came through early ("lateMs"): a press meant for it, up to here, is no slip against the next one
var good_lead_ms: int = 0        # how long before its impact that one was pressed (the hero stays away until the blow is past)


func begin_enemy_combo(parry_window_ms: int, dodge_window_ms: int, start_time_ms: int = -1) -> void:
	_parry_window_ms = maxi(10, parry_window_ms)
	_dodge_window_ms = maxi(10, dodge_window_ms)
	_combo_start_ms = Time.get_ticks_msec() if start_time_ms < 0 else start_time_ms
	forgive()


func get_elapsed_ms(now_ticks_ms: int = -1) -> int:
	var now: int = Time.get_ticks_msec() if now_ticks_ms < 0 else now_ticks_ms
	return maxi(0, now - _combo_start_ms)


## The fight stands still for the player (TutorialCoach): no recovery runs out there, so what was pressed before is forgotten.
func forgive() -> void:
	_lockout_until_ms = -1; _lost_impact_ms = -1; _good_ms = -100000; _spent_ms = -1


func is_locked_out(rel_time_ms: int) -> bool:
	return _lockout_until_ms >= 0 and rel_time_ms < _lockout_until_ms


## How much of the recovery is left at `rel_time_ms`: 1 just after the missed press, 0 when the hero can defend again.
func recovery_left(rel_time_ms: int) -> float:
	return clampf(float(_lockout_until_ms - rel_time_ms) / float(_lockout_len_ms), 0.0, 1.0) if _lockout_until_ms >= 0 else 0.0


## Starts the recovery of a press that met nothing; `next_ms`: the impact of the hit after the one just lost (-1: none, or no mercy).
func _recover(t_ms: int, next_ms: int = -1) -> void:
	var until: int = t_ms + RECOVERY_MS
	if next_ms >= 0: until = clampi(next_ms - maxi(_parry_window_ms, _dodge_window_ms) - NEXT_LEAD_MS, mini(until, t_ms + 100), until)
	_lockout_until_ms = until; _lockout_len_ms = maxi(1, until - t_ms)


## A slip gave this blow away and nothing can answer it any more: it counts the moment it lands, not a dodge window later.
func given_up(impact_ms: int, rel_time_ms: int) -> bool:
	return rel_time_ms >= impact_ms and impact_ms == _lost_impact_ms and _lockout_until_ms > impact_ms - _dodge_window_ms


## How long before the impact a dodge may be pressed; `prev_ms`: the impact of the hit before this one (-1: none).
func dodge_reach_ms(impact_ms: int, prev_ms: int = -1) -> int:
	var reach: int = _dodge_window_ms + DODGE_EARLY_MS
	return reach if prev_ms < 0 else clampi((impact_ms - prev_ms) / 2, _dodge_window_ms, reach)


## The same for a parry: its window is as wide as ever (twice the hero's parry window), and ends as the blow is settled.
func parry_reach_ms(impact_ms: int, prev_ms: int = -1) -> int:
	var reach: int = _parry_window_ms + clampi(_parry_window_ms - touch_ms, 0, PARRY_EARLY_MS)
	return reach if prev_ms < 0 else clampi((impact_ms - prev_ms) / 2, _parry_window_ms, reach)


## Whether a press `off_ms` from the impact (negative: before it) is a perfect one: a stretch of twice `half_ms` that ends as the blow is settled.
static func _is_perfect(off_ms: int, half_ms: int) -> bool:
	var late: int = mini(half_ms, touch_ms)
	return off_ms <= late and off_ms >= late - 2 * half_ms


func submit_defense_tap(action: String, hit_data: Dictionary, rel_time_ms: int = -1, next_impact_ms: int = -1, prev_impact_ms: int = -1) -> Dictionary:
	var t_ms: int = get_elapsed_ms() if rel_time_ms < 0 else rel_time_ms
	var impact_ms: int = int(hit_data.get("impactTimeMs", 0))
	var ignored: bool = t_ms - _good_ms < AFTER_MS and absi(t_ms - impact_ms) > _dodge_window_ms or t_ms <= _spent_ms and t_ms < impact_ms - _dodge_window_ms
	if ignored: return {"accepted": false, "lockedOut": false, "result": "LOCKED_OUT", "apGain": 0, "breakEnemy": false, "timeMs": t_ms}
	if is_locked_out(t_ms) or impact_ms == _lost_impact_ms and t_ms < impact_ms + _dodge_window_ms and _lockout_until_ms > impact_ms - _dodge_window_ms:
		_recover(t_ms)
		return {
			"accepted": false, "lockedOut": true, "result": "LOCKED_OUT",
			"apGain": 0, "breakEnemy": false, "timeMs": t_ms,
		}

	var delta_ms: int = absi(t_ms - impact_ms)
	var can_parry: bool = bool(hit_data.get("canParry", true))
	var can_dodge: bool = bool(hit_data.get("canDodge", true))

	if action == "PARRY":
		if not can_parry:   # the wrong answer is a slip like any other: the blow itself still comes, in its own time
			_recover(t_ms, next_impact_ms); _lost_impact_ms = impact_ms
			return {
				"accepted": true, "lockedOut": false, "result": "MISS_WINDOW",
				"reason": "UNBLOCKABLE", "apGain": 0, "breakEnemy": false,
				"deltaMs": delta_ms, "timeMs": t_ms,
			}
		if _is_perfect(t_ms - impact_ms, mini(PERFECT_PARRY_WINDOW_MS, _parry_window_ms)):
			_good_ms = t_ms
			return {
				"accepted": true, "lockedOut": false, "result": "PERFECT_PARRY",
				"apGain": 2, "breakEnemy": true, "deltaMs": delta_ms, "timeMs": t_ms,
			}
		if t_ms - impact_ms <= mini(_parry_window_ms, touch_ms) and impact_ms - t_ms <= parry_reach_ms(impact_ms, prev_impact_ms):
			_good_ms = t_ms
			return {
				"accepted": true, "lockedOut": false, "result": "PARRY",
				"apGain": 1, "breakEnemy": true, "deltaMs": delta_ms, "timeMs": t_ms,
			}
		_recover(t_ms, next_impact_ms); _lost_impact_ms = impact_ms
		return {
			"accepted": true, "lockedOut": false, "result": "MISS_WINDOW",
			"apGain": 0, "breakEnemy": false, "deltaMs": delta_ms, "timeMs": t_ms,
		}

	if action == "DODGE":
		if not can_dodge:   # the wrong answer is a slip like any other: the blow itself still comes, in its own time
			_recover(t_ms, next_impact_ms); _lost_impact_ms = impact_ms
			return {
				"accepted": true, "lockedOut": false, "result": "MISS_WINDOW",
				"reason": "UNDODGEABLE", "apGain": 0, "breakEnemy": false,
				"deltaMs": delta_ms, "timeMs": t_ms,
			}
		if _is_perfect(t_ms - impact_ms, PERFECT_DODGE_WINDOW_MS):
			_good_ms = t_ms; good_lead_ms = impact_ms - t_ms
			return {
				"accepted": true, "lockedOut": false, "result": "PERFECT_DODGE",
				"apGain": 1, "breakEnemy": false, "deltaMs": delta_ms, "timeMs": t_ms,
			}
		if t_ms - impact_ms <= mini(_dodge_window_ms, touch_ms) and impact_ms - t_ms <= dodge_reach_ms(impact_ms, prev_impact_ms):
			_good_ms = t_ms; good_lead_ms = impact_ms - t_ms
			return {
				"accepted": true, "lockedOut": false, "result": "DODGE",
				"apGain": 0, "breakEnemy": false, "deltaMs": delta_ms, "timeMs": t_ms,
			}
		_recover(t_ms, next_impact_ms); _lost_impact_ms = impact_ms
		return {
			"accepted": true, "lockedOut": false, "result": "MISS_WINDOW",
			"apGain": 0, "breakEnemy": false, "deltaMs": delta_ms, "timeMs": t_ms,
		}

	return {"accepted": false, "lockedOut": false, "result": "INVALID_ACTION", "apGain": 0, "breakEnemy": false}


func poll_enemy_hit(hits: Array, hit_idx: int, cue_sent: bool, strike_sent: bool, elapsed_ms: int, _parry_win_ms: int, dodge_win_ms: int, feint_sent: bool = false) -> Dictionary:
	if hit_idx >= hits.size():
		return {"done": true}
	var hit: Dictionary = hits[hit_idx]
	var impact_ms: int = int(hit.get("impactTimeMs", 0))
	var can_parry: bool = bool(hit.get("canParry", true))
	var prev_ms: int = int((hits[hit_idx - 1] as Dictionary).get("impactTimeMs", -1)) if hit_idx > 0 else -1
	var active_lead_ms: int = parry_reach_ms(impact_ms, prev_ms) if can_parry else dodge_reach_ms(impact_ms, prev_ms)   # the light comes as the window opens
	var fire_cue: bool = not cue_sent and elapsed_ms >= int(hit.get("telegraphCueMs", 0))
	var feint_off: int = int(hit.get("feintOffsetMs", 0))
	var fire_feint: bool = feint_off > 0 and not feint_sent and elapsed_ms >= maxi(0, impact_ms - feint_off)
	var fire_strike: bool = not strike_sent and elapsed_ms >= maxi(0, impact_ms - active_lead_ms)
	var late_ms: int = mini(dodge_win_ms, int(hit.get("lateMs", touch_ms)))   # how long a press after the blow still answers it; until then its damage waits
	var timed_out: bool = elapsed_ms > impact_ms + late_ms
	if timed_out and late_ms < dodge_win_ms: _spent_ms = impact_ms + dodge_win_ms
	return {
		"done": false,
		"hit": hit,
		"fireCue": fire_cue,
		"fireFeint": fire_feint,
		"fireStrikeFrame": fire_strike,
		"activeWindowMs": active_lead_ms + mini(touch_ms, dodge_win_ms),
		"canParry": can_parry,
		"timeToImpactMs": maxi(0, impact_ms - elapsed_ms),
		"timedOut": timed_out,
	}
