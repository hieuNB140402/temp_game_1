class_name BountyOverlay
extends RefCounted
## Bounty Hunt's screens on top of ExpeditionOverlay (its modal shell and loot fly are reused): the WANTED call when a bounty starts
## (the target, its trait, the conditions; a sealed defence greys its button), the target's tint, the strip (the conditions' counts,
## flashing when they move, red at a limit), a broken condition (the fight stops at once: BOUNTY FAILED, retry or Home), a won bounty
## (its reward flies into the bag, then the next bounty or Home) and a fall. The bounties, claims and rewards live in BountyRun, the
## counting in BountyWatch (one a fight, kept on the overlay: gone with the scene). A limit reached shows on the strip and in the
## turn's banner (LAST TURN, NO HITS LEFT), never as a toast over the fight's own callouts.

const Builder = preload("res://scenes/battle/ExpeditionModalBuilder.gd")
const ThemeHelper = preload("res://scenes/battle/BattleThemeHelper.gd")
const RED := Color("e8606a")
const GOLD := Color(1.0, 0.84, 0.32)


static func _on(ov: ExpeditionOverlay) -> bool:
	var em: Node = ov._em()
	return em != null and bool(em.get("active_run")) and str(em.get("mode")) == "BOUNTY"


static func watch(ov: ExpeditionOverlay) -> BountyWatch:
	return ov.get_meta("bounty_watch") as BountyWatch if ov.has_meta("bounty_watch") else null


static func _index(ov: ExpeditionOverlay) -> int: return int(ov._em().get("stage"))


## A bounty starts (its fight has begun, on the hero's first turn): the call, its watch, the target's tint, a sealed defence.
static func announce(ov: ExpeditionOverlay) -> void:
	if not _on(ov): return
	var b: Dictionary = BountyRun.bounty(_index(ov))
	var old: BountyWatch = watch(ov)
	if old != null: old.detach()
	var w := BountyWatch.new(b["conditions"] as Array, ov._fsm)
	w.turns = 1   # the fight began before the watch: its first turn
	w.attach(ov.get_tree().root.get_node("EventBus"))
	w.changed.connect(_on_count.bind(ov))   # never the watch itself: a cycle would keep it alive
	w.broken.connect(_on_broken.bind(ov))
	w.phase.connect(_on_phase.bind(ov))
	ov.set_meta("bounty_watch", w)
	ov._em().set_meta("bounty_watch", weakref(w))   # the strip reads it; a weak ref, so the watch goes with the scene
	var tr: Dictionary = b["trait"] as Dictionary
	var lines: Array[String] = ["%s: %s" % [Loc.up(str(tr.get("name", ""))), Loc.t(str(tr.get("desc", "")))]]
	for v: Variant in b["conditions"] as Array:
		var c: Dictionary = v as Dictionary
		lines.append(("%s: %s" % [Loc.up(str(c.get("name", ""))), str(c.get("desc", ""))]) if c.has("rule") else str(c.get("desc", "")))
	AbyssOverlay.toast(ov, Loc.t("WANTED: %s") % str(b["name"]).to_upper(), "\n".join(lines), b["color"] as Color)
	TrialOverlay.seal(ov)
	_tint(ov, Color(str(tr.get("tint", "#ffffff"))))
	ov.refresh_strip()
	_strip_color(ov, w)


## The target carries its trait's tint.
static func _tint(ov: ExpeditionOverlay, c: Color) -> void:
	var ea: Node2D = ov._hud.get("enemy_actor") as Node2D if ov._hud != null else null
	var vr: CanvasItem = ea.get("visual_root") as CanvasItem if ea != null else null
	if vr != null: vr.modulate = Color(c.r, c.g, c.b, vr.modulate.a)


## A count moved: the strip shows it with a flash (gold for a Perfect, red for a hit or a turn), red while a limit is reached.
static func _on_count(id: String, ov: ExpeditionOverlay) -> void:
	if not is_instance_valid(ov) or not ov.is_inside_tree(): return
	var w: BountyWatch = watch(ov)
	if w == null or not w.uses(id): return
	ov.refresh_strip()
	_strip_color(ov, w)
	var lbl: Label = ov._strip_lbl
	lbl.modulate = GOLD.lightened(0.3) if id == "perfects" else RED.lightened(0.35)
	lbl.create_tween().tween_property(lbl, "modulate", Color.WHITE, 0.6)


## The strip's text is red while one more hit or turn would break the bounty.
static func _strip_color(ov: ExpeditionOverlay, w: BountyWatch) -> void:
	var edge: bool = w.left("hits") == 0 or w.left("turns") == 0
	ov._strip_lbl.add_theme_color_override("font_color", RED.lightened(0.3) if edge else Color(0.95, 0.88, 0.70))


## The turn's banner names a limit reached: the last turn, no hits left.
static func _on_phase(state: int, ov: ExpeditionOverlay) -> void:
	if not is_instance_valid(ov) or ov._hud == null: return
	var w: BountyWatch = watch(ov)
	if w == null: return
	var txt: String = ""
	if state == BattleFSM.State.PLAYER_DECISION and w.left("turns") == 0: txt = "LAST TURN!"
	elif state == BattleFSM.State.ENEMY_TELEGRAPH and w.left("hits") == 0: txt = "INCOMING: NO HITS LEFT"
	if not txt.is_empty(): ThemeHelper.set_banner(ov._hud.get("state_banner_bg"), ov._hud.get("state_banner"), txt, RED.lightened(0.3), RED.darkened(0.25), true)


## A condition broke mid-fight: the fight stops where it is, BOUNTY FAILED. (The FSM may still be inside the step that broke it, on its
## way to the next state: the HUD is stopped and stamped once that step is over.)
static func _on_broken(reason: String, ov: ExpeditionOverlay) -> void:
	if not is_instance_valid(ov) or not ov.is_inside_tree(): return
	ov._fsm.auto_process = false
	(func() -> void:
		if not is_instance_valid(ov): return
		_stop_hud(ov); _stamp(ov)).call_deferred()
	VfxKit.later(ov, 1.1, func() -> void: _failed(ov, reason))


static func _stop_hud(ov: ExpeditionOverlay) -> void:
	if ov._hud == null: return
	ov._hud._turn_plate.stop()   # the turn past the limit was about to begin
	for k: String in ["decision_box", "defense_box", "action_hint_lbl"]:
		var c: CanvasItem = ov._hud.get(k) as CanvasItem
		if c != null: c.visible = false
	var p: Object = ov._hud.get("_pause") as Object
	if p != null and p.has_method("set_available"): p.call("set_available", false)


static func _stamp(ov: ExpeditionOverlay) -> void:
	if ov._hud != null: ThemeHelper.set_banner(ov._hud.get("state_banner_bg"), ov._hud.get("state_banner"), "BOUNTY FAILED", RED.lightened(0.2), RED.darkened(0.3), true)


static func _failed(ov: ExpeditionOverlay, reason: String) -> void:
	var i: int = _index(ov)
	var b: Dictionary = BountyRun.bounty(i)
	ov._clear_buttons(); ov._backdrop.visible = true; ExpCard.show_on(ov._backdrop); ov._sheet.dismiss()
	ThemeHelper.fit_title(ov._title_lbl, "BOUNTY FAILED", ExpeditionOverlay.TITLE_W)
	ov._sub_lbl.text = Loc.t("%s\n%s escapes.\nTries are free: hunt again as often as you like.") % [reason, str(b["name"])]
	Builder.add_choice_btn(ov._btn_box, Loc.t("RETRY: %s") % str(b["name"]).to_upper(), "primary", 104.0, false, func() -> void: _start(ov, i))
	Builder.add_choice_btn(ov._btn_box, "RETURN HOME", "secondary", 96.0, false, func() -> void: ov._hud.call("_on_home_pressed"))


## The target is down: the bounty is claimed (its reward flies into the bag), unless the kill itself broke a condition.
static func on_victory(ov: ExpeditionOverlay) -> bool:
	var w: BountyWatch = watch(ov)
	var why: String = w.kill_failure(ov._fsm.mech.execution_kills) if w != null else ""
	if not why.is_empty():
		_stamp(ov)
		VfxKit.later(ov, 1.2, func() -> void: _failed(ov, why))
		return true
	var em: Node = ov._em()
	var before: Dictionary = em.call("bag_totals")
	em.call("record_battle_clear", ov._fsm.player_hp, ov._fsm.player_ap, {}, ov._fsm.mech.execution_kills)
	var lc: Dictionary = em.get("last_clear") as Dictionary
	if ov._hud != null: ThemeHelper.set_banner(ov._hud.get("state_banner_bg"), ov._hud.get("state_banner"), "BOUNTY CLAIMED", Color(1.0, 0.88, 0.5), Color(0.78, 0.58, 0.24), true)
	ov._fly_loot(before, em.call("bag_totals"), 0)
	VfxKit.later(ov, 1.2, func() -> void: _won(ov, lc))
	return true


static func _won(ov: ExpeditionOverlay, lc: Dictionary) -> void:
	var i: int = int(lc.get("index", _index(ov)))
	var b: Dictionary = BountyRun.bounty(i)
	var bonus: Dictionary = lc.get("bonus", {}) as Dictionary
	ov._clear_buttons(); ov._backdrop.visible = true; ExpCard.show_on(ov._backdrop); ov._sheet.dismiss()
	ThemeHelper.fit_title(ov._title_lbl, "BOUNTY CLAIMED", ExpeditionOverlay.TITLE_W)
	ov._sub_lbl.text = Loc.t("%s is down.\n%s%s\nBounties today: %d/%d") % [str(b["name"]), BountyRun.reward_text(lc.get("reward", {}) as Dictionary),
		"" if bonus.is_empty() else "\n" + Loc.t("ALL THREE TODAY: %s") % BountyRun.reward_text(bonus), BountyRun.claimed_count(), BountyRun.count()]
	var nx: int = BountyRun.next_open(i)
	if nx >= 0:
		var nb: Dictionary = BountyRun.bounty(nx)
		Builder.add_choice_btn(ov._btn_box, Loc.t("NEXT: %s\n%s  •  %s") % [str(nb["name"]).to_upper(), Loc.up(str(nb["tierName"])), BountyRun.condition_names(nb)], "primary", 112.0, false, func() -> void: _start(ov, nx))
	Builder.add_choice_btn(ov._btn_box, "RETURN HOME", "secondary", 96.0, false, func() -> void: ov._hud.call("_on_home_pressed"))


## The hero fell: the target is still out there; tries are free.
static func on_fall(ov: ExpeditionOverlay) -> void:
	var i: int = _index(ov)
	var b: Dictionary = BountyRun.bounty(i)
	ov._clear_buttons(); ov._backdrop.visible = true; ExpCard.show_on(ov._backdrop); ov._sheet.dismiss()
	ThemeHelper.fit_title(ov._title_lbl, "FALLEN", ExpeditionOverlay.TITLE_W)
	ov._sub_lbl.text = Loc.t("%s still roams free.\nTries are free: hunt again as often as you like.") % str(b["name"])
	Builder.add_choice_btn(ov._btn_box, Loc.t("RETRY: %s") % str(b["name"]).to_upper(), "primary", 104.0, false, func() -> void: _start(ov, i))
	Builder.add_choice_btn(ov._btn_box, "RETURN HOME", "secondary", 96.0, false, func() -> void: ov._hud.call("_on_home_pressed"))


## Bounty `i` starts in place (full HP, the target walks in).
static func _start(ov: ExpeditionOverlay, i: int) -> void:
	if not BountyRun.can_start(i): return
	ov._fsm.auto_process = true
	ov._em().call("start_bounty", i)
	ov._enter_current_node()
	announce(ov)


## The conditions' counts beside the big tier name: "TURN 3/7  •  HITS 1/3".
static func strip_text(em: Node) -> String:
	var wr: WeakRef = em.get_meta("bounty_watch") as WeakRef if em.has_meta("bounty_watch") else null
	var w: BountyWatch = wr.get_ref() as BountyWatch if wr != null else null
	return w.status_text() if w != null else Loc.t("WANTED: %s") % str(BountyRun.bounty(int(em.get("stage")))["name"]).to_upper()


static func floor_text(em: Node) -> String: return Loc.up(str(BountyRun.bounty(int(em.get("stage")))["tierName"]))
