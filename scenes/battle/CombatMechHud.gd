class_name CombatMechHud
extends Node
## The battle screen's side of CombatMech (data/mechanics.json): the EXECUTE button beside the AP crystals while the enemy is staggered, the STAGGERED call over
## the enemy (a cold tint and small cross glints over its head, never a ring), the Perfect Chain counter under the turn banner (nine pips, the milestones in gold, a call
## when one pays out), the EXECUTED card and the ash on a kill by Execution, and the fog over the field when a run effect hides the strike cues (Blind Fog).
## BattleHUD attaches it once per fight (sync_combat_actors); a second attach only rebinds the FSM.

const FOG_SHADER: Shader = preload("res://assets/shaders/fog.gdshader")
const STAGGER_TINT: Color = Color(0.70, 0.76, 1.0)
const PIPS: int = 9
const EXEC_SIZE: Vector2 = Vector2(470.0, 96.0)   # in the free half of the AP row, right-aligned with the skills

var hud: BattleHUD
var fsm: BattleFSM
var _exec_btn: Button
var _stagger_lbl: Label
var _immune_lbl: Label   # "BREAK PROOF n" in the enemy's status row while its gauge takes nothing (after a Stagger)
var _chain_box: HBoxContainer
var _chain_lbl: Label
var _pips: Array[ColorRect] = []
var _fog: Node2D
var _staggered: bool = false
var _glint_left: float = 0.0


static func attach(h: BattleHUD, f: BattleFSM) -> CombatMechHud:
	var old: CombatMechHud = h.get_node_or_null("CombatMechHud") as CombatMechHud
	if old != null:
		old.fsm = f
		old._sync()
		return old
	var m := CombatMechHud.new()
	m.name = "CombatMechHud"
	m.hud = h
	m.fsm = f
	h.add_child(m)
	m._build()
	return m


func _build() -> void:
	_build_execute()
	_stagger_lbl = Label.new()
	_stagger_lbl.text = "STAGGERED"
	_stagger_lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_stagger_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiTokens.style(_stagger_lbl, "title", UiTokens.ICE_LIGHT)
	_stagger_lbl.visible = false
	hud.floating_layer.add_child(_stagger_lbl)
	_build_chain()
	_immune_lbl = Label.new()
	_immune_lbl.name = "BreakImmune"
	_immune_lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_immune_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	UiTokens.style(_immune_lbl, "caption", UiTokens.ICE_LIGHT.darkened(0.2))
	_immune_lbl.visible = false
	var row: Node = (hud.enemy_card as Node).get_node_or_null("VBox/StatusRow")
	if row != null:
		row.add_child(_immune_lbl)
		row.move_child(_immune_lbl, 0)
	var bus: Node = get_tree().root.get_node("EventBus")
	bus.connect("enemy_break_immune_changed", _on_immune)
	bus.connect("enemy_staggered", _on_staggered)
	bus.connect("enemy_staggered", _on_broken)
	bus.connect("perfect_chain_changed", _on_chain)
	bus.connect("execution_landed", _on_execution)
	bus.connect("battle_state_changed", func(_s: int) -> void: _refresh_execute())
	_sync()


## A fight (or a node) starts: everything shows the FSM as it is now (a carried chain, a fog stage).
func _sync() -> void:
	_on_staggered(bool(fsm._stunned["enemy"]))
	_on_immune(fsm.mech.break_immune)
	_on_chain(fsm.mech.chain, 0)
	_set_fog(fsm.mech.fog_on())
	_refresh_execute()


## After a Stagger the gauge takes nothing for a few enemy turns: the bar dims and the status row says how many are left.
func _on_immune(turns: int) -> void:
	if _immune_lbl == null: return
	_immune_lbl.visible = turns > 0
	_immune_lbl.text = Loc.t("BREAK PROOF %d") % turns
	hud.enemy_break_bar.modulate = Color(0.55, 0.62, 0.72, 0.6) if turns > 0 else Color.WHITE


# ------------------------------------------------------------------ EXECUTE

func _build_execute() -> void:
	_exec_btn = Button.new()
	_exec_btn.name = "ExecuteBtn"
	HudChrome.states(_exec_btn, "primary")   # an attack: primary; blood red stays for abandon and give up
	_exec_btn.custom_minimum_size = EXEC_SIZE
	_exec_btn.focus_mode = Control.FOCUS_NONE
	_exec_btn.top_level = true   # over the panel, outside the deck's layout: nothing moves when it shows
	var hb := HBoxContainer.new()
	hb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hb.alignment = BoxContainer.ALIGNMENT_CENTER
	hb.add_theme_constant_override("separation", 14)
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_exec_btn.add_child(hb)
	var skull: TextureRect = UiKit.icon_rect("skull", 58)
	skull.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	hb.add_child(skull)
	var col := VBoxContainer.new()
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	col.add_theme_constant_override("separation", -6)
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_child(col)
	var big := Label.new()
	big.text = "EXECUTE"
	UiTokens.style(big, "title", UiTokens.GOLD_LIGHT)
	big.add_theme_font_size_override("font_size", 46)
	col.add_child(big)
	var small := Label.new()
	var sk: Dictionary = fsm.mech.execution_skill(fsm)
	small.text = "%s  ·  0 AP" % Loc.t(str(sk.get("name", "")))
	UiTokens.style(small, "caption", UiTokens.TEXT)
	col.add_child(small)
	for l: Label in [big, small]:
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_exec_btn.pressed.connect(func() -> void: fsm.mech.try_execute(fsm))
	_exec_btn.visible = false
	hud.decision_box.add_child(_exec_btn)   # in the deck's tree: it hides with the deck (and the bot finds it there)
	for c: Control in [hud.ap_orbs_row, hud.decision_box]:
		c.item_rect_changed.connect(_place_execute)
	UiLive.shine(_exec_btn, 0.0)
	var tw: Tween = _exec_btn.create_tween().set_loops()   # it breathes while it is up
	tw.tween_property(_exec_btn, "modulate", Color(1.25, 1.12, 1.08), 0.42).set_trans(Tween.TRANS_SINE)
	tw.tween_property(_exec_btn, "modulate", Color.WHITE, 0.42).set_trans(Tween.TRANS_SINE)


## Level with the AP crystals, its right edge on the skills' right edge.
func _place_execute() -> void:
	var ap: Rect2 = hud.ap_orbs_row.get_global_rect()
	var deck: Rect2 = hud.decision_box.get_global_rect()
	_exec_btn.size = EXEC_SIZE
	_exec_btn.global_position = Vector2(deck.end.x - EXEC_SIZE.x, ap.get_center().y - EXEC_SIZE.y * 0.5).round()


func _refresh_execute() -> void:
	var on: bool = fsm.mech.can_execute(fsm)
	if on and not _exec_btn.visible:
		_place_execute()
		_exec_btn.visible = true
		UiMotion.pop_in(_exec_btn)
	elif not on:
		_exec_btn.visible = false


func _on_execution(killed: bool) -> void:
	var e: UnitActor = hud.enemy_actor
	ExecutionVfx.landed(hud.get_parent().get_node_or_null("BattleJuiceController"), e, killed, fsm.mech.execution_skill(fsm))   # cut in two and burnt to ash, or a burning scar
	if not killed:   # it stood the blow (a boss): the call goes on the banner, clear of STAGGERED and the damage number
		BattleThemeHelper.set_banner(hud.state_banner_bg, hud.state_banner, "EXECUTION", UiTokens.BLOOD_LIGHT, UiTokens.BLOOD, true)
		return
	_on_staggered(false)
	BattleThemeHelper.set_banner(hud.state_banner_bg, hud.state_banner, "EXECUTED  ·  BONUS GOLD", UiTokens.GOLD_LIGHT, UiTokens.BLOOD, true)


# ------------------------------------------------------------------ STAGGERED

func _on_staggered(on: bool) -> void:
	_staggered = on
	_stagger_lbl.visible = on
	hud.enemy_actor.set_staggered(on)
	var vr: Node2D = hud.enemy_actor.visual_root
	vr.modulate = Color(STAGGER_TINT.r, STAGGER_TINT.g, STAGGER_TINT.b, vr.modulate.a) if on else Color(1, 1, 1, vr.modulate.a)
	if on:
		_stagger_lbl.scale = Vector2(1.6, 1.6)
		var tw: Tween = _stagger_lbl.create_tween().set_ignore_time_scale(true)
		tw.tween_property(_stagger_lbl, "scale", Vector2.ONE, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_refresh_execute()


## The Break itself: a golden mirror shatters behind the enemy (data/karma_fx.json "enemy_break").
func _on_broken(on: bool) -> void:
	var host: Node = hud.get_parent().get_node_or_null("BattleJuiceController") if on else null
	if host != null: FxLayers.play(host, "enemy_break", {"enemy": hud.enemy_actor.global_position, "enemy_node": hud.enemy_actor})


func _process(delta: float) -> void:
	if not _staggered or hud == null:
		return
	var e: UnitActor = hud.enemy_actor
	_stagger_lbl.size = Vector2(420.0, 70.0)
	_stagger_lbl.pivot_offset = _stagger_lbl.size * 0.5
	_stagger_lbl.position = e.position + Vector2(-230.0, -440.0)
	_stagger_lbl.modulate.a = 0.0 if hud.hero_actor.current_pose == "skill_ultimate" else 0.75 + 0.25 * sin(float(Time.get_ticks_msec()) * 0.008)   # Aldric's ultimate hangs its eclipse there
	_glint_left -= delta
	if _glint_left <= 0.0:   # small cross glints wheel over its head: dazed
		_glint_left = 0.32
		var host: Node = hud.get_parent().get_node_or_null("BattleJuiceController")
		if host != null:
			VfxKit.flare(host, e.global_position + Vector2(randf_range(-70.0, 40.0), randf_range(-345.0, -300.0)), UiTokens.ICE_LIGHT, 26.0, 0.42)


# ------------------------------------------------------------------ Perfect Chain

func _build_chain() -> void:
	_chain_box = HBoxContainer.new()
	_chain_box.name = "PerfectChain"
	_chain_box.add_theme_constant_override("separation", 6)
	_chain_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_chain_lbl = Label.new()
	_chain_lbl.custom_minimum_size = Vector2(190.0, 0.0)
	UiTokens.style(_chain_lbl, "small", UiTokens.ICE_LIGHT)
	_chain_box.add_child(_chain_lbl)
	var ms: Array[int] = _milestone_ats()
	for i: int in range(PIPS):
		var pip := ColorRect.new()
		pip.custom_minimum_size = Vector2(18.0 if ms.has(i + 1) else 12.0, 28.0)
		pip.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_chain_box.add_child(pip)
		_pips.append(pip)
	hud.floating_layer.add_child(_chain_box)


func _milestone_ats() -> Array[int]:
	var out: Array[int] = []
	for m: Variant in CombatMech.cfg().get("perfectChain", {}).get("milestones", []):
		out.append(int((m as Dictionary).get("at", 0)))
	return out


func _on_chain(count: int, milestone: int) -> void:
	_chain_box.visible = count > 0 or milestone > 0
	var shown: int = milestone if milestone > 0 else count
	_chain_lbl.text = "PERFECT x%d" % shown
	var ms: Array[int] = _milestone_ats()
	for i: int in range(_pips.size()):
		var lit: bool = i < shown
		_pips[i].color = (UiTokens.GOLD_LIGHT if ms.has(i + 1) else UiTokens.ICE_LIGHT) if lit else Color(0.10, 0.09, 0.13, 0.85)
	var banner: Control = hud.state_banner_bg
	_chain_box.position = Vector2(hud.hero_card.position.x + 8.0, banner.position.y + banner.size.y + 12.0)
	if count > 0 or milestone > 0:
		UiMotion.pulse(_chain_box, 0.12 if milestone > 0 else 0.05)
	if milestone > 0:
		hud._spawn_floating_text(Loc.t("CHAIN %d: %s") % [milestone, CombatMech.milestone_text(milestone)], hud.hero_actor.position + Vector2(40, -350), UiTokens.GOLD_LIGHT, 38)
		VfxKit.later(self, 1.2, func() -> void: _on_chain(fsm.mech.chain, 0))   # the milestone stays up a beat, then the count as it is (0 after the last one wraps)


# ------------------------------------------------------------------ fog

## Drawn into a quarter-size SubViewport and scaled x4 (nearest): 4 px fog cells, a fraction of the fill cost. In the world (z 20), over the fighters, under the effects.
func _set_fog(on: bool) -> void:
	if not on:
		if _fog != null:
			_fog.queue_free()
			_fog = null
		return
	if _fog != null:
		return
	var vis: Vector2 = get_viewport().get_visible_rect().size
	var cells := Vector2i(ceili(vis.x / 4.0), ceili(vis.y / 4.0))
	_fog = Node2D.new()
	_fog.name = "BattleFog"
	_fog.z_index = 20
	var vp := SubViewport.new()
	vp.size = cells
	vp.transparent_bg = true
	vp.disable_3d = true
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	var rect := ColorRect.new()
	rect.size = Vector2(cells)
	var mat := ShaderMaterial.new()
	mat.shader = FOG_SHADER
	mat.set_shader_parameter("cells", Vector2(cells))
	rect.material = mat
	vp.add_child(rect)
	_fog.add_child(vp)
	var spr := Sprite2D.new()
	spr.texture = vp.get_texture()
	spr.centered = false
	spr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	spr.scale = Vector2(4.0, 4.0)
	var cam: Camera2D = hud.get_parent().get_node_or_null("Camera2D") as Camera2D
	spr.position = (cam.global_position if cam != null else vis * 0.5) - vis * 0.5
	_fog.add_child(spr)
	hud.get_parent().add_child.call_deferred(_fog)   # the scene may still be setting up its children (the first fight starts from BattleHUD._ready)
