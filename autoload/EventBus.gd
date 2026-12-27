extends Node
## Global event bus decoupling combat logic, UI, VFX/SFX, economy, and monetization.

#warning-ignore-all:unused_signal

# Combat State & Stats
signal battle_state_changed(new_state: int)
signal unit_hp_changed(is_player: bool, current_hp: int, max_hp: int)
signal unit_healed(is_player: bool, heal_amount: int)
signal enemy_break_changed(current_break: int, max_break: int)
signal enemy_break_immune_changed(turns_left: int)   # enemy turns left in which its Break gauge takes nothing (after a Stagger)
signal enemy_shield_changed(current_layers: int, max_layers: int)
signal player_ap_changed(current_ap: int, max_ap: int)
signal enemy_intent_updated(intent_icon: String, hit_count: int)

# Combat Timing & Feedback (Drives VFX, SFX, Floating Text)
signal player_action_started(skill_name: String, is_counter: bool)
signal player_action_impact(skill_name: String, damage_dealt: int, is_crit: bool)
signal player_hit_landed(damage: int, is_crit: bool, index: int, count: int, total: int)   # one blow of a skill with several (HitChain); total: this one and those before
signal skill_vfx_requested(vfx_id: String, from_player: bool)
signal status_detonated(status_type: String, burst_damage: int)
signal enemy_clip_started(enemy_id: String, clip: String, speed: float)   # a rig clip of the enemy began (UnitActor): EnemySfx plays its sounds
signal enemy_passive(kind: String, value: int)   # EnemyPassives: "bleed" (stacks), "rust" (burst), "rust_heal" (heal lost), "carapace" (1 on, 0 off), "carapace_hit" (% cut)
signal enemy_affix(kind: String, value: int)   # Survival Arena (EnemyAffixes): "REGEN" healed, "GUARD" cut %, "GUARD_BROKEN", "HEX" AP drained
signal enemy_telegraph_cue(can_parry: bool, time_to_impact_ms: int)
signal enemy_feint_cue(time_to_impact_ms: int)
signal enemy_strike_frame_started(can_parry: bool, active_window_ms: int)
signal defense_resolved(result: String, damage_taken: int) # "PERFECT_PARRY" | "PARRY" | "PERFECT_DODGE" | "DODGE" | "HIT"
signal counterattack_triggered()
signal enemy_reaction(started: bool, attack_id: String)   # an extra attack the enemy answers a hero skill with (Malvok's Thrown Lock after U Minh Bộ): starts / ends
signal enemy_form_changing(clip: String)   # an enemy turns into his second form before his turn: no attack and no turn of his (EnemyMoves "change")
signal enemy_becoming   # an enemy fell and another comes out of him (SecondLife, KingReveal)
signal enemy_phase_changed(phase: int)   # the enemy entered a new phase (Malvok: his Roar comes next and Frenzy follows)
signal enemy_staggered(on: bool)   # a full Break gauge dropped the enemy (true) / it got up when the hero's turn ended (false)
signal execution_landed(killed: bool)   # EXECUTE hit; killed = the enemy died to it (the threshold or the damage)
signal perfect_chain_changed(count: int, milestone: int)   # Perfect Chain count; milestone = the count just reached when it paid out, else 0
signal player_turn_skipped   # the player gave up the turn (no action, no AP)
signal karma_burn(stacks: int, damage: int)   # Nghiệp Hỏa burned the enemy at the start of its turn
signal karma_reflect(damage: int)   # Quỷ Thần Nhập Thể: a parry set the blade off against the attacker
signal relic_triggered(relic_id: String, text: String, on_enemy: bool)   # an equipped Relic acted in battle (RelicEffects); the HUD shows its name and what it did
signal gear_triggered(id: String, kind: String, what: String)   # a passive of the worn S+ gear acted (GearPassives); what: "", "thorns", "shield", "soak"
signal relics_changed   # a Relic was won, equipped, moved or upgraded (RelicVault)
signal karma_changed(state: Dictionary)   # Vô Vỏ Chi Kiếm: {stance, stance_name, stacks, mark_turns, shield, realm_turns, brittle_turns, body_turns, counter_last}
signal hit_stop_requested(duration_sec: float, time_scale: float)
signal camera_shake_requested(intensity: float, duration_sec: float)

# Expedition, Economy & Monetization
signal home_entered   # the Home scene opened (the theme music comes back)
signal expedition_node_changed(node_index: int, total_nodes: int, node_type: String)
signal currencies_updated(currencies: Dictionary)
signal ad_reward_granted(placement_id: String)
signal ad_failed_or_closed(placement_id: String)
