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
