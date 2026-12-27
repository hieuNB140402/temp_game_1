class_name HeroEdge
extends RefCounted
## Where a thrown thing meets the hero: at the edge of his body on the side it comes from, never at his middle line (spec 04, "When a blow counts").
## EDGE: from his place to that edge at the height of the chest (pt), read off tools/rig/hero_edge_shot.gd; a shield counts, a sword or a flame held out does not.
const EDGE: Dictionary = {"hero_aldric_veyr": 90.0, "hero_hellfire_samurai": 60.0, "hero_althea_cineris": 50.0, "hero_valeria_veyr": 65.0}
const USUAL: float = 60.0


## The end of a flight from `from` to the point `chest` inside `hero`: on the same line, the body's edge short of it.
static func stop(hero: UnitActor, from: Vector2, chest: Vector2) -> Vector2:
	var way: Vector2 = chest - from
	return chest - way.normalized() * minf(float(EDGE.get(hero.unit_id, USUAL)), way.length() * 0.5)


var _blow: Array = []   # [turn, hit, how far short of his middle line the last throw ended]


## A throw of blow `idx` in turn `serial`: where it ends. The bursts of the same blow follow it there (short_of).
func throw_at(serial: int, idx: int, hero: UnitActor, from: Vector2, chest: Vector2) -> Vector2:
	var end: Vector2 = stop(hero, from, chest)
	_blow = [serial, idx, end - chest]
	return end


func short_of(serial: int, idx: int) -> Vector2:
	return _blow[2] as Vector2 if _blow.size() == 3 and int(_blow[0]) == serial and int(_blow[1]) == idx else Vector2.ZERO


## One arrow from the bow to its end (the Sunpiercer, Task 20.183): "past": s lets a throw fly on for s seconds beyond its place, as fast as before. When the blow is settled and the throw is cut, an "on" effect with
## "at": "cut" takes over exactly where it was, turned as it was, and "go": s carries it on along the same line at the same speed.
var parried: Array = []   # [serial, hit index] of the last blow he parried
var cut_at: Vector2 = Vector2.ZERO
var _way: Vector2 = Vector2.ZERO   # pt a second
var _turn: float = 0.0


static func past(d: Dictionary, pos: Vector2, opts: Dictionary) -> void:
	var sec: float = float(d.get("past", 0.0))
	if sec <= 0.0: return
	var travel: float = float(opts["travel"])
	opts["to"] = pos + ((opts["to"] as Vector2) - pos) * (travel + sec) / travel
	opts["travel"] = travel + sec
	opts["life"] = travel + sec


static func mark(spr: Node2D, pos: Vector2, opts: Dictionary) -> void:
	if spr != null and opts.has("to"): spr.set_meta("way", ((opts["to"] as Vector2) - pos) / float(opts["travel"])); spr.set_meta("turn", float(opts["rot"]))


## The blow is settled; true when he parried it.
func answered(serial: int, idx: int, result: String) -> bool:
	if result.contains("PARRY"): parried = [serial, idx]
	return result.contains("PARRY")


func cut(spr: Node2D) -> void:
	if spr.has_meta("way"): cut_at = spr.global_position; _way = spr.get_meta("way") as Vector2; _turn = float(spr.get_meta("turn"))


func carry(d: Dictionary, pos: Vector2, opts: Dictionary) -> void:
	opts["rot"] = _turn
	if d.has("go"): opts["to"] = pos + _way * float(d["go"]); opts["travel"] = float(d["go"]); opts["life"] = float(d["go"])
