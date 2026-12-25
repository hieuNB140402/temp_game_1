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
## so pressing as the cue lights up often does. Never more than half the way back to the hit before, or a fast combo could be mashed through. Late presses gain nothing.
const DODGE_EARLY_MS: int = 80
const PERFECT_PARRY_WINDOW_MS: int = 60
const PERFECT_DODGE_WINDOW_MS: int = 85

var _combo_start_ms: int = 0
var _parry_window_ms: int = 120
var _dodge_window_ms: int = 200
var _lockout_until_ms: int = -1
var _lockout_len_ms: int = RECOVERY_MS
var _lost_impact_ms: int = -1    # the hit a slip has given away: it cannot be defended late, from the shortened recovery
var _good_ms: int = -100000      # the last good defence
var good_lead_ms: int = 0        # how long before its impact that one was pressed (the hero stays away until the blow is past)


func begin_enemy_combo(parry_window_ms: int, dodge_window_ms: int, start_time_ms: int = -1) -> void:
	_parry_window_ms = maxi(10, parry_window_ms)
	_dodge_window_ms = maxi(10, dodge_window_ms)
	_combo_start_ms = Time.get_ticks_msec() if start_time_ms < 0 else start_time_ms
	_lockout_until_ms = -1; _lost_impact_ms = -1; _good_ms = -100000


func get_elapsed_ms(now_ticks_ms: int = -1) -> int:
	var now: int = Time.get_ticks_msec() if now_ticks_ms < 0 else now_ticks_ms
	return maxi(0, now - _combo_start_ms)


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


func submit_defense_tap(action: String, hit_data: Dictionary, rel_time_ms: int = -1, next_impact_ms: int = -1, prev_impact_ms: int = -1) -> Dictionary:
	var t_ms: int = get_elapsed_ms() if rel_time_ms < 0 else rel_time_ms
	var impact_ms: int = int(hit_data.get("impactTimeMs", 0))
	var ignored: bool = t_ms - _good_ms < AFTER_MS and absi(t_ms - impact_ms) > _dodge_window_ms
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
		if delta_ms <= mini(PERFECT_PARRY_WINDOW_MS, _parry_window_ms):
			_good_ms = t_ms
			return {
				"accepted": true, "lockedOut": false, "result": "PERFECT_PARRY",
				"apGain": 2, "breakEnemy": true, "deltaMs": delta_ms, "timeMs": t_ms,
			}
		if delta_ms <= _parry_window_ms:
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
		if delta_ms <= PERFECT_DODGE_WINDOW_MS:
			_good_ms = t_ms; good_lead_ms = impact_ms - t_ms
			return {
				"accepted": true, "lockedOut": false, "result": "PERFECT_DODGE",
				"apGain": 1, "breakEnemy": false, "deltaMs": delta_ms, "timeMs": t_ms,
			}
		if delta_ms <= _dodge_window_ms or t_ms < impact_ms and delta_ms <= dodge_reach_ms(impact_ms, prev_impact_ms):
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


func poll_enemy_hit(hits: Array, hit_idx: int, cue_sent: bool, strike_sent: bool, elapsed_ms: int, parry_win_ms: int, dodge_win_ms: int, feint_sent: bool = false) -> Dictionary:
	if hit_idx >= hits.size():
		return {"done": true}
	var hit: Dictionary = hits[hit_idx]
	var impact_ms: int = int(hit.get("impactTimeMs", 0))
	var can_parry: bool = bool(hit.get("canParry", true))
	var active_lead_ms: int = parry_win_ms if can_parry else dodge_win_ms
	var fire_cue: bool = not cue_sent and elapsed_ms >= int(hit.get("telegraphCueMs", 0))
	var feint_off: int = int(hit.get("feintOffsetMs", 0))
	var fire_feint: bool = feint_off > 0 and not feint_sent and elapsed_ms >= maxi(0, impact_ms - feint_off)
	var fire_strike: bool = not strike_sent and elapsed_ms >= maxi(0, impact_ms - active_lead_ms)
	var timed_out: bool = elapsed_ms > impact_ms + dodge_win_ms
	return {
		"done": false,
		"hit": hit,
		"fireCue": fire_cue,
		"fireFeint": fire_feint,
		"fireStrikeFrame": fire_strike,
		"activeWindowMs": active_lead_ms * 2,
		"canParry": can_parry,
		"timeToImpactMs": maxi(0, impact_ms - elapsed_ms),
		"timedOut": timed_out,
	}
