class_name BattleHUD
extends CanvasLayer
## Portrait combat HUD & modal controller driven by EventBus signals (Expedition, Shields, Feints, no QTE). Strike cues: HudCues; Stagger, Execution, Perfect Chain, fog: CombatMechHud.

const FLOATING_TEXT_SCENE: PackedScene = preload("res://scenes/ui/FloatingText.tscn")
const ThemeHelper = preload("res://scenes/battle/BattleThemeHelper.gd")
const Responsive = preload("res://scenes/ui/ResponsiveLayout.gd")
const ExpOverlayScript = preload("res://scenes/battle/ExpeditionOverlay.gd")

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
@onready var state_banner_bg: PanelContainer = $StateBannerBg
@onready var state_banner: Label = $StateBannerBg/StateBanner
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
var _prev_shield: int = 0
var _prev_break: int = 0
var _last_wave_idx: int = -1
var _double_loot_claimed: bool = false
var _pending_ad_purpose: String = ""
var _skill_btn_map: Dictionary = {}
var moves: EnemyMoveDirector   # the enemy's attack clips, approach, pushes and the hero kept behind for a reaction
var _ap_orbs: Array[Panel] = []
var _exp_overlay: ExpeditionOverlay
var _pause: PauseMenu
var _hero_fx: HudFx.BarFx
var _enemy_fx: HudFx.BarFx
var _break_fx: HudFx.BarFx

func _ready() -> void:
	var bg_node: TextureRect = get_parent().get_node_or_null("BgTexture") as TextureRect
	if bg_node != null and ResourceLoader.exists("res://assets/sprites/backgrounds/bg_battle.png"):
		bg_node.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; bg_node.texture = load("res://assets/sprites/backgrounds/bg_battle.png"); bg_node.visible = true
		var floor_poly: Polygon2D = get_parent().get_node_or_null("ArenaFloor") as Polygon2D
		if floor_poly != null: floor_poly.visible = false
	ThemeHelper.apply_hud_theme(hero_card, enemy_card, stone_frame, hero_hp_bar, enemy_hp_bar, enemy_break_bar, dodge_btn, parry_btn); ThemeHelper.style_end_modals(self, dodge_btn, parry_btn); HudStyle.apply(self)
	ThemeHelper.set_banner(state_banner_bg, state_banner, "", Color(0.92, 0.90, 0.84), Color(0.45, 0.40, 0.32), false)   # no banner on the hero's turn
	_exp_overlay = ExpOverlayScript.new() as ExpeditionOverlay
	add_child(_exp_overlay); _exp_overlay.setup(self, fsm)
	_hero_fx = HudFx.attach(hero_hp_bar, false); _enemy_fx = HudFx.attach(enemy_hp_bar, true); _break_fx = HudFx.attach(enemy_break_bar, true)   # the enemy's bars fill from the right: the HUD mirrors
	_pause = PauseMenu.attach(self); _pause.exit_confirmed.connect(_on_home_pressed)
	_apply_responsive_layout()
	if get_viewport() != null: get_viewport().size_changed.connect(_apply_responsive_layout); Responsive.on_safe_area_changed(self, _apply_responsive_layout)
	_connect_signals(); moves = EnemyMoveDirector.new(); add_child(moves); moves.setup(self); _start_configured_battle()

func _apply_responsive_layout() -> void:
	Responsive.apply_battle_scene_layout(get_parent(), self, hero_actor, enemy_actor)

func _connect_signals() -> void:
	var bus: Node = get_tree().root.get_node("EventBus")
	var pairs: Array = [
		["battle_state_changed", _on_battle_state_changed], ["unit_hp_changed", _on_unit_hp_changed], ["unit_healed", _on_unit_healed],
		["enemy_break_changed", _on_enemy_break_changed], ["enemy_shield_changed", _on_enemy_shield_changed], ["player_ap_changed", _on_player_ap_changed],
		["player_action_started", _on_player_action_started],
		["player_action_impact", _on_player_action_impact], ["status_detonated", _on_status_detonated], ["enemy_telegraph_cue", func(cp: bool, ms: int) -> void: HudCues.telegraph(self, cp, ms)],
		["enemy_feint_cue", func(_ms: int) -> void: HudCues.feint(self)], ["enemy_strike_frame_started", func(cp: bool, _w: int) -> void: HudCues.strike(self, cp)], ["defense_resolved", _on_defense_resolved],
		["counterattack_triggered", _on_counterattack_triggered], ["karma_changed", func(_s: Dictionary) -> void: _refresh_skill_buttons(fsm.player_ap)], ["ad_reward_granted", _on_ad_reward_granted], ["ad_failed_or_closed", _on_ad_failed_or_closed],
	]
	for p: Array in pairs: bus.connect(str(p[0]), p[1])
	dodge_btn.pressed.connect(_submit_defense.bind("DODGE")); parry_btn.pressed.connect(_submit_defense.bind("PARRY"))
	$ModalOverlay/ReviveCard/VBox/ReviveAdBtn.pressed.connect(_trigger_rewarded_ad.bind("expedition_second_wind"))
	$ModalOverlay/ReviveCard/VBox/GiveUpBtn.pressed.connect(func() -> void: fsm.resolve_revive(false))
	double_loot_btn.pressed.connect(_trigger_rewarded_ad.bind("boss_double_loot"))
	$ModalOverlay/VictoryCard/VBox/ContinueBtn.pressed.connect(_on_victory_continue)
	$ModalOverlay/DefeatCard/VBox/RetryBtn.pressed.connect(_on_retry_pressed)
	$ModalOverlay/DefeatCard/VBox/HomeBtn.pressed.connect(_on_home_pressed)

func _start_configured_battle() -> void:
	_double_loot_claimed = false; _pending_ad_purpose = ""
	var data: Dictionary = get_tree().root.get_node("SaveManager").get("data")
	var prog: Dictionary = data.get("progression", {})
	var hero_id: String = str(data.get("roster", {}).get("selectedHeroId", SaveMigration.DEFAULT_HERO))
	var em: Node = get_tree().root.get_node_or_null("ExpeditionManager")
	if em != null and bool(em.get("active_run")):
		_exp_overlay.begin_or_resume_expedition(hero_id)
	else:
		fsm.start_battle(hero_id, int(prog.get("selectedChapter", 1)), int(prog.get("selectedStage", 1)))
		sync_combat_actors()

func sync_combat_actors() -> void:
	if fsm.hero_data.is_empty(): return
	_prev_player_hp = fsm.player_hp; _prev_enemy_hp = fsm.enemy_hp; _prev_ap = fsm.player_ap; _prev_shield = fsm.enemy_shield; _last_wave_idx = -1
	hero_name_lbl.text = str(fsm.hero_data.get("name", "Hero"))
	hero_hp_bar.max_value = fsm.player_max_hp; _hero_fx.reset(fsm.player_hp); hero_hp_lbl.text = "%d / %d" % [fsm.player_hp, fsm.player_max_hp]
	enemy_hp_bar.max_value = fsm.enemy_max_hp; _enemy_fx.reset(fsm.enemy_hp)
	_ap_orbs = ThemeHelper.build_ap_orbs(ap_orbs_row, fsm.player_max_ap)
	ThemeHelper.update_ap_orbs(_ap_orbs, fsm.player_ap, -1)
	hero_actor.set_home_position(hero_actor.position)
	hero_actor.setup_unit(str(fsm.hero_data.get("id", SaveMigration.DEFAULT_HERO)), true, false); FxWarm.hero(fsm.hero_data)
	_sync_enemy_header(); _refresh_enemy_hp_text()
	_skill_btn_map = SkillDeck.rebuild(decision_box, skill_buttons_box, get_tree().root.get_node("DataManager"), fsm.hero_data, fsm.player_stats, func(sid: String) -> void: fsm.submit_player_action(sid), fsm.skip_turn)
	_refresh_skill_buttons(fsm.player_ap); KarmaHud.attach(self, fsm, hero_card.get_node("VBox/StatusRow") as Control, enemy_card.get_node("VBox/StatusRow") as Control)
	CombatMechHud.attach(self, fsm); PassiveHud.attach(self, fsm); RelicHud.attach(self, fsm); AffixHud.attach(self, fsm)   # EXECUTE, STAGGERED, Perfect Chain, fog; enemy passives; the hero's Relics; a Survival enemy's affixes

func _sync_enemy_header() -> void:
	if _last_wave_idx == fsm.wave_index: return
	_last_wave_idx = fsm.wave_index
	var tier: String = str(fsm.enemy_data.get("tier", "NORMAL"))
	enemy_name_lbl.text = str(fsm.enemy_data.get("name", "Enemy"))
	HudStyle.enemy_title(self, str(fsm.enemy_data.get("title", ""))); HudStyle.enemy_rank(self, str(fsm.enemy_data.get("rank", "")))   # the rank badge: B blue, A orange, S gold
	var em: Node = get_tree().root.get_node_or_null("ExpeditionManager")
	if em != null and bool(em.get("active_run")):
		var fl: String = ExpeditionModalBuilder.format_floor(em)   # the Abyss / Trial floor
		wave_lbl.text = fl.capitalize() if not fl.is_empty() else (Loc.t("Node %d/%d") % [int(em.get("node_index")) + 1, maxi(1, (em.get("nodes") as Array).size())]); wave_lbl.visible = false   # the top band's run chip says it
	else: wave_lbl.text = Loc.t("Wave %d/%d") % [fsm.wave_index + 1, maxi(1, fsm.waves.size())]; wave_lbl.visible = true
	enemy_actor.set_home_position(enemy_actor.position)
	enemy_actor.setup_unit(str(fsm.enemy_data.get("id", "enemy_gargoyle")), false, tier == "BOSS"); FxWarm.enemy(str(fsm.enemy_data.get("id", "")))

func _refresh_skill_buttons(current_ap: int) -> void:
	SkillDeck.refresh(_skill_btn_map, fsm, current_ap)

func _on_battle_state_changed(new_state: int) -> void:
	decision_box.visible = new_state == BattleFSM.State.PLAYER_DECISION
	action_hint_lbl.visible = new_state in [BattleFSM.State.PLAYER_ACTION, BattleFSM.State.PLAYER_COUNTERATTACK]
	defense_box.visible = new_state in [BattleFSM.State.ENEMY_TELEGRAPH, BattleFSM.State.ENEMY_HIT_RESOLVE]
	if new_state == BattleFSM.State.BATTLE_VICTORY:
		enemy_actor.play_defeated()
		if _exp_overlay != null and _exp_overlay.handle_battle_victory(): modal_overlay.visible = false; _pause.set_available(false); return   # no pause over the expedition dialogs
		_update_victory_modal()
	elif new_state == BattleFSM.State.BATTLE_DEFEAT:
		hero_actor.play_defeated()
		if _exp_overlay != null and _exp_overlay.handle_battle_defeat(): modal_overlay.visible = false; _pause.set_available(false); return
	elif new_state == BattleFSM.State.REVIVE_PROMPT: $ModalOverlay/ReviveCard/VBox/ReviveAdBtn.disabled = not _is_online()
	elif new_state == BattleFSM.State.PLAYER_DECISION:
		_sync_enemy_header(); enemy_actor.return_to_home(0.28)
		ThemeHelper.set_banner(state_banner_bg, state_banner, "", Color(0.94, 0.91, 0.84), Color(0.45, 0.40, 0.32), false)
	elif new_state == BattleFSM.State.ENEMY_TELEGRAPH:
		if not moves.begin(): enemy_actor.set_pose("telegraph")   # a rig enemy's hits have their own clips
		ThemeHelper.set_banner(state_banner_bg, state_banner, "INCOMING ATTACK", Color(1.0, 0.82, 0.44), Color(0.75, 0.56, 0.24), false)
	modal_overlay.visible = new_state in [BattleFSM.State.REVIVE_PROMPT, BattleFSM.State.BATTLE_VICTORY, BattleFSM.State.BATTLE_DEFEAT]
	revive_card.visible = new_state == BattleFSM.State.REVIVE_PROMPT
	victory_card.visible = new_state == BattleFSM.State.BATTLE_VICTORY
	defeat_card.visible = new_state == BattleFSM.State.BATTLE_DEFEAT
	_pause.set_available(not modal_overlay.visible)
	if new_state == BattleFSM.State.BATTLE_DEFEAT and HeroStateFx.death_secs(hero_actor) > 0.0:   # she turns to ash first, then the card
		modal_overlay.visible = false
		VfxKit.later(self, HeroStateFx.death_secs(hero_actor), func() -> void: modal_overlay.visible = fsm.current_state == BattleFSM.State.BATTLE_DEFEAT)

func _on_player_action_started(skill_name: String, is_counter: bool) -> void:
	action_hint_lbl.text = "%s!" % Loc.up(skill_name)
	var ban_txt: String = (Loc.t("COUNTERATTACK! %s") % Loc.up(skill_name)) if is_counter else Loc.up(skill_name)
	ThemeHelper.set_banner(state_banner_bg, state_banner, ban_txt, Color(1.0, 0.86, 0.42), Color(0.95, 0.26, 0.28) if is_counter else Color(0.86, 0.62, 0.24), true)
	if bool(fsm.get_active_skill().get("selfOnly", false)) and not is_counter: ThemeHelper.play_self_cast(hero_actor, fsm.get_active_skill())
	elif SkillEffects.windup_ms(fsm.get_active_skill()) > 0 and not is_counter: ThemeHelper.play_windup_strike(hero_actor, enemy_actor.position.x, fsm.get_active_skill())
	elif is_counter: ThemeHelper.play_counter_dash(hero_actor, enemy_actor, float(BattleFSM.COUNTER_LEAD_MS) / 1000.0)
	else: SkillMotion.play(hero_actor, enemy_actor, fsm.get_active_skill(), moves.holds_hero_behind())
func _on_unit_healed(is_player: bool, heal_amount: int) -> void:
	_spawn_floating_text("+%d HP" % heal_amount, (hero_actor.position if is_player else enemy_actor.position) + Vector2(0, -295), Color(0.35, 1.0, 0.72), 40)
func _on_status_detonated(status_type: String, burst_damage: int) -> void:
	_spawn_floating_text(Loc.t("%s BURST! -%d") % [Loc.t(status_type), burst_damage], enemy_actor.position + Vector2(0, -335), Color(1.0, 0.48, 0.14), 40)
func _on_player_action_impact(_skill_name: String, _dmg: int, is_crit: bool) -> void:
	if is_crit: _spawn_floating_text("CRITICAL!", enemy_actor.position + Vector2(0, -315), Color(1.0, 0.78, 0.26), 36)
func _enemy_hp_text(hp: int) -> String: return "%d / %d" % [hp, fsm.enemy_max_hp]   # the shield layers are an icon in the status row
func _refresh_enemy_hp_text() -> void: enemy_hp_lbl.text = _enemy_hp_text(fsm.enemy_hp); HudStyle.shield(self, fsm.enemy_shield)
func _on_enemy_shield_changed(cur: int, _max_s: int) -> void:
	_refresh_enemy_hp_text()
	if _prev_shield > cur and _prev_shield > 0:
		_spawn_floating_text("SHIELD SHATTERED!" if cur <= 0 else (Loc.t("SHIELD -1 (%d LEFT)") % cur), enemy_actor.position + Vector2(0, -330), Color(0.45, 0.96, 1.0), 36)
	_prev_shield = cur
func _on_enemy_break_changed(current_break: int, max_break: int) -> void:
	HudFx.set_bar(_break_fx, current_break, max_break)
	if max_break > 0 and current_break >= max_break and _prev_break < max_break: _spawn_floating_text("GUARD BREAK!", enemy_actor.position + Vector2(0, -305), Color(0.42, 0.95, 1.0), 40)   # once per break (hits on a staggered enemy keep it full)
	_prev_break = current_break
func _on_player_ap_changed(current_ap: int, max_ap: int) -> void:
	ap_lbl.text = "AP %d/%d" % [current_ap, max_ap]
	if _ap_orbs.size() != max_ap: _ap_orbs = ThemeHelper.build_ap_orbs(ap_orbs_row, max_ap)
	ThemeHelper.update_ap_orbs(_ap_orbs, current_ap, _prev_ap)
	HudFx.ap_changed(floating_layer, _ap_orbs, ap_lbl, _prev_ap, current_ap)   # orbs pop with sparks as they fill, flash as they are spent
	_prev_ap = current_ap; _refresh_skill_buttons(current_ap)
func _on_unit_hp_changed(is_player: bool, current_hp: int, max_hp: int) -> void:
	if is_player:
		HudFx.set_bar(_hero_fx, current_hp, max_hp); HudFx.count_label(hero_hp_lbl, _prev_player_hp if _prev_player_hp >= 0 else current_hp, current_hp, func(v: int) -> String: return "%d / %d" % [v, max_hp])
		if _prev_player_hp >= 0 and _prev_player_hp < current_hp: HudFx.pulse(hero_card, Color(0.8, 1.3, 0.95))
		if _prev_player_hp > current_hp:
			HudFx.shake(hero_card); hero_actor.play_hurt(); _spawn_floating_text("-%d" % (_prev_player_hp - current_hp), hero_actor.position + Vector2(0, -245), Color(1.0, 0.30, 0.35), 40)
		_prev_player_hp = current_hp
	else:
		HudFx.set_bar(_enemy_fx, current_hp, max_hp); HudFx.count_label(enemy_hp_lbl, _prev_enemy_hp if _prev_enemy_hp >= 0 else current_hp, current_hp, _enemy_hp_text)
		if _prev_enemy_hp > current_hp:
			HudFx.shake(enemy_card, 7.0); enemy_actor.play_hurt(); _spawn_floating_text("-%d" % (_prev_enemy_hp - current_hp), enemy_actor.position + Vector2(0, -255), Color(1.0, 0.90, 0.42), 44)
		_prev_enemy_hp = current_hp

func _unhandled_input(event: InputEvent) -> void:
	if fsm.current_state in [BattleFSM.State.ENEMY_HIT_RESOLVE, BattleFSM.State.ENEMY_TELEGRAPH]:
		if event.is_action_pressed("ui_left"): _submit_defense("DODGE")
		elif event.is_action_pressed("ui_right") or event.is_action_pressed("ui_accept"): _submit_defense("PARRY")

func _submit_defense(action: String) -> void:
	var res: Dictionary = fsm.submit_defense_tap(action)
	var outcome: String = str(res.get("result", ""))
	if outcome == "MISS_WINDOW": _spawn_floating_text("TOO EARLY!", hero_actor.position + Vector2(0, -255), Color(0.85, 0.62, 0.35), 28)
	elif outcome == "LOCKED_OUT": _spawn_floating_text("LOCKED (250ms)!", hero_actor.position + Vector2(0, -255), Color(0.70, 0.40, 0.45), 26)
	elif outcome == "IMPERFECT": _spawn_floating_text("NOT PERFECT!", hero_actor.position + Vector2(-20, -380), Color(1.0, 0.42, 0.40), 40)   # Boss Rush, Perfect
	elif not bool(res.get("accepted", false)) and fsm.current_state == BattleFSM.State.ENEMY_TELEGRAPH:
		_spawn_floating_text("WAIT FOR STRIKE!", hero_actor.position + Vector2(0, -255), Color(0.85, 0.75, 0.50), 26)

func _on_defense_resolved(result: String, _damage_taken: int) -> void:
	if result == "PERFECT_PARRY":
		hero_actor.play_parry_dodge(true, true)   # the enemy recoils after the freeze (ClashFx)
		_spawn_floating_text("PERFECT PARRY! +2 AP", hero_actor.position + Vector2(36, -290), Color(0.42, 1.0, 0.92), 42)
	elif result == "PARRY":
		hero_actor.play_parry_dodge(true, false)
		_spawn_floating_text("PARRY! +1 AP", hero_actor.position + Vector2(36, -280), Color(1.0, 0.91, 0.45), 40)
	elif result == "PERFECT_DODGE":
		hero_actor.play_parry_dodge(false, true); _spawn_floating_text("PERFECT DODGE!", hero_actor.position + Vector2(-18, -280), Color(0.40, 0.95, 1.0), 38)
	elif result == "DODGE":
		hero_actor.play_parry_dodge(false, false); _spawn_floating_text("DODGE", hero_actor.position + Vector2(-18, -255), Color(0.75, 0.85, 0.95), 30)

func _on_counterattack_triggered() -> void:
	ThemeHelper.set_banner(state_banner_bg, state_banner, "COUNTERATTACK!", Color(1.0, 0.85, 0.35), Color(0.95, 0.28, 0.28), true)
	VfxKit.later(self, float(BattleFSM.COUNTER_LEAD_MS) / 1000.0, func() -> void: _spawn_floating_text("COUNTER!", hero_actor.position + Vector2(90, -310), Color(1.0, 0.72, 0.28), 44), false)   # with the dash, after the parry beat

func _update_victory_modal() -> void:
	var cleared: Dictionary = get_tree().root.get_node("SaveManager").get("data").get("progression", {}).get("clearedStages", {})
	var em: Node = get_tree().root.get_node_or_null("ExpeditionManager")
	var bonus: Dictionary = em.get("bonus_loot") if (em != null and bool(em.get("active_run"))) else {}
	loot_summary_lbl.text = ThemeHelper.format_victory_summary(fsm.stage_data, cleared, _double_loot_claimed, bonus, ExpeditionOverlay.run_line(em))
	double_loot_btn.text = Loc.t("x2 LOOT + BONUS GEAR [WATCH AD]") if _is_online() else Loc.t("x2 LOOT (OFFLINE)")
	double_loot_btn.disabled = _double_loot_claimed or not _is_online()
func _trigger_rewarded_ad(purpose: String) -> void:
	_pending_ad_purpose = purpose
	var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
	if mon != null: mon.call("show_rewarded_ad", purpose); return
	await get_tree().create_timer(0.4).timeout; _on_ad_reward_granted(purpose)
func _on_ad_reward_granted(placement_id: String) -> void:
	if placement_id != _pending_ad_purpose: return
	_pending_ad_purpose = ""
	if placement_id in ["expedition_second_wind", "revive"]: fsm.resolve_revive(true)
	elif placement_id in ["boss_double_loot", "double_loot"]: _double_loot_claimed = true; _update_victory_modal()
func _on_ad_failed_or_closed(placement_id: String) -> void:
	if placement_id == _pending_ad_purpose: _pending_ad_purpose = ""
func _on_victory_continue() -> void:
	var em: Node = get_tree().root.get_node_or_null("ExpeditionManager")
	fsm.commit_victory_rewards(_double_loot_claimed, em.get("bonus_loot") if (em != null and bool(em.get("active_run"))) else {})
	if em != null: em.set("active_run", false)
	_return_home_or_restart()
func _on_retry_pressed() -> void:
	var em: Node = get_tree().root.get_node_or_null("ExpeditionManager")
	if em != null and bool(em.get("active_run")) and str(em.get("mode")) == "STAGE":
		em.call("start_stage_expedition", int(em.get("chapter")), int(em.get("stage")))
	_start_configured_battle()
func _on_home_pressed() -> void:
	var em: Node = get_tree().root.get_node_or_null("ExpeditionManager")
	if em != null: em.set("active_run", false)
	_return_home_or_restart()
func _return_home_or_restart() -> void:
	if ResourceLoader.exists("res://scenes/home/MainHome.tscn"): get_tree().change_scene_to_file("res://scenes/home/MainHome.tscn")
	else: _start_configured_battle()
func _is_online() -> bool:
	var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
	return true if mon == null else bool(mon.call("is_online"))
func _spawn_floating_text(txt: String, pos: Vector2, col: Color, size: int) -> void:
	var ft: FloatingText = FLOATING_TEXT_SCENE.instantiate() as FloatingText
	ft.position = pos; floating_layer.add_child(ft); ft.popup(txt, col, size)
	var half: float = maxf(180.0, ft.label.get_combined_minimum_size().x * 0.5)   # a longer text (Vietnamese) grows to both sides and stays on the screen (the pop scales it to 1.12)
	ft.label.offset_left = -half; ft.label.offset_right = half
	ft.position.x = clampf(pos.x, half * 1.14 + 8.0, maxf(half * 1.14 + 8.0, get_viewport().get_visible_rect().size.x - half * 1.14 - 8.0))
