extends Node
## Encrypted offline persistence, SHA-256 integrity verification, and anti-time-cheat.

const DEFAULT_SAVE_PATH: String = "user://save_data.dat"
## 2 = the redesign of 2026-12-21 (hero ranks, gear ranks, no IAP): an older save is not migrated, it is replaced by a fresh one.
const SCHEMA_VERSION: int = 2
const SECONDS_PER_DAY: int = 86400
const _SALT_KEY: String = "BP_DF_2026_AES_KEY_V1_9f8e7d"

var save_path: String = DEFAULT_SAVE_PATH
var data: Dictionary = {}
var _is_loaded: bool = false
var _last_tamper_detected: bool = false


func _ready() -> void:
	_ensure_loaded()
	FrameRate.apply(data)   # the player's 30 / 60 fps cap (settings.fps)
	Loc.set_language(Loc.saved(data))   # settings.language ("en" or "vi"), before any screen is built


func _ensure_loaded() -> void:
	if not _is_loaded:
		load_game()


func get_now_unix(override_ts: int = -1) -> int:
	if override_ts >= 0:
		return override_ts
	return int(Time.get_unix_time_from_system())


func create_default_save(now_ts: int = -1) -> Dictionary:
	var now: int = get_now_unix(now_ts)
	return {
		"schemaVersion": SCHEMA_VERSION,
		"antiCheat": {
			"maxTimestampEverSeen": now,
			"lastServerSyncedTimestamp": 0,
			"clockTampered": false,
		},
		"currencies": Economy.start_wallet(),   # data/economy.json startWallet
		"skillTree": {},
		"migrations": {SaveMigration.STARTERS_MARK: true},
		"progression": {
			"highestChapter": 1,
			"highestStage": 1,
			"selectedChapter": 1,
			"selectedStage": 1,
			"clearedStages": {},
		},
		"roster": {
			"selectedHeroId": "hero_aldric_veyr",
			"unlockedHeroes": ["hero_aldric_veyr"],
			"heroTrial": {
				"heroId": "",
				"expiresAt": 0,
			},
			"worn": {"WEAPON": "", "ARMOR": "", "RING": "", "TALISMAN": ""},   # one set of gear for every hero
		},
		"inventory": [],
		"archive": {"met": [], "kills": {}, "wins": {}, "claimed": {}, "stats": {}},   # ArchiveBook: enemies met and beaten, fights won per hero, milestones paid, lifetime counts
		"relics": {"owned": {}, "worn": []},   # RelicVault: {id: level} and the id per slot, one set for every hero
		"abyss": {"bestFloor": 0, "claimed": [], "runs": 0},   # Endless Abyss (AbyssRun): highest floor cleared, first-clear rewards taken
		"cursed": {"marks": {}, "last": []},   # Cursed Expedition (CursedRun): best Curse count per stage "ch:st", the last pick
		"trial": {"week": -100000, "cleared": [], "claimed": [], "losses": 0, "ads": 0, "earned": {}, "best": 0},   # Trial Tower (TrialRun): this week's record
		"treasure": {"day": "", "used": 0, "ads": 0, "maps": 0, "cleared": 0, "run": {}},   # Treasure Hunt (TreasureRun): today's maps, the map in progress
		"pityCounters": {
			"box_standard": 0,
			"box_golden": 0,
		},
		"afkRewards": {
			"lastClaimTimestamp": now,
			"fastForwardUsedToday": 0,
			"lastFastForwardDayKey": "",
		},
		"dailyLogin": {
			"currentDay": 1,
			"lastClaimDayKey": "",
			"lastClaimTimestamp": 0, "total": -1, "calendars": 0, "milestones": 0,   # days claimed ever (-1: an older save, counted from currentDay), calendars finished, milestone gifts taken
		},
		"dailyTasks": {"day": "", "ids": [], "counts": {}, "claimed": []},   # DailyTasks: today's tasks, how far they are, the chests opened
		"adMilestones": {
			"dailyDayKey": "", "dailyShopClaims": {},
			"weeklyAdsWatched": 0, "weeklyResetTimestamp": now,
			"claimedWeeklyTiers": [], "boxAdHistory": {},
			"upgradeReliefDayKey": "", "upgradeReliefUsedToday": 0,
		},
		"settings": {"musicVolume": 1.0, "sfxVolume": 1.0, "fps": FrameRate.DEFAULT, "language": "en"},
	}


func load_game(now_ts: int = -1) -> bool:
	_is_loaded = true
	if not FileAccess.file_exists(save_path):
		data = create_default_save(now_ts)
		save_game(now_ts)
		return true

	var file: FileAccess = FileAccess.open_encrypted_with_pass(save_path, FileAccess.READ, _get_passphrase())
	if file == null:
		push_warning("SaveManager: failed to open encrypted save (%s); resetting default." % error_string(FileAccess.get_open_error()))
		data = create_default_save(now_ts)
		save_game(now_ts)
		return false

	var raw_text: String = file.get_as_text()
	file.close()

	var outer_json: JSON = JSON.new()
	if outer_json.parse(raw_text) != OK or typeof(outer_json.data) != TYPE_DICTIONARY:
		push_warning("SaveManager: corrupted envelope JSON; resetting default.")
		data = create_default_save(now_ts)
		return false

	var envelope: Dictionary = outer_json.data
	var payload_str: String = str(envelope.get("payload_json", ""))
	var stored_hash: String = str(envelope.get("sha256", ""))
	if payload_str.is_empty() or payload_str.sha256_text() != stored_hash:
		push_warning("SaveManager: SHA-256 checksum mismatch; resetting default.")
		data = create_default_save(now_ts)
		return false

	var inner_json: JSON = JSON.new()
	if inner_json.parse(payload_str) != OK or typeof(inner_json.data) != TYPE_DICTIONARY:
		push_warning("SaveManager: inner payload invalid; resetting default.")
		data = create_default_save(now_ts)
		return false

	if int((inner_json.data as Dictionary).get("schemaVersion", 0)) != SCHEMA_VERSION:
		push_warning("SaveManager: save schema %s is not %d; starting a fresh save (no migration)." % [str((inner_json.data as Dictionary).get("schemaVersion", 0)), SCHEMA_VERSION])
		data = create_default_save(now_ts)
		save_game(now_ts)
		return false
	SaveMigration.keep_old_starters(inner_json.data as Dictionary)   # before the defaults, which carry its mark
	data = SaveMigration.rename_gear(_merge_defaults(inner_json.data, create_default_save(now_ts))) as Dictionary
	_sync_free_heroes(now_ts)
	evaluate_clock_integrity(now_ts)
	return true


func _sync_free_heroes(now_ts: int = -1) -> void:
	var dm: Node = get_tree().root.get_node_or_null("DataManager") if get_tree() != null else null
	if dm == null:
		return
	SaveMigration.sync_roster(data, dm, get_now_unix(now_ts))
	SaveMigration.open_next_stage(data, dm)


## Ends a hero trial whose time is up (the ad's free play of a locked hero): true when one ended. See SaveMigration.expire_trial.
func expire_hero_trial(now_ts: int = -1) -> bool:
	_ensure_loaded()
	var ended: bool = SaveMigration.expire_trial(data, get_now_unix(now_ts))
	if ended:
		save_game(now_ts)
	return ended


func save_game(now_ts: int = -1) -> bool:
	_ensure_loaded()
	evaluate_clock_integrity(now_ts)
	var payload_str: String = JSON.stringify(data, "", true)
	var envelope: Dictionary = {
		"payload_json": payload_str,
		"sha256": payload_str.sha256_text(),
	}
	var file: FileAccess = FileAccess.open_encrypted_with_pass(save_path, FileAccess.WRITE, _get_passphrase())
	if file == null:
		push_error("SaveManager: unable to write encrypted save (%s)" % error_string(FileAccess.get_open_error()))
		return false
	file.store_string(JSON.stringify(envelope))
	file.close()
	return true


func reset_save(now_ts: int = -1) -> void:
	data = create_default_save(now_ts)
	_is_loaded = true
	_last_tamper_detected = false
	save_game(now_ts)
	EventBus.currencies_updated.emit(get_currencies())


func evaluate_clock_integrity(now_ts: int = -1) -> bool:
	_ensure_loaded()
	var now: int = get_now_unix(now_ts)
	var anti_cheat: Dictionary = data.get("antiCheat", {})
	var max_seen: int = int(anti_cheat.get("maxTimestampEverSeen", 0))
	if now < max_seen:
		anti_cheat["clockTampered"] = true
		data["antiCheat"] = anti_cheat
		_last_tamper_detected = true
		return false
	anti_cheat["maxTimestampEverSeen"] = now
	anti_cheat["clockTampered"] = false
	data["antiCheat"] = anti_cheat
	_last_tamper_detected = false
	return true


func is_clock_tampered(now_ts: int = -1) -> bool:
	return not evaluate_clock_integrity(now_ts)


func get_afk_elapsed_seconds(now_ts: int = -1) -> int:
	_ensure_loaded()
	if not evaluate_clock_integrity(now_ts):
		return 0
	var now: int = get_now_unix(now_ts)
	var afk: Dictionary = data.get("afkRewards", {})
	var last_claim: int = int(afk.get("lastClaimTimestamp", now))
	var elapsed: int = maxi(0, now - last_claim)
	return mini(elapsed, Economy.afk_max_seconds())


func can_advance_daily_login(now_ts: int = -1) -> bool:
	_ensure_loaded()
	if not evaluate_clock_integrity(now_ts):
		return false
	var now: int = get_now_unix(now_ts)
	var day_key: String = get_day_key(now)
	var daily: Dictionary = data.get("dailyLogin", {})
	return str(daily.get("lastClaimDayKey", "")) != day_key


## The day `unix_ts` falls on, in device time (GameClock: 00:00 local, never going back).
func get_day_key(unix_ts: int) -> String: return GameClock.day_key(unix_ts, data)


func get_currencies() -> Dictionary:
	_ensure_loaded()
	return data.get("currencies", {}).duplicate(true)


func get_currency(key: String) -> int:
	_ensure_loaded()
	return int(data.get("currencies", {}).get(key, 0))


func add_currency(key: String, amount: int, auto_save: bool = true) -> void:
	_ensure_loaded()
	if amount <= 0:
		return
	var currencies: Dictionary = data.get("currencies", {})
	currencies[key] = int(currencies.get(key, 0)) + amount
	data["currencies"] = currencies
	EventBus.currencies_updated.emit(get_currencies())
	if auto_save:
		save_game()


func spend_currency(key: String, amount: int, auto_save: bool = true) -> bool:
	_ensure_loaded()
	if amount < 0:
		return false
	var currencies: Dictionary = data.get("currencies", {})
	var current: int = int(currencies.get(key, 0))
	if current < amount:
		return false
	currencies[key] = current - amount
	data["currencies"] = currencies
	EventBus.currencies_updated.emit(get_currencies())
	if auto_save:
		save_game()
	return true


func sync_server_timestamp(server_ts: int) -> void:
	_ensure_loaded()
	if server_ts <= 0:
		return
	var anti_cheat: Dictionary = data.get("antiCheat", {})
	anti_cheat["lastServerSyncedTimestamp"] = server_ts
	var max_seen: int = int(anti_cheat.get("maxTimestampEverSeen", 0))
	if server_ts > max_seen:
		anti_cheat["maxTimestampEverSeen"] = server_ts
	data["antiCheat"] = anti_cheat


func _get_passphrase() -> String:
	return _SALT_KEY + "_" + OS.get_unique_id()


func _merge_defaults(loaded: Dictionary, defaults: Dictionary) -> Dictionary:
	var merged: Dictionary = defaults.duplicate(true)
	for key: Variant in loaded.keys():
		var val: Variant = loaded[key]
		if merged.has(key) and typeof(merged[key]) == TYPE_DICTIONARY and typeof(val) == TYPE_DICTIONARY:
			merged[key] = _merge_defaults(val, merged[key])
		else:
			merged[key] = val
	return merged
