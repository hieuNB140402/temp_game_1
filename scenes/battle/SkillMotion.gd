class_name SkillMotion
extends RefCounted
## How the hero's body moves for skills that are not "dash to the enemy and strike": a pierce through the enemy (`motion: "pierce"`, Liệt Ngục Trảm), a shadow step to the
## enemy's back (`motion: "shadow_step"`, U Minh Bộ) and a leap onto it (`motion: "leap"`, Khai Mở: A Tu La Giới). Anything else (including no `motion`) is the usual dash and strike. One tween owned by the actor (adopt_action_tween), the pose comes
## from the skill's rig clip (`anim`). The FSM's impact lands 0.34 s into the action; both sequences put the blow there.

const IMPACT_SEC: float = 0.34
const SMOKE: Color = Color(0.20, 0.05, 0.07)


static func play(actor: UnitActor, enemy: UnitActor, skill: Dictionary, stay_behind: bool = false) -> void:
	KarmaVfxEx.start(actor, enemy, skill)   # the second half of the kit is timed from here (no-op for other skills)
	match str(skill.get("motion", "")):
		"stay": _stay(actor, str(skill.get("anim", "strike")), float(skill.get("stayMs", 850)) / 1000.0)
		"pierce": _pierce(actor, enemy, skill)
		"shadow_step": _shadow_step(actor, enemy, skill, stay_behind)
		"execute": _execute(actor, enemy, skill)
		"leap": _leap(actor, enemy, skill)
		"assault": _assault(actor, enemy, skill)
		"march": _march(actor, enemy, skill)
		_: actor.play_attack_dash(enemy.position.x, false, str(skill.get("anim", "strike")))


## Khai Mở: A Tu La Giới: he crouches at home (the clip), leaps high towards the enemy, hangs at the top, drops on it and strikes the floor in front of it,
## holds, then slides home under the clip's hop and sheathes there. The skill's "leapArc" (s from the action start, pt): lift, apex, hang, land, leave,
## home; height (the top of the leap), float (how much higher he drifts while he hangs), drift (and forward), apexPx (the top this far before the
## landing), stopPx (he lands this far in front of the enemy). The sheets of make_realm_fx.py follow the same path (leap_at).
static func _leap(actor: UnitActor, enemy: UnitActor, skill: Dictionary) -> void:
	actor.set_pose(str(skill.get("anim", "strike")))
	var a: Dictionary = skill.get("leapArc", {}) as Dictionary
	var home: Vector2 = actor._home_pos   # never where a cut motion left him
	var land := Vector2(enemy.position.x - float(a.get("stopPx", 170)), home.y)
	var t0: float = float(a.get("lift", 0.38))
	var gated: bool = a.has("gate") and StepFx.pixel()   # Soulsever: from where he lands he goes home through the gate of hell
	var t1: float = float(a.get("land", 1.04)) if gated else float(a.get("home", 1.6))
	var sh: Node2D = actor.get_node_or_null("VisualRoot/Shadow") as Node2D   # his shadow stays on the floor, smaller the higher he is
	var sh_at: Vector2 = sh.position if sh != null else Vector2.ZERO
	var sh_sc: Vector2 = sh.scale if sh != null else Vector2.ONE
	actor.set_meta(&"shadow_rest", [sh_at, sh_sc])
	var tw: Tween = actor.create_tween()
	actor.adopt_action_tween(tw)
	tw.tween_interval(t0)
	tw.tween_callback(actor.set.bind("z_index", 1))   # in front of the enemy while he is on it
	var windy: float = float(a.get("wind", 99.0))   # Soulsever: from here to the landing he is not seen, only the gust of his cut is
	var at: Callable = func(t: float) -> void:
		actor.position = leap_at(t, a, home, land)
		if t >= windy: actor.visual_root.modulate.a = 0.0
		if sh != null:
			var up: float = home.y - actor.position.y
			sh.position = sh_at + Vector2(0.0, up / maxf(0.01, actor.visual_root.scale.y))
			sh.scale = sh_sc * (1.0 - 0.45 * clampf(up / float(a.get("height", 190)), 0.0, 1.0))
	tw.tween_method(at, t0, t1, t1 - t0)
	tw.tween_callback(func() -> void:
		actor.position = land if gated else home
		actor.z_index = 1 if gated else 0
		actor.visual_root.modulate.a = 1.0
		if sh != null:
			sh.position = sh_at
			sh.scale = sh_sc)
	if gated: HeroStateFx.gate_home(actor, tw, float(a.get("leave", 1.3)) - t1, float(a["gate"]), str(a.get("homeAnim", "idle")), a.get("gateFx", {}) as Dictionary); return
	tw.tween_interval(maxf(0.01, float(skill.get("stayMs", 1860)) / 1000.0 - t1))
	tw.tween_callback(actor.return_to_home.bind(0.05))


## Where the leap has him at t (s from the action start): up and forward easing into the top, a slow drift while he hangs, the drop falling
## faster to the landing, held, then home at an even pace (the clip leaps).
static func leap_at(t: float, a: Dictionary, home: Vector2, land: Vector2) -> Vector2:
	var t0: float = float(a.get("lift", 0.38))
	var t1: float = float(a.get("apex", 0.64))
	var t2: float = float(a.get("hang", 0.9))
	var t3: float = float(a.get("land", 1.04))
	var t4: float = float(a.get("leave", 1.42))
	var t5: float = float(a.get("home", 1.6))
	var top := Vector2(land.x - float(a.get("apexPx", 80)), home.y - float(a.get("height", 190)))
	if a.has("wind"): top.x = home.x   # straight up
	var hung: Vector2 = top + Vector2(float(a.get("drift", 16)), -float(a.get("float", 12)))
	if t < t0 or t >= t5:
		return home
	if t < t1:
		var u: float = (t - t0) / (t1 - t0)
		return Vector2(lerpf(home.x, top.x, 1.0 - pow(1.0 - u, 1.6)), lerpf(home.y, top.y, 1.0 - (1.0 - u) * (1.0 - u)))
	if t < t2:
		return top.lerp(hung, smoothstep(0.0, 1.0, (t - t1) / (t2 - t1)))
	if t < t3:
		var d: float = (t - t2) / (t3 - t2)
		return hung.lerp(land, d * d)
	if t < t4:
		return land
	return Vector2(lerpf(land.x, home.x, (t - t4) / (t5 - t4)), home.y)


## Plays the skill's clip on the spot (wave, pyre, absorb, mark, realm): no dash, the clip is the whole action (0.85 s, or the skill's "stayMs") and ends back at the idle pose.
static func _stay(actor: UnitActor, clip: String, secs: float = 0.85) -> void:
	actor.set_pose(clip)
	var tw: Tween = actor.create_tween()
	actor.adopt_action_tween(tw)
	tw.tween_interval(secs)
	tw.tween_callback(actor.return_to_home.bind(0.05))


## A long combination on the spot (motion "assault", Aldric's Phán Quyết Thành Lũy): the clip plays from the start; at "assault".at (s)
## he charges to stopPx in front of the enemy in "assault".travel (dropping "dashGhost" afterimages when the skill has them), stays
## through the hits for "assault".hold, then goes home. The FSM's impact (impactMs) is the last hit, wherever it falls in the hold.
static func _assault(actor: UnitActor, enemy: UnitActor, skill: Dictionary) -> void:
	actor.set_pose(str(skill.get("anim", "strike")))
	var a: Dictionary = skill.get("assault", {}) as Dictionary
	var to_x: float = enemy.position.x - float(skill.get("stopPx", 300))
	var travel: float = float(a.get("travel", 0.1))
	var tw: Tween = actor.create_tween()
	actor.adopt_action_tween(tw)
	tw.tween_interval(maxf(0.0, float(a.get("at", 0.4)) - travel))
	tw.tween_callback(actor.set.bind("z_index", 1))
	if skill.has("dashGhost"):
		var trail := DashTrail.new(actor, skill, enemy, to_x)
		tw.tween_method(trail.move, actor.position.x, to_x, travel).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_IN)
	else:
		tw.tween_property(actor, "position:x", to_x, travel).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_IN)
	tw.tween_interval(float(a.get("hold", 1.5)))
	tw.tween_callback(actor.set.bind("z_index", 0))
	tw.tween_callback(actor.return_to_home.bind(0.35))


## Diêm La Trảm (motion "execute"): he stays home for the whole skill; the clip (the gather, the head up and 2/10 out, the half-moon draw, the
## sheathe) plays on the spot for the skill's "executeStayMs" and ExecutionVfx times the effects from here; then the idle pose.
static func _execute(actor: UnitActor, enemy: UnitActor, skill: Dictionary) -> void:
	actor.set_pose(str(skill.get("anim", "strike")))
	ExecutionVfx.start(actor, enemy, skill)
	var tw: Tween = actor.create_tween()
	actor.adopt_action_tween(tw)
	tw.tween_interval(float(skill.get("executeStayMs", 2720)) / 1000.0)
	tw.tween_callback(actor.return_to_home.bind(0.05))


## Crouch with the katana drawn back (the clip), then burst through the enemy and stop behind it; slide back home afterwards.
## The skill's "pierce" block retimes it (s): at (he leaves, default 0.14), travel (default: arrives at the impact), hold (behind it, default 0.22),
## vanish (Đoạn Hồn Trảm: he is hidden for the pass, too fast to see, and shown again behind the enemy).
static func _pierce(actor: UnitActor, enemy: UnitActor, skill: Dictionary) -> void:
	actor.set_pose(str(skill.get("anim", "strike")))
	var to_x: float = enemy.position.x + float(skill.get("behindPx", 150))
	var pc: Dictionary = skill.get("pierce", {}) as Dictionary
	var at: float = float(pc.get("at", 0.14))
	var travel: float = float(pc.get("travel", IMPACT_SEC - at))
	var tw: Tween = actor.create_tween()
	actor.adopt_action_tween(tw)
	tw.tween_interval(at)
	tw.tween_callback(actor.set.bind("z_index", 1))   # drawn in front of the enemy while he cuts through it
	if bool(pc.get("vanish", false)):
		tw.tween_callback(actor.visual_root.set_indexed.bind("modulate:a", 0.0))
		tw.tween_property(actor, "position:x", to_x, travel)
		tw.tween_callback(actor.visual_root.set_indexed.bind("modulate:a", 1.0))
	elif skill.has("dashGhost") or skill.has("dashFire"):   # the pixel rigs: afterimages and burning ground dropped along the way (DashTrail)
		var trail := DashTrail.new(actor, skill, enemy, to_x)
		tw.tween_method(trail.move, actor.position.x, to_x, travel).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_IN)
	else:
		tw.tween_callback(actor.spawn_afterimage_trail.bind(5, 0.022, Color(1.0, 0.42, 0.12, 0.72)))
		tw.tween_property(actor, "position:x", to_x, travel).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_IN)
	if pc.has("gate") and StepFx.pixel(): HeroStateFx.gate_home(actor, tw, float(pc.get("hold", 0.22)), float(pc["gate"]), str(pc.get("homeAnim", "idle")), pc.get("gateFx", {}) as Dictionary); return
	tw.tween_interval(float(pc.get("hold", 0.22)))
	if pc.has("blink"): HeroStateFx.blink_home(actor, tw, float(pc["blink"]), at + travel + float(pc.get("hold", 0.22))); return
	tw.tween_callback(func() -> void: actor.z_index = 0; actor.return_to_home(0.3))


## Crouch, sink into the shadow, climb out of it behind the enemy facing it (the sprite is flipped), stab; back into the shadow and out of it at home.
## Times from the skill's "shadowStep" (s from the action start: vanish, appear, leave, home; secs = one dissolve, lead = the shadow opens that long
## before he goes into it or comes out of it; homeAnim, homeSecs = the clip he sheathes with at home) and "behindPx"; StepFx draws the shadow and the dissolve (the old smoke when its sheets are not there).
## stay_behind: the enemy answers at once (EnemyMoves reaction), so he stays there and sheathes; shadow_home takes him back when it is over.
static func _shadow_step(actor: UnitActor, enemy: UnitActor, skill: Dictionary, stay_behind: bool = false) -> void:
	actor.set_pose(str(skill.get("anim", "strike")))
	var st: Dictionary = skill.get("shadowStep", {}) as Dictionary
	var secs: float = float(st.get("secs", 0.07))
	var lead: float = float(st.get("lead", 0.0))
	var lead_out: float = float(st.get("leadOut", lead))   # the pit opens and the hands take hold before he goes down
	var home_x: float = actor._home_pos.x
	var face: float = absf(actor.visual_root.scale.x)
	var to_x: float = enemy.position.x + float(skill.get("behindPx", 150))
	var off: float = actor.global_position.x - actor.position.x
	var y: float = actor.global_position.y
	var ev: Array = [
		[float(st.get("vanish", 0.12)) - lead_out, _shadow_at.bind(actor, Vector2(home_x + off, y), st, true)],
		[float(st.get("vanish", 0.12)), _go.bind(actor, true, secs, st)],
		[float(st.get("vanish", 0.12)) + secs, func() -> void:
			actor.visual_root.modulate.a = 0.0
			actor.position.x = to_x
			actor.visual_root.scale.x = -face
			actor.z_index = 1],   # drawn over the enemy while he stabs it
		[float(st.get("appear", 0.25)) - lead, _shadow_at.bind(actor, Vector2(to_x + off, y), st)],
		[float(st.get("appear", 0.25)), _go.bind(actor, false, secs, st)]]
	if stay_behind:
		actor.set_meta("shadow_home", [home_x, face])
		ev.append([float(st.get("sheathed", 0.9)), actor.set_pose.bind("idle")])
	else:
		var leave: float = float(st.get("leave", 0.56))
		ev.append([leave - lead_out, _shadow_at.bind(actor, Vector2(to_x + off, y), st, true)])
		ev.append([leave, _go.bind(actor, true, secs, st)])
		ev.append([leave + secs, _arrive.bind(actor, home_x, face, str(st.get("homeAnim", "idle")))]); ev.append([leave + secs + float(st.get("homeSecs", 0.05)), actor.set_pose.bind("idle")])
		ev.append([float(st.get("home", 0.66)) - lead, _shadow_at.bind(actor, Vector2(home_x + off, y), st)])
		ev.append([float(st.get("home", 0.66)), _go.bind(actor, false, secs, st)])
	ev.sort_custom(func(a: Array, b: Array) -> bool: return float(a[0]) < float(b[0]))
	var tw: Tween = actor.create_tween()
	actor.adopt_action_tween(tw)
	var now: float = 0.0
	for e: Array in ev:
		if float(e[0]) > now:
			tw.tween_interval(float(e[0]) - now)
			now = float(e[0])
		tw.tween_callback(e[1] as Callable)


## Back from behind the enemy after a reaction: into the shadow, out of it at home facing it again.
static func shadow_home(actor: UnitActor) -> void:
	if not actor.has_meta("shadow_home"):
		return
	var back: Array = actor.get_meta("shadow_home") as Array
	actor.remove_meta("shadow_home")
	var st: Dictionary = StepFx.cfg("shadowStep")
	var secs: float = float(st.get("secs", 0.06))
	var off: float = actor.global_position.x - actor.position.x
	var tw: Tween = actor.create_tween()
	actor.adopt_action_tween(tw)
	tw.tween_callback(_shadow_at.bind(actor, actor.global_position, st, true))
	tw.tween_interval(float(st.get("leadOut", 0.0)))
	tw.tween_callback(_go.bind(actor, true, secs, st))
	tw.tween_interval(secs)
	tw.tween_callback(_arrive.bind(actor, float(back[0]), float(back[1])))
	tw.tween_callback(_shadow_at.bind(actor, Vector2(float(back[0]) + off, actor.global_position.y), st))
	tw.tween_interval(maxf(0.01, float(st.get("lead", 0.05))))
	tw.tween_callback(_go.bind(actor, false, secs, st))


static func _arrive(actor: UnitActor, x: float, face: float, pose: String = "idle") -> void:
	actor.visual_root.modulate.a = 0.0
	actor.position.x = x
	actor.visual_root.scale.x = face
	actor.z_index = 0
	actor.set_pose(pose)


static func _shadow_at(actor: UnitActor, ground: Vector2, st: Dictionary, out: bool = false) -> void:
	if not is_instance_valid(actor):
		return
	if StepFx.pixel():
		StepFx.shadow(actor, ground, st, out)
	else:
		_smoke(actor, ground)


static func _go(actor: UnitActor, out: bool, secs: float, st: Dictionary) -> void:
	if not is_instance_valid(actor):
		return
	if StepFx.pixel():
		StepFx.dissolve(actor, out, secs, st)
	else:
		actor.create_tween().tween_property(actor.visual_root, "modulate:a", 0.0 if out else 1.0, secs)


## Without the pixel sheets: dark smoke and red embers where he vanishes, and where he appears.
static func _smoke(actor: UnitActor, at: Vector2) -> void:
	var fx: Node2D = VfxKit.root(actor.get_parent(), at, 0.9, 31)
	KarmaVfx.burst(fx, Vector2(0, -90), 28, Vector2(40.0, 190.0), 0.8, Vector2(5.0, 10.0), [Color(0.62, 0.1, 0.1), Color(0.3, 0.05, 0.07), Color(0.08, 0.02, 0.03, 0.0)], Vector2.UP, 150.0, Vector2(0.0, -30.0), Vector2(24.0, 70.0), 0.85)
	KarmaVfx.burst(fx, Vector2(0, -90), 12, Vector2(80.0, 260.0), 0.7, Vector2(3.0, 5.0), [Color(1.0, 0.7, 0.3), Color(1.0, 0.3, 0.1), Color(0.3, 0.03, 0.03, 0.0)], Vector2.UP, 150.0, Vector2(0.0, 40.0), Vector2(20.0, 60.0), 0.9)
	VfxKit.flare(fx, Vector2(0, -90), Color(0.9, 0.25, 0.2), 120.0, 0.24)


## He walks there on his own feet (Aldric's Iron Cut): the clip plants the feet, "march" [[s, share of the way], ...] carries the body to
## stopPx in front of the enemy and back home, so a planted foot stays where it is. No afterimages. "push" moves the enemy.
static func _march(actor: UnitActor, enemy: UnitActor, skill: Dictionary) -> void:
	var road: Array = skill.get("march", []) as Array
	if road.is_empty(): return
	actor.set_pose(str(skill.get("anim", "strike")))
	actor.z_index = 1; HeroStateFx.push_enemy(enemy, skill); HeroStateFx.unseen(actor, skill)   # over the enemy while the blade is across it
	var from: float = actor._home_pos.x
	var way: float = enemy.position.x - float(skill.get("stopPx", 200)) - from; var trail := DashTrail.new(actor, skill, enemy, from + way)   # "dashGhost": the samurai runs out of his own afterimages
	var tw: Tween = actor.create_tween()
	actor.adopt_action_tween(tw)
	tw.tween_method(func(t: float) -> void: trail.move(from + way * _along(road, t)), 0.0, float((road[-1] as Array)[0]), float((road[-1] as Array)[0]))
	tw.tween_callback(func() -> void: actor.set_pose("idle"); actor.z_index = 0)


static func _along(road: Array, t: float) -> float:
	for i: int in range(1, road.size()):
		var b: Array = road[i] as Array
		if t <= float(b[0]):
			var a: Array = road[i - 1] as Array
			return lerpf(float(a[1]), float(b[1]), clampf((t - float(a[0])) / maxf(0.0001, float(b[0]) - float(a[0])), 0.0, 1.0))
	return float((road[-1] as Array)[1])
