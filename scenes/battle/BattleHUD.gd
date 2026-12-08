class_name BattleHUD
extends CanvasLayer
## Portrait combat HUD & modal controller driven by EventBus signals (no QTE).

const FLOATING_TEXT_SCENE: PackedScene = preload("res://scenes/ui/FloatingText.tscn")
const ThemeHelper = preload("res://scenes/battle/BattleThemeHelper.gd")
const Responsive = preload("res://scenes/ui/ResponsiveLayout.gd")

@export var fsm_path: NodePath = NodePath("../BattleFSM")
@export var hero_actor_path: NodePath = NodePath("../HeroActor")
@export var enemy_actor_path: NodePath = NodePath("../EnemyActor")

@onready var fsm: BattleFSM = get_node(fsm_path) as BattleFSM
@onready var hero_actor: UnitActor = get_node(hero_actor_path) as UnitActor
@onready var enemy_actor: UnitActor = get_node(enemy_actor_path) as UnitActor

@onready var hero_card: PanelContainer = $TopBars/HeroCard
@onready var hero_name_lbl: Label = $TopBars/HeroCard/VBox/HeroName
@onready var hero_hp_bar: ProgressBar = $TopBars/HeroCard/VBox/HeroHpBar
@onready var hero_hp_lbl: Label = $TopBars/HeroCard/VBox/HpRow/HeroHpLabel
@onready var ap_lbl: Label = $TopBars/HeroCard/VBox/HpRow/ApLabel
@onready var ap_orbs_row: HBoxContainer = $TopBars/HeroCard/VBox/ApOrbsRow

@onready var enemy_card: PanelContainer = $TopBars/EnemyCard
@onready var enemy_name_lbl: Label = $TopBars/EnemyCard/VBox/HeaderRow/EnemyName
@onready var wave_lbl: Label = $TopBars/EnemyCard/VBox/HeaderRow/WaveLabel
@onready var enemy_hp_bar: ProgressBar = $TopBars/EnemyCard/VBox/EnemyHpBar
@onready var enemy_hp_lbl: Label = $TopBars/EnemyCard/VBox/EnemyHpLabel
@onready var enemy_break_bar: ProgressBar = $TopBars/EnemyCard/VBox/EnemyBreakBar
@onready var intent_tag: PanelContainer = $TopBars/EnemyCard/VBox/IntentRow/IntentTag
@onready var intent_lbl: Label = $TopBars/EnemyCard/VBox/IntentRow/IntentTag/IntentLabel

@onready var state_banner_bg: PanelContainer = $StateBannerBg
@onready var state_banner: Label = $StateBannerBg/StateBanner
@onready var strike_meter: ProgressBar = $StrikeMeter
@onready var floating_layer: Control = $FloatingTextLayer
@onready var stone_frame: PanelContainer = $BottomPanel/StoneInnerFrame
@onready var decision_box: VBoxContainer = $BottomPanel/PlayerDecisionBox
@onready var skill_buttons_box: VBoxContainer = $BottomPanel/PlayerDecisionBox/SkillButtons
@onready var action_hint_lbl: Label = $BottomPanel/ActionHintLabel
@onready var defense_box: HBoxContainer = $BottomPanel/DefenseButtons
@onready var dodge_btn: Button = $BottomPanel/DefenseButtons/DodgeBtn
@onready var parry_btn: Button = $BottomPanel/DefenseButtons/ParryBtn

@onready var modal_overlay: ColorRect = $ModalOverlay
@onready var revive_card: PanelContainer = $ModalOverlay/ReviveCard
@onready var victory_card: PanelContainer = $ModalOverlay/VictoryCard
@onready var defeat_card: PanelContainer = $ModalOverlay/DefeatCard
@onready var loot_summary_lbl: Label = $ModalOverlay/VictoryCard/VBox/LootSummaryLabel
@onready var double_loot_btn: Button = $ModalOverlay/VictoryCard/VBox/DoubleLootBtn

var _prev_player_hp: int = -1
var _prev_enemy_hp: int = -1
var _prev_ap: int = -1
var _last_wave_idx: int = -1
var _double_loot_claimed: bool = false
var _pending_ad_purpose: String = ""
var _skill_btn_map: Dictionary = {}
var _ap_orbs: Array[Panel] = []
var _strike_tween: Tween

func _ready() -> void:
	var bg_node: TextureRect = get_parent().get_node_or_null("BgTexture") as TextureRect
	if bg_node != null and ResourceLoader.exists("res://assets/sprites/backgrounds/bg_battle.png"):
		bg_node.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		bg_node.texture = load("res://assets/sprites/backgrounds/bg_battle.png")
		bg_node.visible = true
		var floor_poly: Polygon2D = get_parent().get_node_or_null("ArenaFloor") as Polygon2D
		if floor_poly != null:
			floor_poly.visible = false
	ThemeHelper.apply_hud_theme(hero_card, enemy_card, stone_frame, hero_hp_bar, enemy_hp_bar, enemy_break_bar, strike_meter, dodge_btn, parry_btn)
	ThemeHelper.set_banner(state_banner_bg, state_banner, "YOUR TURN", Color(0.92, 0.90, 0.84), Color(0.45, 0.40, 0.32), false)
	_apply_responsive_layout()
	if get_viewport() != null:
		get_viewport().size_changed.connect(_apply_responsive_layout)
	_connect_signals()
	_start_configured_battle()

func _apply_responsive_layout() -> void:
	Responsive.apply_battle_scene_layout(get_parent(), self, hero_actor, enemy_actor)

func _connect_signals() -> void:
	var bus: Node = get_tree().root.get_node("EventBus")
	var pairs: Array = [
		["battle_state_changed", _on_battle_state_changed], ["unit_hp_changed", _on_unit_hp_changed],
		["enemy_break_changed", _on_enemy_break_changed], ["player_ap_changed", _on_player_ap_changed],
		["enemy_intent_updated", _on_enemy_intent_updated], ["player_action_started", _on_player_action_started],
		["player_action_impact", _on_player_action_impact], ["enemy_telegraph_cue", _on_enemy_telegraph_cue],
		["enemy_strike_frame_started", _on_enemy_strike_frame_started], ["defense_resolved", _on_defense_resolved],
		["counterattack_triggered", _on_counterattack_triggered], ["ad_reward_granted", _on_ad_reward_granted],
		["ad_failed_or_closed", _on_ad_failed_or_closed],
	]
	for p: Array in pairs:
		bus.connect(str(p[0]), p[1])
	dodge_btn.pressed.connect(_submit_defense.bind("DODGE"))
	parry_btn.pressed.connect(_submit_defense.bind("PARRY"))
	$ModalOverlay/ReviveCard/VBox/ReviveAdBtn.pressed.connect(_trigger_rewarded_ad.bind("revive"))
	$ModalOverlay/ReviveCard/VBox/GiveUpBtn.pressed.connect(func() -> void: fsm.resolve_revive(false))
	double_loot_btn.pressed.connect(_trigger_rewarded_ad.bind("double_loot"))
	$ModalOverlay/VictoryCard/VBox/ContinueBtn.pressed.connect(_on_victory_continue)
	$ModalOverlay/DefeatCard/VBox/RetryBtn.pressed.connect(_start_configured_battle)
	$ModalOverlay/DefeatCard/VBox/HomeBtn.pressed.connect(_return_home_or_restart)

func _start_configured_battle() -> void:
	_prev_player_hp = -1; _prev_enemy_hp = -1; _prev_ap = -1; _last_wave_idx = -1
	_double_loot_claimed = false; _pending_ad_purpose = ""
	var data: Dictionary = get_tree().root.get_node("SaveManager").get("data")
	var prog: Dictionary = data.get("progression", {})
	var hero_id: String = str(data.get("roster", {}).get("selectedHeroId", "hero_ronin"))
	fsm.start_battle(hero_id, int(prog.get("selectedChapter", 1)), int(prog.get("selectedStage", 1)))
	hero_name_lbl.text = str(fsm.hero_data.get("name", "Ashen Ronin"))
	_ap_orbs = ThemeHelper.build_ap_orbs(ap_orbs_row, fsm.player_max_ap)
	ThemeHelper.update_ap_orbs(_ap_orbs, fsm.player_ap, -1)
	_prev_ap = fsm.player_ap
	hero_actor.set_home_position(hero_actor.position)
	hero_actor.setup_unit(str(fsm.hero_data.get("id", "hero_ronin")), true, false)
	_sync_enemy_header()
	_rebuild_skill_buttons()

func _sync_enemy_header() -> void:
	if _last_wave_idx == fsm.wave_index: return
	_last_wave_idx = fsm.wave_index
	var tier: String = str(fsm.enemy_data.get("tier", "NORMAL"))
	enemy_name_lbl.text = str(fsm.enemy_data.get("name", "Enemy"))
	wave_lbl.text = "Wave %d/%d" % [fsm.wave_index + 1, maxi(1, fsm.waves.size())]
	enemy_actor.set_home_position(enemy_actor.position)
	enemy_actor.setup_unit(str(fsm.enemy_data.get("id", "enemy_hollow_footman")), false, tier == "BOSS")

func _rebuild_skill_buttons() -> void:
	for child: Node in skill_buttons_box.get_children():
		child.queue_free()
	_skill_btn_map.clear()
	var dm: Node = get_tree().root.get_node("DataManager")
	var ids: Array[String] = [str(fsm.hero_data.get("basicAttackId", ""))]
	for sid: Variant in fsm.hero_data.get("skillIds", []): ids.append(str(sid))
	for sid: String in ids:
		var sk: Dictionary = dm.call("get_skill", sid)
		if sk.is_empty(): continue
		var btn := Button.new()
		btn.custom_minimum_size = Vector2(0, 126)
		btn.add_theme_font_size_override("font_size", 30)
		ThemeHelper.style_skill_button(btn)
		var ap_cost: int = int(sk.get("apCost", 0))
		var tag: String = "+%d AP" % int(sk.get("apGain", 0)) if ap_cost == 0 else "-%d AP" % ap_cost
		btn.text = "%s   [%s]   (Break %d)" % [str(sk.get("name", sid)).to_upper(), tag, int(sk.get("breakDamage", 0))]
		btn.pressed.connect(func() -> void: fsm.submit_player_action(sid))
		skill_buttons_box.add_child(btn)
		_skill_btn_map[sid] = {"btn": btn, "cost": ap_cost}
	_refresh_skill_buttons(fsm.player_ap)

func _refresh_skill_buttons(current_ap: int) -> void:
	for entry: Dictionary in _skill_btn_map.values():
		(entry["btn"] as Button).disabled = current_ap < int(entry["cost"])

func _on_battle_state_changed(new_state: int) -> void:
	decision_box.visible = new_state == BattleFSM.State.PLAYER_DECISION
	action_hint_lbl.visible = new_state in [BattleFSM.State.PLAYER_ACTION, BattleFSM.State.PLAYER_COUNTERATTACK]
	defense_box.visible = new_state in [BattleFSM.State.ENEMY_TELEGRAPH, BattleFSM.State.ENEMY_HIT_RESOLVE]
	modal_overlay.visible = new_state in [BattleFSM.State.REVIVE_PROMPT, BattleFSM.State.BATTLE_VICTORY, BattleFSM.State.BATTLE_DEFEAT]
	revive_card.visible = new_state == BattleFSM.State.REVIVE_PROMPT
	victory_card.visible = new_state == BattleFSM.State.BATTLE_VICTORY
	defeat_card.visible = new_state == BattleFSM.State.BATTLE_DEFEAT
	match new_state:
		BattleFSM.State.PLAYER_DECISION:
			_sync_enemy_header(); _reset_strike_meter(); enemy_actor.return_to_home(0.28)
			ThemeHelper.set_banner(state_banner_bg, state_banner, "YOUR TURN", Color(0.94, 0.91, 0.84), Color(0.45, 0.40, 0.32), false)
		BattleFSM.State.ENEMY_TELEGRAPH:
			_reset_strike_meter(); enemy_actor.set_pose("telegraph")
			ThemeHelper.set_banner(state_banner_bg, state_banner, "INCOMING ATTACK", Color(1.0, 0.82, 0.44), Color(0.75, 0.56, 0.24), false)
		BattleFSM.State.BATTLE_VICTORY:
			_reset_strike_meter(); enemy_actor.play_defeated(); _update_victory_modal()
		BattleFSM.State.BATTLE_DEFEAT:
			_reset_strike_meter(); hero_actor.play_defeated()

func _on_player_action_started(skill_name: String, is_counter: bool) -> void:
	action_hint_lbl.text = "%s!" % skill_name.to_upper()
	if is_counter:
		ThemeHelper.set_banner(state_banner_bg, state_banner, "COUNTERATTACK! %s" % skill_name.to_upper(), Color(1.0, 0.84, 0.36), Color(0.95, 0.26, 0.28), true)
	else:
		ThemeHelper.set_banner(state_banner_bg, state_banner, skill_name.to_upper(), Color(1.0, 0.90, 0.52), Color(0.86, 0.62, 0.24), true)
	hero_actor.play_attack_dash(enemy_actor.position.x, is_counter)

func _on_player_action_impact(_skill_name: String, _dmg: int, is_crit: bool) -> void:
	if is_crit: _spawn_floating_text("CRITICAL!", enemy_actor.position + Vector2(0, -315), Color(1.0, 0.78, 0.26), 36)

func _on_unit_hp_changed(is_player: bool, current_hp: int, max_hp: int) -> void:
	if is_player:
		hero_hp_bar.max_value = max_hp; hero_hp_bar.value = current_hp
		hero_hp_lbl.text = "%d / %d" % [current_hp, max_hp]
		if _prev_player_hp > current_hp:
			hero_actor.play_hurt()
			_spawn_floating_text("-%d" % (_prev_player_hp - current_hp), hero_actor.position + Vector2(0, -245), Color(1.0, 0.30, 0.35), 40)
		_prev_player_hp = current_hp
	else:
		enemy_hp_bar.max_value = max_hp; enemy_hp_bar.value = current_hp
		enemy_hp_lbl.text = "%d / %d" % [current_hp, max_hp]
		if _prev_enemy_hp > current_hp:
			enemy_actor.play_hurt()
			_spawn_floating_text("-%d" % (_prev_enemy_hp - current_hp), enemy_actor.position + Vector2(0, -255), Color(1.0, 0.90, 0.42), 44)
		_prev_enemy_hp = current_hp

func _on_enemy_break_changed(current_break: int, max_break: int) -> void:
	enemy_break_bar.max_value = max_break; enemy_break_bar.value = current_break
	if max_break > 0 and current_break >= max_break:
		_spawn_floating_text("GUARD BREAK!", enemy_actor.position + Vector2(0, -305), Color(0.42, 0.95, 1.0), 40)

func _on_player_ap_changed(current_ap: int, max_ap: int) -> void:
	ap_lbl.text = "AP %d/%d" % [current_ap, max_ap]
	if _ap_orbs.size() != max_ap: _ap_orbs = ThemeHelper.build_ap_orbs(ap_orbs_row, max_ap)
	ThemeHelper.update_ap_orbs(_ap_orbs, current_ap, _prev_ap)
	_prev_ap = current_ap; _refresh_skill_buttons(current_ap)

func _on_enemy_intent_updated(intent_icon: String, hit_count: int) -> void:
	ThemeHelper.style_intent_tag(intent_tag, intent_lbl, intent_icon, hit_count)

func _unhandled_input(event: InputEvent) -> void:
	if fsm.current_state in [BattleFSM.State.ENEMY_HIT_RESOLVE, BattleFSM.State.ENEMY_TELEGRAPH]:
		if event.is_action_pressed("ui_left"): _submit_defense("DODGE")
		elif event.is_action_pressed("ui_right") or event.is_action_pressed("ui_accept"): _submit_defense("PARRY")

func _submit_defense(action: String) -> void:
	var res: Dictionary = fsm.submit_defense_tap(action)
	var outcome: String = str(res.get("result", ""))
	if outcome == "MISS_WINDOW": _spawn_floating_text("TOO EARLY!", hero_actor.position + Vector2(0, -255), Color(0.85, 0.62, 0.35), 28)
	elif outcome == "LOCKED_OUT": _spawn_floating_text("LOCKED!", hero_actor.position + Vector2(0, -255), Color(0.70, 0.40, 0.45), 26)
	elif not bool(res.get("accepted", false)) and fsm.current_state == BattleFSM.State.ENEMY_TELEGRAPH:
		_spawn_floating_text("WAIT FOR STRIKE!", hero_actor.position + Vector2(0, -255), Color(0.85, 0.75, 0.50), 26)

func _reset_strike_meter() -> void:
	if _strike_tween != null and _strike_tween.is_valid(): _strike_tween.kill()
	strike_meter.visible = false; strike_meter.value = 0.0

func _on_enemy_telegraph_cue(can_parry: bool, time_to_impact_ms: int) -> void:
	var lead_ms: int = int(fsm.player_stats.get("parryWindowMs", 120)) if can_parry else int(fsm.player_stats.get("dodgeWindowMs", 200))
	enemy_actor.play_telegraph_approach(hero_actor.position.x, float(maxi(100, time_to_impact_ms - lead_ms)) / 1000.0)
	var col: Color = Color(1.0, 0.86, 0.44) if can_parry else Color(1.0, 0.30, 0.36)
	ThemeHelper.set_banner(state_banner_bg, state_banner, "TELEGRAPH: PREPARE PARRY" if can_parry else "UNBLOCKABLE: PREPARE DODGE", col, col.darkened(0.25), false)
	_reset_strike_meter(); strike_meter.visible = true
	ThemeHelper.style_progress_bar(strike_meter, col, Color(0.07, 0.07, 0.10, 0.92), col.darkened(0.35))
	_strike_tween = create_tween()
	_strike_tween.tween_property(strike_meter, "value", 100.0, float(maxi(120, time_to_impact_ms)) / 1000.0)

func _on_enemy_strike_frame_started(can_parry: bool, _active_window_ms: int) -> void:
	enemy_actor.play_strike_lunge()
	var col: Color = Color(1.0, 0.94, 0.36) if can_parry else Color(1.0, 0.22, 0.30)
	ThemeHelper.set_banner(state_banner_bg, state_banner, "PARRY NOW!" if can_parry else "DODGE NOW!", col, col, true)
	var btn: Button = parry_btn if can_parry else dodge_btn
	var tw: Tween = btn.create_tween()
	tw.tween_property(btn, "modulate", Color(1.35, 1.35, 1.35), 0.06)
	tw.tween_property(btn, "modulate", Color.WHITE, 0.16)
	_spawn_floating_text("STRIKE!" if can_parry else "UNBLOCKABLE!", enemy_actor.position + Vector2(-30, -305), col, 34)

func _on_defense_resolved(result: String, _damage_taken: int) -> void:
	_reset_strike_meter()
	if result == "PARRY":
		enemy_actor.play_clash_recoil(); hero_actor.play_parry_dodge(true, false)
		_spawn_floating_text("PARRY! +1 AP", hero_actor.position + Vector2(36, -280), Color(1.0, 0.91, 0.45), 40)
	elif result == "PERFECT_DODGE":
		hero_actor.play_parry_dodge(false, true)
		_spawn_floating_text("PERFECT DODGE!", hero_actor.position + Vector2(-18, -280), Color(0.40, 0.95, 1.0), 38)
	elif result == "DODGE":
		hero_actor.play_parry_dodge(false, false)
		_spawn_floating_text("DODGE", hero_actor.position + Vector2(-18, -255), Color(0.75, 0.85, 0.95), 30)

func _on_counterattack_triggered() -> void:
	ThemeHelper.set_banner(state_banner_bg, state_banner, "COUNTERATTACK!", Color(1.0, 0.85, 0.35), Color(0.95, 0.28, 0.28), true)
	_spawn_floating_text("COUNTER!", hero_actor.position + Vector2(90, -310), Color(1.0, 0.72, 0.28), 44)

func _update_victory_modal() -> void:
	var cleared: Dictionary = get_tree().root.get_node("SaveManager").get("data").get("progression", {}).get("clearedStages", {})
	var rew: Dictionary = CombatFormula.compute_victory_rewards(fsm.stage_data, cleared, _double_loot_claimed)
	loot_summary_lbl.text = "Gold: +%d\nStones: +%d\nGems: +%d" % [int(rew["gold"]), int(rew["upgradeStones"]), int(rew["gems"])]
	double_loot_btn.disabled = _double_loot_claimed

func _trigger_rewarded_ad(purpose: String) -> void:
	_pending_ad_purpose = purpose
	var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
	if mon != null: mon.call("show_rewarded_ad", purpose); return
	await get_tree().create_timer(0.4).timeout; _on_ad_reward_granted(purpose)

func _on_ad_reward_granted(placement_id: String) -> void:
	if placement_id != _pending_ad_purpose: return
	_pending_ad_purpose = ""
	if placement_id == "revive": fsm.resolve_revive(true)
	elif placement_id == "double_loot": _double_loot_claimed = true; _update_victory_modal()

func _on_ad_failed_or_closed(placement_id: String) -> void:
	if placement_id == _pending_ad_purpose: _pending_ad_purpose = ""

func _on_victory_continue() -> void:
	fsm.commit_victory_rewards(_double_loot_claimed); _return_home_or_restart()

func _return_home_or_restart() -> void:
	if ResourceLoader.exists("res://scenes/home/MainHome.tscn"): get_tree().change_scene_to_file("res://scenes/home/MainHome.tscn")
	else: _start_configured_battle()

func _spawn_floating_text(txt: String, pos: Vector2, col: Color, size: int) -> void:
	var ft: FloatingText = FLOATING_TEXT_SCENE.instantiate() as FloatingText
	ft.position = pos; floating_layer.add_child(ft); ft.popup(txt, col, size)
