class_name FrameRate
extends RefCounted
## The frame-rate cap the player picks in Settings: 30 or 60 fps (save settings.fps, default 60 since 2026-12-24:
## a fight at 30 shows about one picture in four off the beat on the Pixel 3, at 60 nearly none). A save written before the player ever chose holds the old
## default, 30: only a rate he picked himself counts ("fpsChosen").
## SaveManager applies it once the save is loaded; the Settings dialog applies it again when the player changes it.
## Headless runs (tests, sims, the desktop bot with --fixed-fps) are never capped, so they still run as fast as they can.
## The on-device autoplay bot locks 60 fps: the approved performance budgets were set at 60 fps on a 60 Hz phone.

const CHOICES: Array[int] = [30, 60]
const DEFAULT: int = 60

static var locked: int = 0   # > 0: this rate wins over the player's (the on-device autoplay bot)


## A saved value made safe: anything but 30 or 60 becomes the default.
static func sanitize(value: Variant) -> int:
	var v: int = int(value) if (value is int or value is float) else DEFAULT
	return v if CHOICES.has(v) else DEFAULT


## The player's rate in a save: what he picked, else the default.
static func saved(save_data: Dictionary) -> int:
	var st: Variant = save_data.get("settings", {})
	return sanitize((st as Dictionary).get("fps", DEFAULT)) if st is Dictionary and bool((st as Dictionary).get("fpsChosen", false)) else DEFAULT


## The cap the engine runs at: the bot's lock, else the player's rate.
static func target(save_data: Dictionary) -> int:
	return locked if locked > 0 else saved(save_data)


## What the engine is told. On Android the pictures are timed by the screen (Android Frame Pacing), and a phone's 60 Hz is rarely exactly 60: a cap of 30
## drifted against it and one picture in four stayed 16 or 50 ms instead of 33. A cap a little above lets the screen alone set the beat (30 > 32, 60 > 64).
static func cap(rate: int, paced: bool) -> int:
	return rate + roundi(float(rate) / 15.0) if paced else rate


static func apply(save_data: Dictionary) -> void:
	if DisplayServer.get_name() == "headless":
		return
	Engine.max_fps = cap(target(save_data), OS.get_name() == "Android")


## The Settings choice: store it in the save, write the save, apply it now.
static func choose(save_manager: Node, value: int) -> void:
	var data: Dictionary = save_manager.get("data") as Dictionary
	var st: Dictionary = data.get("settings", {}) as Dictionary if data.get("settings", {}) is Dictionary else {}
	st["fps"] = sanitize(value)
	st["fpsChosen"] = true
	data["settings"] = st
	save_manager.call("save_game")
	apply(data)


static func lock(value: int, save_data: Dictionary) -> void:
	locked = value
	apply(save_data)
