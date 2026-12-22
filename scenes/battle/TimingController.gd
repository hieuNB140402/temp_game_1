class_name TimingController
extends RefCounted
## Millisecond-accurate evaluation for Perfect Parry, Parry, Dodge, Delayed Feints, and the recovery after a defence that met nothing.

## A dodge or a parry is a whole move (like Clair Obscur: Expedition 33): pressed at the wrong moment it plays out and the hero must recover before the
## next one. A press while recovering starts the recovery again, so mashing never defends (at 250 ms and no restart, blind tapping defended 80 to 100%).
const RECOVERY_MS: int = 600
const PERFECT_PARRY_WINDOW_MS: int = 60
const PERFECT_DODGE_WINDOW_MS: int = 85

var _combo_start_ms: int = 0
var _parry_window_ms: int = 120
var _dodge_window_ms: int = 200
var _lockout_until_ms: int = -1


func begin_enemy_combo(parry_window_ms: int, dodge_window_ms: int, start_time_ms: int = -1) -> void:
	_parry_window_ms = maxi(10, parry_window_ms)
	_dodge_window_ms = maxi(10, dodge_window_ms)
	_combo_start_ms = Time.get_ticks_msec() if start_time_ms < 0 else start_time_ms
	_lockout_until_ms = -1


func get_elapsed_ms(now_ticks_ms: int = -1) -> int:
	var now: int = Time.get_ticks_msec() if now_ticks_ms < 0 else now_ticks_ms
	return maxi(0, now - _combo_start_ms)


func is_locked_out(rel_time_ms: int) -> bool:
	return _lockout_until_ms >= 0 and rel_time_ms < _lockout_until_ms


## How much of the recovery is left at `rel_time_ms`: 1 just after the missed press, 0 when the hero can defend again.
func recovery_left(rel_time_ms: int) -> float:
	return clampf(float(_lockout_until_ms - rel_time_ms) / float(RECOVERY_MS), 0.0, 1.0) if _lockout_until_ms >= 0 else 0.0


func submit_defense_tap(action: String, hit_data: Dictionary, rel_time_ms: int = -1) -> Dictionary:
	var t_ms: int = get_elapsed_ms() if rel_time_ms < 0 else rel_time_ms
	if is_locked_out(t_ms):
		_lockout_until_ms = t_ms + RECOVERY_MS
		return {
			"accepted": false, "lockedOut": true, "result": "LOCKED_OUT",
			"apGain": 0, "breakEnemy": false, "timeMs": t_ms,
		}

	var impact_ms: int = int(hit_data.get("impactTimeMs", 0))
	var delta_ms: int = absi(t_ms - impact_ms)
	var can_parry: bool = bool(hit_data.get("canParry", true))
	var can_dodge: bool = bool(hit_data.get("canDodge", true))

	if action == "PARRY":
		if not can_parry:
			_lockout_until_ms = t_ms + RECOVERY_MS
			return {
				"accepted": true, "lockedOut": false, "result": "HIT",
				"reason": "UNBLOCKABLE", "apGain": 0, "breakEnemy": false,
				"deltaMs": delta_ms, "timeMs": t_ms,
			}
		if delta_ms <= mini(PERFECT_PARRY_WINDOW_MS, _parry_window_ms):
			return {
				"accepted": true, "lockedOut": false, "result": "PERFECT_PARRY",
				"apGain": 2, "breakEnemy": true, "deltaMs": delta_ms, "timeMs": t_ms,
			}
		if delta_ms <= _parry_window_ms:
			return {
				"accepted": true, "lockedOut": false, "result": "PARRY",
				"apGain": 1, "breakEnemy": true, "deltaMs": delta_ms, "timeMs": t_ms,
			}
		_lockout_until_ms = t_ms + RECOVERY_MS
		return {
			"accepted": true, "lockedOut": false, "result": "MISS_WINDOW",
			"apGain": 0, "breakEnemy": false, "deltaMs": delta_ms, "timeMs": t_ms,
		}

	if action == "DODGE":
		if not can_dodge:
			_lockout_until_ms = t_ms + RECOVERY_MS
			return {
				"accepted": true, "lockedOut": false, "result": "HIT",
				"reason": "UNDODGEABLE", "apGain": 0, "breakEnemy": false,
				"deltaMs": delta_ms, "timeMs": t_ms,
			}
		if delta_ms <= PERFECT_DODGE_WINDOW_MS:
			return {
				"accepted": true, "lockedOut": false, "result": "PERFECT_DODGE",
				"apGain": 1, "breakEnemy": false, "deltaMs": delta_ms, "timeMs": t_ms,
			}
		if delta_ms <= _dodge_window_ms:
			return {
				"accepted": true, "lockedOut": false, "result": "DODGE",
				"apGain": 0, "breakEnemy": false, "deltaMs": delta_ms, "timeMs": t_ms,
			}
		_lockout_until_ms = t_ms + RECOVERY_MS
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
