class_name TreasureEvents
extends RefCounted
## Treasure Hunt's other nodes, on ExpeditionOverlay's modal shell: a chest (a cursed one asks first: double loot for a Curse until
## the map ends, or leave it), the merchant (sells for the gold in the bag, each ware once), the altar (blood for a RARE Blessing,
## a Curse for more loot, or walk on). Each one ends back on the map.

const Builder = preload("res://scenes/battle/ExpeditionModalBuilder.gd")
const ThemeHelper = preload("res://scenes/battle/BattleThemeHelper.gd")
const GOLD := Color(1.0, 0.84, 0.32)
const CURSE := Color(0.72, 0.45, 1.0)
const BLOOD := Color(0.96, 0.32, 0.42)
const GREY := Color(0.62, 0.64, 0.70)
const SKY := Color(0.45, 0.82, 1.0)


static func open(ov: ExpeditionOverlay, tr: TreasureRun, nd: Dictionary) -> void:
	match str(nd.get("type", "")):
		"CHEST": chest(ov, tr, nd)
		"MERCHANT": merchant(ov, tr, nd)
		_: altar(ov, tr, nd)


static func _modal(ov: ExpeditionOverlay, title: String, sub: String) -> void:
	ov._clear_buttons(); ov._backdrop.visible = true; ov._sheet.dismiss()
	ov._title_lbl.text = title; ov._sub_lbl.text = sub


static func _done(ov: ExpeditionOverlay, tr: TreasureRun, wait: float = 0.0) -> void:
	tr.finish_node()
	ov._backdrop.visible = false
	if wait <= 0.0: TreasureOverlay.show_map(ov); return
	VfxKit.later(ov, wait, func() -> void: TreasureOverlay.show_map(ov))   # on the overlay: gone with the scene


## Is this chest cursed, and with what (the same answer after a resume).
static func chest_info(tr: TreasureRun, id: String) -> Dictionary:
	var cursed: bool = tr.die(id, "chest").randf() < float((TreasureRun.cfg().get("chest", {}) as Dictionary).get("cursedChance", 0.25))
	var c: Dictionary = tr.curse_offer(id, "chest") if cursed else {}
	return {"cursed": cursed and not c.is_empty(), "curse": c}


static func chest(ov: ExpeditionOverlay, tr: TreasureRun, nd: Dictionary) -> void:
	var id: String = str(nd["id"])
	var info: Dictionary = chest_info(tr, id)
	if not bool(info["cursed"]): open_chest(ov, tr, id, {}); return
	var c: Dictionary = info["curse"] as Dictionary
	_modal(ov, "CURSED CHEST", "Black chains bind it. Open it for double loot,\nbut %s holds you until the map ends:\n%s (+%d%% loot)" % [str(c.get("name", "")).to_upper(), str(c.get("desc", "")), roundi(float(c.get("rewardPct", 0.0)) * 100.0)])
	Builder.add_choice_btn(ov._btn_box, "BREAK THE CHAINS — x2 LOOT + CURSE", CURSE, 104.0, false, func() -> void: open_chest(ov, tr, id, c))
	Builder.add_choice_btn(ov._btn_box, "LEAVE IT SEALED", GREY, 96.0, false, func() -> void: _done(ov, tr))


## Opens the chest (`curse`: taken first, the loot doubled); the loot flies into the bag.
static func open_chest(ov: ExpeditionOverlay, tr: TreasureRun, id: String, curse: Dictionary) -> void:
	ov._backdrop.visible = false; ov._clear_buttons()
	if not curse.is_empty(): tr.take_curse(ov._em(), str(curse["id"]))
	var before: Dictionary = tr.bag().duplicate()
	var mult: float = float((TreasureRun.cfg().get("chest", {}) as Dictionary).get("cursedMult", 2.0)) if not curse.is_empty() else 1.0
	var loot: Dictionary = tr.take(tr.roll_loot("CHEST", id, mult))
	if ov._hud != null: ThemeHelper.set_banner(ov._hud.get("state_banner_bg"), ov._hud.get("state_banner"), "CURSED CHEST OPENED" if not curse.is_empty() else "CHEST OPENED", Color(1.0, 0.88, 0.5), Color(0.78, 0.58, 0.24), true)
	TreasureOverlay.fly(ov, before, loot)
	if not curse.is_empty(): AbyssOverlay.toast(ov, "CURSED: %s" % str(curse.get("name", "")).to_upper(), str(curse.get("desc", "")), CURSE)
	ov.refresh_strip()
	_done(ov, tr, 2.4 if not curse.is_empty() else 1.4)   # the Curse's call is read before the map comes back


## The wares at this tier: price scaled by the tier's loot; each sold once per merchant.
static func stock(tr: TreasureRun) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for it: Variant in TreasureRun.cfg().get("merchant", []) as Array:
		var d: Dictionary = (it as Dictionary).duplicate()
		if tr.tier() < int(d.get("minTier", 1)): continue
		d["cost"] = roundi(float(d.get("price", 100)) * float(tr.tdef().get("loot", 1.0)) / 5.0) * 5
		out.append(d)
	return out


static func merchant(ov: ExpeditionOverlay, tr: TreasureRun, nd: Dictionary) -> void:
	var id: String = str(nd["id"])
	var gold: int = int(tr.bag().get("gold", 0))
	_modal(ov, "WANDERING MERCHANT", "\"Coin from the vaults only, traveller.\"\nGold in your bag: %d" % gold)
	for it: Dictionary in stock(tr):
		var key: String = "%s|%s" % [id, str(it["id"])]
		var sold: bool = (tr.run["done"] as Array).has(key)
		var label: String = "%s — %s\n%s" % [str(it["name"]).to_upper(), "SOLD" if sold else "%d GOLD" % int(it["cost"]), str(it.get("desc", ""))]
		Builder.add_choice_btn(ov._btn_box, label, SKY, 104.0, sold or gold < int(it["cost"]), func() -> void: buy(ov, tr, id, it); merchant(ov, tr, nd))
	Builder.add_choice_btn(ov._btn_box, "MOVE ON", GREY, 96.0, false, func() -> void: _done(ov, tr))


## One ware bought with the bag's gold: healed now, a Blessing for the map, a key or a Relic kept for good.
static func buy(ov: ExpeditionOverlay, tr: TreasureRun, id: String, it: Dictionary) -> bool:
	var em: Node = ov._em()
	var cost: int = int(it["cost"])
	if int(tr.bag().get("gold", 0)) < cost: return false
	tr.bag()["gold"] = int(tr.bag()["gold"]) - cost
	(tr.run["done"] as Array).append("%s|%s" % [id, str(it["id"])])
	if it.has("healPct"):
		var mx: int = int(ov._current_hero_stats()["maxHp"])
		var hp: int = mx if int(em.get("persistent_hp")) < 0 else int(em.get("persistent_hp"))
		em.set("persistent_hp", mini(mx, hp + ceili(float(mx) * float(it["healPct"]))))
	if it.has("rarity"):
		var r: Array[Dictionary] = em.call("roll_blessing_choices", 1, str(it["rarity"]))
		if not r.is_empty(): em.call("add_blessing", str(r[0]["id"])); AbyssOverlay.toast(ov, str(r[0].get("name", "")).to_upper(), str(r[0].get("desc", "")), SKY)
	if it.has("standardKeys"): ov.get_tree().root.get_node("SaveManager").call("add_currency", "standardKeys", int(it["standardKeys"]), false)
	if bool(it.get("relic", false)):
		var rid: String = RelicVault.roll_drop("BOSS", tr.die(id, "relic"), true)
		if not rid.is_empty(): RelicVault.grant(rid, false); (tr.run["found"] as Array).append(rid); AbyssOverlay.toast(ov, "RELIC: %s" % str(RelicVault.def(rid).get("name", "")).to_upper(), str(RelicVault.def(rid).get("desc", "")), GOLD)
	tr.capture(em)
	ov.refresh_strip()
	return true


static func altar(ov: ExpeditionOverlay, tr: TreasureRun, nd: Dictionary) -> void:
	var id: String = str(nd["id"])
	var a: Dictionary = TreasureRun.cfg().get("altar", {}) as Dictionary
	var em: Node = ov._em()
	var mx: int = int(ov._current_hero_stats()["maxHp"])
	var hp: int = mx if int(em.get("persistent_hp")) < 0 else int(em.get("persistent_hp"))
	var cost: int = maxi(1, ceili(float(hp) * float(a.get("bloodPct", 0.25))))
	var c: Dictionary = tr.curse_offer(id, "altar")
	_modal(ov, "BLOOD ALTAR", "The stone drinks what it is given.\nHP: %d / %d" % [hp, mx])
	Builder.add_choice_btn(ov._btn_box, "OFFER BLOOD — lose %d HP, gain a %s Blessing" % [cost, str(a.get("blessingRarity", "RARE"))], BLOOD, 104.0, hp <= 1, func() -> void:
		em.set("persistent_hp", maxi(1, hp - cost))
		var r: Array[Dictionary] = em.call("roll_blessing_choices", 1, str(a.get("blessingRarity", "RARE")))
		if not r.is_empty(): em.call("add_blessing", str(r[0]["id"])); AbyssOverlay.toast(ov, str(r[0].get("name", "")).to_upper(), str(r[0].get("desc", "")), BLOOD)
		tr.capture(em); _done(ov, tr, 0.9))
	if not c.is_empty():
		Builder.add_choice_btn(ov._btn_box, "ACCEPT A CURSE — %s (+%d%% loot)\n%s" % [str(c.get("name", "")).to_upper(), roundi(float(c.get("rewardPct", 0.0)) * 100.0), str(c.get("desc", ""))], CURSE, 112.0, false, func() -> void:
			tr.take_curse(em, str(c["id"])); AbyssOverlay.toast(ov, "CURSED: %s" % str(c.get("name", "")).to_upper(), "+%d%% loot for the rest of the map." % roundi(float(c.get("rewardPct", 0.0)) * 100.0), CURSE)
			ov.refresh_strip(); _done(ov, tr, 0.9))
	Builder.add_choice_btn(ov._btn_box, "WALK ON", GREY, 96.0, false, func() -> void: _done(ov, tr))
