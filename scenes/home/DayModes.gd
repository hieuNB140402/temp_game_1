class_name DayModes
extends RefCounted
## What is left to do today in the modes that come back by themselves (the Treasure Hunt's maps, the Bounties, the Trial Tower's tries). The
## numbers are the modes' own (TreasureRun, BountyRun, TrialRun); nothing is stored here. The MODES tile of Home shows the sum.

const RENEWS: Array[String] = ["TREASURE", "BOUNTY", "TRIAL"]


## How many of `mode` are left: -1 while it is locked.
static func left(mode: String) -> int:
	if not ModeCatalog.is_open(mode): return -1
	match mode:
		"TREASURE": return TreasureRun.maps_left() + (1 if TreasureRun.in_progress() else 0)
		"BOUNTY": return BountyRun.count() - BountyRun.claimed_count()
		"TRIAL": return 0 if TrialRun.next_floor() > TrialRun.floors() else maxi(0, TrialRun.tries_left())
	return 0


static func all_left() -> int:
	var n: int = 0
	for mode: String in RENEWS: n += maxi(0, left(mode))
	return n


## While every mode is shut, the stage that opens the first of them ("1-5"); "" once one is open.
static func first_lock() -> String:
	var at: String = ""
	var best: int = 0
	for mode: String in (ModeCatalog.cfg().get("unlocks", {}) as Dictionary):
		if ModeCatalog.is_open(mode): return ""
		var s: String = stage_of(mode)
		var n: int = int(s.get_slice("-", 0)) * 100 + int(s.get_slice("-", 1))
		if at.is_empty() or n < best: at = s; best = n
	return at


## The stage that opens a mode, "1-5".
static func stage_of(mode: String) -> String:
	return str(((ModeCatalog.cfg().get("unlocks", {}) as Dictionary).get(mode, {}) as Dictionary).get("stage", "")).replace(":", "-")
