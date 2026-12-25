class_name TrialOverlay
extends RefCounted
## The Trial Tower's screens on top of ExpeditionOverlay (its modal shell and loot fly are reused): the call when a floor starts (its
## rules; a sealed defence greys its button), the strip, a won floor (its reward, then the next floor or Home), a lost one (retry,
## one more try for an ad, Home). The rules, tries and rewards live in TrialRun.

const Builder = preload("res://scenes/battle/ExpeditionModalBuilder.gd")
const ThemeHelper = preload("res://scenes/battle/BattleThemeHelper.gd")
const STEEL := Color("7fd0e8")


static func _on(ov: ExpeditionOverlay) -> bool:
	var em: Node = ov._em()
	return em != null and bool(em.get("active_run")) and str(em.get("mode")) == "TRIAL"


## A floor starts: its number and rules are called out; a sealed defence greys out.
static func announce(ov: ExpeditionOverlay) -> void:
	if not _on(ov): return
	var f: int = int(ov._em().get("stage"))
	var lines: Array[String] = []
	for r: Dictionary in TrialRun.effects(f): lines.append("%s: %s" % [Loc.up(str(r.get("name", ""))), Loc.t(str(r.get("desc", "")))])
	AbyssOverlay.toast(ov, Loc.t("TRIAL FLOOR %d") % f, "\n".join(lines), STEEL)
	seal(ov)


## Dodge Only / Parry Only: the sealed button is disabled and dimmed (open again outside the rule).
static func seal(ov: ExpeditionOverlay) -> void:
	if ov._hud == null or ov._fsm == null: return
	for pair: Array in [[ov._hud.get("parry_btn"), "PARRY"], [ov._hud.get("dodge_btn"), "DODGE"]]:
		var b: Button = pair[0] as Button
		if b == null: continue
		var ok: bool = RunRules.defense_allowed(ov._fsm, str(pair[1]))
		b.disabled = not ok
		b.self_modulate = Color.WHITE if ok else Color(0.4, 0.4, 0.45, 0.55)
		var tag: Label = b.get_node_or_null("TrialSeal") as Label
		if tag == null and not ok:
			tag = Label.new()
			tag.name = "TrialSeal"; tag.text = "SEALED"
			tag.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP); tag.offset_top = 22.0
			tag.grow_horizontal = Control.GROW_DIRECTION_BOTH
			tag.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			tag.mouse_filter = Control.MOUSE_FILTER_IGNORE
			UiTokens.style(tag, "heading", UiTokens.BLOOD_LIGHT)
			tag.add_theme_constant_override("outline_size", 8); tag.add_theme_color_override("font_outline_color", Color(0.05, 0.03, 0.04))
			b.add_child(tag)
		if tag != null: tag.visible = not ok


## "TRIAL: NO SKILLS + IRON HIDE" beside the big floor number (the tries are on the result and fall cards).
static func strip_text(em: Node) -> String:
	return Loc.t("TRIAL: %s") % TrialRun.rule_names(int(em.get("stage"))).to_upper()


## A floor is won (`before`: what the tower paid this week before it): the reward flies into the bag, then the result.
static func on_won(ov: ExpeditionOverlay, before: Dictionary) -> void:
	var lc: Dictionary = ov._em().get("last_clear") as Dictionary
	var f: int = int(lc.get("floor", ov._em().get("stage")))
	var rew: Dictionary = lc.get("reward", {}) as Dictionary
	if ov._hud != null: ThemeHelper.set_banner(ov._hud.get("state_banner_bg"), ov._hud.get("state_banner"), Loc.t("FLOOR %d CLEARED") % f, Color(1.0, 0.88, 0.5), Color(0.78, 0.58, 0.24), true)
	ov._fly_loot(before, ov._em().call("bag_totals"), 0, [rew["relicId"]] if rew.has("relicId") else [])
	VfxKit.later(ov, 1.2, func() -> void: _result(ov, f, bool(lc.get("first", false)), rew), false)   # on the overlay: gone with the scene


static func _result(ov: ExpeditionOverlay, f: int, first: bool, rew: Dictionary) -> void:
	var top: bool = f >= TrialRun.floors()
	var hud: BattleHUD = ov._hud as BattleHUD
	var nf: int = f + 1
	var buttons: Array = [] if top else [EndScreen.btn("NextBtn", "primary", Loc.t("FLOOR %d") % nf, func() -> void: _start(ov, nf), {"off": not TrialRun.can_start(nf)})]
	ov.end_run({"won": true, "title": "TOWER CONQUERED!" if top and first else Loc.t("TRIAL FLOOR %d CLEARED") % f, "facts": [tries_fact()],
		"loot": rew, "items": [{"id": rew["relicId"], "ember": 0 if bool(rew.get("relicNew", true)) else RelicVault.duplicate_ember(str(rew["relicId"]))}] if rew.has("relicId") else [],
		"hint": "" if top else TrialRun.rule_names(nf), "buttons": buttons + [EndScreen.home_btn(hud)]})


static func tries_fact() -> Dictionary: return {"cap": "TRIES LEFT", "text": str(maxi(0, TrialRun.tries_left()))}


## A floor is lost (the try is gone): retry, one more try for an ad when none is left, or Home.
static func on_fall(ov: ExpeditionOverlay) -> void:
	var f: int = int(ov._em().get("stage"))
	var left: int = TrialRun.tries_left()
	var facts: Array = [tries_fact()]
	var buttons: Array = []
	if left > 0: buttons.append(EndScreen.btn("RetryBtn", "primary", "RETRY", func() -> void: _start(ov, f)))
	else:
		facts.append({"cap": "RESETS IN", "text": TrialRun.reset_text()})
		if TrialRun.ad_available(): buttons.append(EndScreen.btn("TryAdBtn", "reward", "+1 TRY", func() -> void: ov._request_ad("trial_retry"), {"icon": "ad", "off": not ov._is_online()}))
	ov.end_run({"won": false, "title": Loc.t("FALLEN ON TRIAL FLOOR %d") % f, "note": TrialRun.rule_names(f), "facts": facts, "grow": true, "buttons": buttons + [EndScreen.home_btn(ov._hud as BattleHUD)]})


## Floor `f` starts in place (full HP, a new enemy walks in).
static func _start(ov: ExpeditionOverlay, f: int) -> void:
	if not TrialRun.can_start(f): return
	ov._em().call("start_trial", f)
	ov._enter_current_node()
	announce(ov)
