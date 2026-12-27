class_name EnemyMoveDirector
extends Node
## The HUD side of EnemyMoves: an enemy rig's attack clips started on time, how the enemy closes in, the hero thrown back by a push,
## and the hero kept behind the enemy while it answers U Minh Bộ (a reaction). A child of BattleHUD.
## Each hit may name a rig clip ("clip"; the attack's "clip" stands for the first hit). The clip's blow lands at RigView.hit_time, so
## it starts at (telegraph hold + the hit's impact) - hit / speed: the blow meets the FSM's impact, Frenzy included (EnemyMoves.shaped).
## Every hit clip keeps its own schedule, so a parry recoil in the middle of a combo does not stop the next one.
## hit "waveMs": a shockwave (EnemyWave) leaves the rig point "waveFrom" (default "mouth") that long before the blow and reaches the hero with it.
## approach (attack): "walk" (default) slides in during the cue; "dash" holds still, then rushes in just before the strike (a feint
## jerks forward at the feint time first); "none" stays put. "reach" (px) overrides how close he comes (rig.json "reach": a cleaver's length;
## a claw or the horns need less). "push" (px): the hero is thrown back by the hit, or slides back on a dodge; negative pulls him in on a hit.
## "path" (a flyer, the Skullbeak): the way across is written out, "path" [[s from the impact, px from the hero], ...] (the height is in the clip). A parry
## rocks it, and it finds its line again within CATCH_SEC, so the next blow still comes from where it should. Its first hit begins with the wind-up ("early").
## "march": he runs in on his own feet (the Gargoyle): the clip plants the feet, "march" [[s from the impact (negative), share of the way], ...] carries the body.
## With "early" (Malvok's heavy steps) the walk may begin as soon as the wind-up does, before the cue.
## A hit's own "approach" / "reach" / "push" override the attack's (Veyrath's gusts stay put, his dive dashes in).
## Frenzy (enemy "frenzy": {phase}): from that phase on, the rig's smears burn blood red (EnemyRigFx.frenzy).
## hit "fx": [{"id", "at", "t", "dx", "dy", "rot", "flip", "px", "additive", "speed"}]: pixel sheets (FxFlip; an enemy's own are full res:// folders)
## played `t` s from the hit's impact (negative: before it) whatever the defence, at "hero_chest" (default), "hero_ground" or a rig point.
## An entry with "flare": colour (and "size") is a cross glint there instead (VfxKit.flare: a blade catching the light); "shake": [px, s] shakes the screen
## (with "stop": s, a hit-stop as well: Vaelor's Trảm Trọng Lực); "ghosts": n leaves n dark after-images behind him. A projectile (the Kobold Mage's fireballs): "to" (a place as "at") + "travel" (s)
## carries the sheet there ("behind": true draws the sheet behind the hero, the far layer of an effect with depth), "stays": true lets it play although an early press has settled the hit, "aim" turns it along its flight (the sheet drawn flying left), "loop" + "life" (s) keep a looping sheet that long.

const DASH_SEC: float = 0.16
const CATCH_SEC: float = 0.28
const HOME_AFTER_SEC: float = 0.45   # the hero's hop clear of the reaction (_on_defense) plays out before he steps home through the shadows

var hud: BattleHUD
var _met: HeroEdge = HeroEdge.new()   # where thrown things meet the hero
var _serial: int = 0
var _hits: Array = []   # the hits of the attack that began last (the FSM already holds the next one once the last is settled)
var _cut: Array = []   # [hit index, sprite]: effects with "until": "defence" (the Lantern Warlock's imps) go the moment their hit is settled, an "on" effect takes over
var _behind: bool = false   # the hero stands behind the enemy (U Minh Bộ) until the reaction is over
var _behind_x: float = 0.0
var _clock: FightClock = FightClock.new()   # clips and effects on their way; _path_t0: the impact of the hit whose path runs
var _path_t0: float = 0.0


func setup(owner_hud: BattleHUD) -> void:
	hud = owner_hud
	var bus: Node = owner_hud.get_tree().root.get_node("EventBus")
	bus.connect("defense_resolved", _on_defense)
	bus.connect("enemy_reaction", _on_reaction)
	bus.connect("enemy_phase_changed", _on_phase)
	bus.connect("enemy_form_changing", func(clip: String) -> void: if hud.enemy_actor.rig_view() != null: hud.enemy_actor.play_clip(clip, 1.0))
	bus.connect("enemy_staggered", func(on: bool) -> void: if on: _cut_until(99))


## On ENEMY_TELEGRAPH: schedules the hit clips; false when the attack has none (the HUD then shows the generic telegraph pose).
func begin() -> bool:
	_serial += 1
	var fsm: BattleFSM = hud.fsm
	var rv: RigView = hud.enemy_actor.rig_view()
	if rv == null: return false
	var atk: Dictionary = fsm.active_attack
	var spd: float = float(atk.get("speed", 1.0))
	var hold: float = float(fsm.moves.hold_ms(fsm))
	var hits: Array = atk.get("hits", [])
	_hits = hits
	hud.enemy_actor.remove_meta(&"regain"); hud.enemy_actor.remove_meta(&"goal")
	var any: bool = false
	for i: int in range(hits.size()):
		var hit: Dictionary = hits[i] as Dictionary
		var clip: String = str(hit.get("clip", atk.get("clip", "") if i == 0 else ""))
		if not clip.is_empty() and rv.rig.has_anim(clip):
			any = true
			var at: float = (hold + float(hit.get("impactTimeMs", 0))) / 1000.0 - rv.hit_time(clip) / spd
			if at <= 0.005: hud.enemy_actor.play_clip(clip, spd)
			else: _clock.after(at, _start.bind(_serial, i, clip, spd))
		elif i == 0: continue   # no clip for the attack: the generic telegraph pose, no rig effects
		for fx: Variant in hit.get("fx", []):
			if (fx as Dictionary).has("on"): continue   # waits for the defence (_on_defense)
			# a later hit inside one long clip (the Kobold Mage's volley) still has its own effects
			var t_fx: float = (hold + float(hit.get("impactTimeMs", 0))) / 1000.0 + float((fx as Dictionary).get("t", 0.0)) / spd
			_clock.after(maxf(0.01, t_fx), _fx.bind(_serial, i, fx as Dictionary))
		var wave: float = float(hit.get("waveMs", 0)) / 1000.0 / spd
		if wave > 0.0:   # a roar's shockwave leaves the mouth `waveMs` before the blow and reaches the hero as it lands
			var t_imp: float = (hold + float(hit.get("impactTimeMs", 0))) / 1000.0
			_clock.after(maxf(0.01, t_imp - wave), _wave.bind(_serial, i, str(hit.get("waveFrom", "mouth")), wave))
	var first: Dictionary = hits[0] as Dictionary if not hits.is_empty() else {}
	if any and bool(first.get("early", false)):   # the walk starts with the wind-up, not at the cue
		var actor: UnitActor = hud.enemy_actor; var tw: Tween = actor.create_tween()
		actor.adopt_action_tween(tw); UnitStance.stop_slide(actor)
		if str(first.get("approach", atk.get("approach", "walk"))) == "none": tw.tween_property(actor, "position", actor._home_pos, 0.25)   # he strikes from his place: the hero's skill may have pushed him off it
		elif first.has("path"): _path(first, -(hold + float(first.get("impactTimeMs", 0))) / 1000.0)
		else: _march(tw, actor, first, _hero_x() + float(first.get("reach", atk.get("reach", rv.rig.meta.get("reach", 145.0)))), (hold + float(first.get("impactTimeMs", 0))) / 1000.0)
	return any


func _march(tw: Tween, actor: UnitActor, hit: Dictionary, target: float, tti: float) -> void:
	actor.set_meta(&"goal", target)   # parried while still on his way, he ends there (UnitStance.knock)
	var from: float = actor.position.x
	var clock: float = -tti
	for v: Variant in hit.get("march", []):
		var at: float = float((v as Array)[0]) / float(hud.fsm.active_attack.get("speed", 1.0))
		tw.tween_property(actor, "position:x", lerpf(from, target, float((v as Array)[1])), maxf(0.001, at - clock))
		clock = maxf(clock, at)


## From `now` (s from the hit's impact) along the hit's "path"; a start off the line (a parry rocked it by `push`) is made good within CATCH_SEC.
func _path(hit: Dictionary, now: float, push: float = 0.0) -> void:
	var actor: UnitActor = hud.enemy_actor
	var atk: Dictionary = hud.fsm.active_attack
	var tw: Tween = actor.create_tween()
	actor.adopt_action_tween(tw)
	_path_t0 = _clock.now - now; actor.set_meta(&"blink", bool(hit.get("blink", false)))   # "blink": his blow ends behind the hero; from there he is home at once (UnitActor)
	actor.set_meta(&"regain", func() -> void: if hud.fsm.active_attack == atk: _path(hit, _clock.now - _path_t0, UnitStance.KNOCK_PX))
	var spd: float = float(atk.get("speed", 1.0))
	var x0: float = _hero_x()
	var on: float = NAN; var at0: float = now   # where the line is now
	for v: Variant in hit.get("path", []):
		var at: float = float((v as Array)[0]) / spd
		var x: float = float((v as Array)[1])
		if is_nan(on) or at <= now: on = x
		if at <= now: continue
		var off: float = (actor.position.x + push - x0 - on) * maxf(0.0, 1.0 - (at - now) / CATCH_SEC)
		tw.tween_property(actor, "position:x", x0 + x + off, maxf(0.001, at - at0))
		at0 = at
	if at0 == now: tw.kill()   # parried with the whole line flown: nothing left to run


func _process(delta: float) -> void: _clock.step(delta)


func _wave(serial: int, idx: int, from: String, sec: float) -> void:
	if serial != _serial or hud.fsm.hit_index > idx: return
	var rv: RigView = hud.enemy_actor.rig_view()
	var hero: UnitActor = hud.hero_actor
	EnemyWave.spawn(hud.enemy_actor.get_parent(), rv.point_world(from), hero.global_position.y, hero.global_position.x, sec)


func _fx(serial: int, idx: int, d: Dictionary) -> void:
	if serial != _serial: return
	if hud.fsm.hit_index > idx or not hud.fsm.current_state in [BattleFSM.State.ENEMY_TELEGRAPH, BattleFSM.State.ENEMY_HIT_RESOLVE]:
		if not (bool(d.get("stays", false)) and _still_swinging(idx)): return
	var at: String = str(d.get("at", "hero_chest"))
	var hero: UnitActor = hud.hero_actor
	var pos: Vector2 = _place(at) + Vector2(float(d.get("dx", 0.0)), float(d.get("dy", 0.0))) + (_met.short_of(serial, idx) if at == "hero_chest" else Vector2.ZERO)
	if d.has("shake"): EnemyFxKit.shake(hud, float((d["shake"] as Array)[0]), float((d["shake"] as Array)[1]), float(d.get("stop", 0.0)))   # "stop": a hit-stop (s)
	if d.has("dim"): FxLayers._dim(hud.enemy_actor.get_parent(), d["dim"] as Array); SkyHud.leave(hud, d)   # [alpha, in, hold, out]: the background goes dark behind the fighters
	if d.has("event"): hud.fsm._autoload("EventBus").emit_signal("enemy_passive", str(d["event"]), 0)   # its sound, the moment the hit is settled (EnemySfx)
	if d.has("flare"): VfxKit.flare(hud.enemy_actor.get_parent(), pos, HudCues.FOG if hud.fsm.mech.blind < 1.0 else Color(str(d["flare"])), float(d.get("size", 80.0)), 0.35, deg_to_rad(float(d.get("rot", 20.0))))
	if d.has("ghosts"): hud.enemy_actor.spawn_afterimage_trail(int(d["ghosts"]), 0.03, Color(0.55, 0.16, 0.14, 0.6))
	if not d.has("id") or str(d.get("until", "")) == "parry" and _met.parried == [serial, idx]: return   # what shuts the hero in never begins once the blow is parried
	var opts: Dictionary = {"px": float(d.get("px", 3.3)), "rot": float(d.get("rot", 0.0)), "flip_x": bool(d.get("flip", false)), "additive": bool(d.get("additive", false)), "z": 34, "speed": float(d.get("speed", 1.0))}
	if d.has("behind"):   # the far layer of an effect with depth: drawn behind the hero, or behind the "enemy"
		opts["behind"] = hud.enemy_actor if str(d["behind"]) == "enemy" else hero
		opts["z"] = 0
	if d.has("to"):   # a projectile: from `at` to `to` in `travel` s
		var to: Vector2 = _place(str(d["to"])) + Vector2(float(d.get("to_dx", 0.0)), float(d.get("to_dy", 0.0)))
		if str(d["to"]) == "hero_chest" and not d.has("to_dx"): to = _met.throw_at(serial, idx, hero, pos, to)   # it meets his body's edge, not his middle
		opts["to"] = to; opts["travel"] = float(d.get("travel", 0.3)); opts["arc"] = float(d.get("arc", 0.0))   # "arc": the way bends so far up in its middle (pt)
		if bool(d.get("aim", false)): opts["rot"] = rad_to_deg((to - pos).angle()) - 180.0
		HeroEdge.past(d, pos, opts)   # "past": it flies on; "at": "cut" (+ "go") takes it over where the settled blow cut it
	if at == "cut": _met.carry(d, pos, opts)
	if bool(d.get("loop", false)): opts["loop"] = true; opts["life"] = float(opts.get("life", d.get("life", 0.5)))
	var until: String = str(d.get("until", "")); if until == "relay": _cut_until(49 + idx)   # "relay": it stays until the next hit's own relay layer takes over (a parry holds the next hit back)
	var spr: AnimatedSprite2D = RigForm.throw(hud.enemy_actor, d, pos, opts); HeroEdge.mark(spr, pos, opts); if until != "" and spr != null: _cut.append([idx if until in ["defence", "parry"] else 50 + idx if until == "relay" else 98, spr, until == "parry"])   # "stagger": only a Break takes it away (the gate)


func _cut_until(idx: int, parried: bool = true) -> void:   # "until": "parry" lets it fly on when the blow lands or is dodged
	for c: Array in _cut:
		if int(c[0]) <= idx and is_instance_valid(c[1]) and (parried or not bool(c[2])): _met.cut(c[1] as Node2D); (c[1] as Node).queue_free()
	_cut = _cut.filter(func(c: Array) -> bool: return int(c[0]) > idx and is_instance_valid(c[1]))


func _place(at: String) -> Vector2:
	var hero: UnitActor = hud.hero_actor
	if at == "cut": return _met.cut_at
	if at == "hero_home": return hero.global_position + hero._home_pos - hero.position   # where he stands, though a blow or a dodge has him elsewhere
	if at.begins_with("hero"): return hero.global_position + (Vector2(0.0, -190.0) if at == "hero_chest" else Vector2.ZERO)
	return hud.enemy_actor.rig_view().point_world(at)


## An early press settles the hit before the blade arrives: an effect that "stays" still plays while the enemy's clip of that hit runs on.
func _still_swinging(idx: int) -> bool:
	var rig: CutoutRig = hud.enemy_actor.rig_view().rig
	return idx < _hits.size() and rig.playing and rig.current == str((_hits[idx] as Dictionary).get("clip", ""))


func _start(serial: int, idx: int, clip: String, spd: float) -> void:
	var fsm: BattleFSM = hud.fsm
	if serial != _serial or fsm.hit_index > idx or not fsm.current_state in [BattleFSM.State.ENEMY_TELEGRAPH, BattleFSM.State.ENEMY_HIT_RESOLVE]:
		return   # the attack ended (a stagger cut it short, the hero fell) or a new one began
	hud.enemy_actor.play_clip(clip, spd)


## Where the enemy finds the hero: on his own spot, although he is still on his way back from a skill, a dodge or a push (his position now would
## end the walk far too early or too deep); behind the enemy while it answers U Minh Bộ.
func _hero_x() -> float: return hud.hero_actor.position.x if _behind else hud.hero_actor._home_pos.x


## The telegraph cue of a hit: close in so the enemy arrives as its strike frame starts (`sec` from now; the impact is `tti` from now).
func approach(sec: float, tti: float) -> void:
	var actor: UnitActor = hud.enemy_actor
	var atk: Dictionary = hud.fsm.active_attack
	var hit: Dictionary = _hit(atk)
	var mode: String = str(hit.get("approach", atk.get("approach", "walk")))
	if mode == "none" or bool(hit.get("early", false)): return
	UnitStance.stop_slide(actor)
	if mode == "path":
		_path(hit, -tti)
		return
	if actor.rig_view() == null or (mode == "walk" and not _has_clips(atk)):
		actor.play_telegraph_approach(_hero_x(), sec)
		return
	var reach: float = float(hit.get("reach", atk.get("reach", actor.rig_view().rig.meta.get("reach", 145.0))))
	var target: float = _hero_x() + reach
	var tw: Tween = actor.create_tween()
	actor.adopt_action_tween(tw)
	if mode == "walk":
		actor.set_meta(&"goal", target); tw.tween_property(actor, "position:x", target, clampf(sec, 0.08, 1.2)).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
		return
	if mode == "march": _march(tw, actor, hit, target, tti); return
	var feint: float = float(hit.get("feintOffsetMs", 0)) / 1000.0
	var wait: float = maxf(0.0, sec - DASH_SEC)
	if feint > 0.0 and tti - feint > 0.0 and tti - feint < wait:   # the fake start: a jerk forward and a stop
		tw.tween_interval(tti - feint)
		tw.tween_property(actor, "position:x", actor.position.x - 34.0, 0.07).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
		wait = maxf(0.0, wait - (tti - feint) - 0.07)
	tw.tween_interval(wait)
	tw.tween_callback(actor.spawn_afterimage_trail.bind(4, 0.03, Color(0.55, 0.16, 0.14, 0.6)))
	tw.tween_property(actor, "position:x", target, DASH_SEC).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_IN)


## The strike frame of a hit: the usual little lunge, except for a dash (it is already rushing) and an attack that stays put.
func strike() -> void:
	var atk: Dictionary = hud.fsm.active_attack
	if hud.enemy_actor.rig_view() != null and _has_clips(atk): return   # the clip carries the blow
	if str(atk.get("approach", "walk")) == "walk": hud.enemy_actor.play_strike_lunge()


func _hit(atk: Dictionary) -> Dictionary:
	var hits: Array = atk.get("hits", []) as Array
	return hits[hud.fsm.hit_index] as Dictionary if hud.fsm.hit_index < hits.size() else {}


func _has_clips(atk: Dictionary) -> bool:
	if atk.has("clip"): return true
	for hit: Variant in atk.get("hits", []):
		if (hit as Dictionary).has("clip"): return true
	return false


## Defense outcomes the hero's usual moves do not fit: behind the enemy (a reaction) and pushed back (the Roar).
## Runs after BattleHUD's handler, so this tween replaces the one it started.
func _on_defense(result: String, _dmg: int) -> void:
	var hero: UnitActor = hud.hero_actor
	var atk: Dictionary = hud.fsm.active_attack
	_cut_until(hud.fsm.hit_index, _met.answered(_serial, hud.fsm.hit_index, result))
	for fx: Variant in _hit(atk).get("fx", []):   # "on": "HIT" (or "PARRY" / "DODGE", perfect ones too): what bursts out of the blow only when it lands, as the HP goes
		if (fx as Dictionary).has("on") and result.trim_prefix("PERFECT_") == str(fx["on"]): _fx(_serial, hud.fsm.hit_index, fx as Dictionary)
	if _behind:
		var tw: Tween = hero.create_tween()
		hero.adopt_action_tween(tw)
		var y0: float = hero.position.y
		if result == "HIT":   # the tail knocks him a step away (the arena's edge is right behind him)
			hero.set_pose("hurt")
			tw.tween_property(hero, "position:x", _behind_x + 40.0, 0.1).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
			tw.tween_interval(0.16)
			tw.tween_property(hero, "position:x", _behind_x, 0.18).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
		else:   # a dodge hops over the low sweep
			hero.set_pose("parry_dodge")
			tw.tween_property(hero, "position:y", y0 - 90.0, 0.12).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
			tw.tween_interval(maxf(0.08, float(hud.fsm.timing.good_lead_ms) / 1000.0 - 0.16))   # pressed early, he stays up until the tail is past
			tw.tween_property(hero, "position:y", y0, 0.16).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tw.tween_callback(hero.set_pose.bind("idle"))
		return
	var push: float = float(_hit(atk).get("push", atk.get("push", 0)))
	var dist: float = push if result == "HIT" else maxf(0.0, push * 0.5)   # a dodged pull (negative) leaves him where he is
	if is_zero_approx(dist) or result in ["PARRY", "PERFECT_PARRY"]: return
	var home: float = hero._home_pos.x
	var tw2: Tween = hero.create_tween()
	hero.adopt_action_tween(tw2)
	tw2.tween_property(hero, "position:x", home - dist, 0.16).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	tw2.tween_interval(0.22)
	tw2.tween_property(hero, "position:x", home, 0.3).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
	tw2.tween_callback(hero.set_pose.bind("idle"))


func _on_phase(phase: int) -> void:
	var rv: RigView = hud.enemy_actor.rig_view()
	var fz: Dictionary = hud.fsm.enemy_data.get("frenzy", {}) as Dictionary
	if rv != null and rv.rig.efx != null and not fz.is_empty() and phase >= int(fz.get("phase", 99)): rv.rig.efx.frenzy = true


## U Minh Bộ ended with the hero behind the enemy (SkillMotion keeps him there when a reaction is coming); he goes home when it is over.
func _on_reaction(started: bool, _attack_id: String) -> void:
	if started:
		_behind = true
		_behind_x = hud.hero_actor.position.x
		return
	_behind = false
	var hero: UnitActor = hud.hero_actor
	_clock.after(HOME_AFTER_SEC, func() -> void: if not _behind: SkillMotion.shadow_home(hero))


## Whether the hero should stay behind the enemy after the skill he just started (BattleHUD asks before SkillMotion.play).
func holds_hero_behind() -> bool:
	return not hud.fsm.moves.reaction.is_empty()
