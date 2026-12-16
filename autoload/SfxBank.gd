class_name SfxBank
extends RefCounted
## Resolves which sound a hero / skill event plays, from data/audio.json (see docs/ai_specs/04). Pure lookup, no audio playback (AudioManager plays).
## Order: heroes.<hero>.skills.<skill>.<event>, then heroes.<hero>.<event>, then defaults.<event>. "none" (or nothing defined) is silence.

const SILENT: String = "none"


## The sound key for an event: a string key, or "none". A list value picks one entry at random. `skill_id` may be empty for hero-level events.
static func sound_key(map: Dictionary, hero_id: String, skill_id: String, event: String) -> String:
	var heroes: Dictionary = map.get("heroes", {}) as Dictionary
	var hero: Dictionary = heroes.get(hero_id, {}) as Dictionary
	var skill: Dictionary = (hero.get("skills", {}) as Dictionary).get(skill_id, {}) as Dictionary
	for source: Dictionary in [skill, hero, map.get("defaults", {}) as Dictionary]:
		if source.has(event):
			return _pick(source[event])
	return SILENT


## The `sounds` entry of a key ({file, volumeDb, delayMs, pitchVariance}); empty for a built-in SFX name or "none".
static func entry(map: Dictionary, key: String) -> Dictionary:
	return (map.get("sounds", {}) as Dictionary).get(key, {}) as Dictionary


static func is_silent(key: String) -> bool:
	return key.is_empty() or key == SILENT


static func _pick(value: Variant) -> String:
	if value is Array:
		var list: Array = value as Array
		return SILENT if list.is_empty() else str(list[randi() % list.size()])
	return str(value)
