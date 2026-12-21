class_name MiasmaHud
extends Node
## The battle screen's side of Tử Khí (EnemyPassives "deathMiasma", Veyrath): under the hero's feet "MIASMA" and one skull mark per stack
## (the kit's tu_khi_mark sheet, lit marks flickering through its frames, the rest dark), stacked with the other rows (HeroRows); violet
## wisps rising off the hero while stacks run (more stacks, more wisps); per new stack a mark flares on the hero's chest and
## "MIASMA n/5". Attached by PassiveHud (only when the enemy has the passive); a second attach only rebinds the FSM.

const COL: Color = Color("c84bff")
const DARK: Color = Color("5a1f6e")
const SHEET: String = "res://assets/sprites/vfx/enemy_veyrath/tu_khi_mark"
const CHEST: Vector2 = Vector2(0.0, -190.0)

var hud: BattleHUD
var fsm: BattleFSM
var _row: _Row
var _wisps: CPUParticles2D
var _poll: float = 0.0


class _Row extends Control:
	const FS: int = 28
	const MARK_PX: float = 2.0
	var stacks: int = 0
	var total: int = 5
	var tex: Texture2D
	var frame: int = 0

	func _draw() -> void:
		if stacks <= 0 or tex == null: return
		var f: Font = UiTokens.bold_font()
		var word: String = Loc.t("MIASMA")
		var tw: float = f.get_string_size(word, HORIZONTAL_ALIGNMENT_LEFT, -1, FS).x
		var cell: float = 24.0 * MARK_PX
		var w: float = tw + 10.0 + float(total) * (cell - 4.0)
		var x: float = -w * 0.5
		draw_string_outline(f, Vector2(x, 0.0), word, HORIZONTAL_ALIGNMENT_LEFT, -1, FS, 8, UiTokens.INK)
		draw_string(f, Vector2(x, 0.0), word, HORIZONTAL_ALIGNMENT_LEFT, -1, FS, COL)
		x += tw + 10.0
		for i: int in range(total):
			var lit: bool = i < stacks
			var src := Rect2(float((frame + i) % 4 if lit else 0) * 24.0, 0.0, 24.0, 24.0)
			var dst := Rect2(Vector2(x, -cell * 0.5 - 10.0), Vector2(cell, cell))
			draw_texture_rect_region(tex, dst, src, Color.WHITE if lit else Color(0.35, 0.3, 0.4, 0.55))
			x += cell - 4.0


static func attach(h: BattleHUD, f: BattleFSM) -> MiasmaHud:
	var old: MiasmaHud = h.get_node_or_null("MiasmaHud") as MiasmaHud
	if old != null:
		old.fsm = f
		old._poll = 0.0
		return old
	var m := MiasmaHud.new()
	m.name = "MiasmaHud"
	m.hud = h
	m.fsm = f
	h.add_child(m)
	m._build()
	return m


func _build() -> void:
	_row = _Row.new()
	_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_row.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_row.tex = load(SHEET + "/sheet.png") as Texture2D
	hud.floating_layer.add_child(_row)
	get_tree().root.get_node("EventBus").connect("enemy_passive", _on_passive)
	_build_fx.call_deferred()


func _build_fx() -> void:
	var world: Node = hud.hero_actor.get_parent()
	_wisps = EnemyFxKit.emitter(world, EnemyFxKit.pixel(), 14, 1.4, Vector2(0, -60), Vector2.UP, 25.0, 20.0, 60.0, 5.0, 8.0,
			EnemyFxKit.fade([Color("f4d6ff"), COL, DARK, Color(DARK, 0.0)]))
	_wisps.z_as_relative = false
	_wisps.z_index = 40
	_wisps.one_shot = false
	_wisps.explosiveness = 0.0
	_wisps.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	_wisps.emission_rect_extents = Vector2(46.0, 90.0)
	_wisps.emitting = false


func _on_passive(kind: String, value: int) -> void:
	if kind != "miasma" or fsm == null or fsm.passives.miasma.is_empty(): return
	FxFlip.play(hud.hero_actor.get_parent(), SHEET, hud.hero_actor.to_global(CHEST), {"px": 4.0, "z": 40, "loop": true, "life": 0.5})   # the mark lands on the chest (its sheet loops: two turns of it)
	hud._spawn_floating_text(Loc.t("MIASMA %d/%d") % [value, int(fsm.passives.miasma.get("max", 5))], hud.hero_actor.position + Vector2(0.0, -380.0), COL, 34)
	_poll = 0.0


func _process(delta: float) -> void:
	if hud == null or fsm == null or _row == null: return
	_row.position = hud.hero_actor.position + Vector2(0.0, HeroRows.y(hud, "miasma", _row.stacks > 0))
	if _wisps != null: _wisps.global_position = hud.hero_actor.to_global(CHEST)
	_poll -= delta
	if _poll > 0.0: return
	_poll = 0.125   # the lit marks step through the sheet's 4 frames at 8 fps
	var n: int = EnemyPassives.miasma_stacks(fsm._statuses["player"] as Array) if not fsm.passives.miasma.is_empty() else 0
	_row.frame = (_row.frame + 1) % 4
	_row.stacks = n
	_row.total = maxi(1, int(fsm.passives.miasma.get("max", 5)))
	_row.queue_redraw()
	if _wisps != null:
		_wisps.emitting = n > 0 and fsm.player_hp > 0
		if n > 0 and _wisps.amount != 6 + 3 * n: _wisps.amount = 6 + 3 * n   # more stacks, more wisps (a change restarts the emitter)
