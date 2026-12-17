class_name SfxBank
extends RefCounted
## Resolves which sound a hero / skill event plays, from data/audio.json (see docs/ai_specs/04). Pure lookup, no audio playback (AudioManager plays).
## Order: heroes.<hero>.skills.<skill>.<event>, then heroes.<hero>.<event>, then defaults.<event>. "none" (or nothing defined) is silence.

const SILENT: String = "none"


## The sound key for an event: a string key, or "none". A list value picks one entry at random; a layered value gives its first layer's key. `skill_id` may be empty for hero-level events.
static func sound_key(map: Dictionary, hero_id: String, skill_id: String, event: String) -> String:
	var layer_list: Array = layers(map, hero_id, skill_id, event)
	return SILENT if layer_list.is_empty() else str((layer_list[0] as Dictionary)["key"])


## Everything an event plays: [{key, delayMs, volumeDb}], empty for silence. A value is a key, a list of keys (one at random), "none", or {"layers": [{key | [keys], delayMs, volumeDb}, ...]}:
## several sounds on one timeline (three cuts, five pillars...), each `delayMs` counted from the event.
static func layers(map: Dictionary, hero_id: String, skill_id: String, event: String) -> Array:
	var heroes: Dictionary = map.get("heroes", {}) as Dictionary
	var hero: Dictionary = heroes.get(hero_id, {}) as Dictionary
	var skill: Dictionary = (hero.get("skills", {}) as Dictionary).get(skill_id, {}) as Dictionary
	var out: Array = []
	for source: Dictionary in [skill, hero, map.get("defaults", {}) as Dictionary]:
		if not source.has(event):
			continue
		var value: Variant = source[event]
		var entries: Array = ((value as Dictionary).get("layers", []) as Array) if value is Dictionary else [{"key": value}]
		for item: Variant in entries:
			var layer: Dictionary = item as Dictionary
			var key: String = _pick(layer.get("key", SILENT))
			if not is_silent(key):
				out.append({"key": key, "delayMs": maxi(0, int(layer.get("delayMs", 0))), "volumeDb": float(layer.get("volumeDb", 0.0))})
		return out
	return out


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
