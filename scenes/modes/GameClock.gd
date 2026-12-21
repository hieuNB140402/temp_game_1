class_name GameClock
extends RefCounted
## The game's one calendar (owner, 2026-12-18): a day starts at 00:00 device time and a week on Monday 00:00. Daily Login, quests,
## the daily limits, Treasure Hunt and the Trial Tower all turn on it. The day key never goes back (the save's `antiCheat.maxDayKey`):
## moving the clock or the time zone west cannot replay a day.

const DAY: int = 86400
const WEEK: int = 604800
const MONDAY0: int = 345600   # 1970-01-05 00:00, a Monday, in seconds after the epoch

static var tz_override: int = -100000   # tests: the device's UTC offset in minutes


static func offset_sec() -> int:
	return (tz_override if tz_override > -100000 else int(Time.get_time_zone_from_system().get("bias", 0))) * 60


## Seconds after the epoch as the wall clock reads them (the UTC offset added).
static func local(unix_ts: int) -> int: return unix_ts + offset_sec()
static func day_index(unix_ts: int) -> int: return floori(float(local(unix_ts)) / float(DAY))
static func week_index(unix_ts: int) -> int: return floori(float(local(unix_ts) - MONDAY0) / float(WEEK))
static func next_day_in(unix_ts: int) -> int: return (day_index(unix_ts) + 1) * DAY - local(unix_ts)
static func next_week_in(unix_ts: int) -> int: return MONDAY0 + (week_index(unix_ts) + 1) * WEEK - local(unix_ts)


## "2026-12-18" for `unix_ts` in device time, never earlier than the latest key seen in `save` (SaveManager.data).
static func day_key(unix_ts: int, save: Dictionary = {}) -> String:
	var dt: Dictionary = Time.get_date_dict_from_unix_time(local(unix_ts))
	var key: String = "%04d-%02d-%02d" % [int(dt.get("year", 1970)), int(dt.get("month", 1)), int(dt.get("day", 1))]
	if typeof(save.get("antiCheat")) != TYPE_DICTIONARY: return key
	var ac: Dictionary = save["antiCheat"] as Dictionary
	if key < str(ac.get("maxDayKey", "")): return str(ac["maxDayKey"])
	ac["maxDayKey"] = key
	return key


## "3D 4H", "5H 12M", "9M".
static func span_text(secs: int) -> String:
	var s: int = maxi(0, secs)
	if s >= DAY: return Loc.t("%dD %dH") % [s / DAY, (s % DAY) / 3600]
	if s >= 3600: return Loc.t("%dH %dM") % [s / 3600, (s % 3600) / 60]
	return Loc.t("%dM") % maxi(1, s / 60)
