class_name TreasureEvents
extends RefCounted
## Treasure Hunt's other nodes, on ExpeditionOverlay's EventBoard: a chest (a cursed one asks first: double loot for a Curse until
## the map ends, or leave it), the merchant (sells for the gold in the bag, each ware once), the altar (blood for a RARE Blessing,
## a Curse for more loot, or walk on). Each one ends back on the map.

const ThemeHelper = preload("res://scenes/battle/BattleThemeHelper.gd")
const GOLD := Color(1.0, 0.84, 0.32)
const CURSE := Color(0.72, 0.45, 1.0)
const BLOOD := Color(0.96, 0.32, 0.42)
const SKY := Color(0.45, 0.82, 1.0)


static func open(ov: ExpeditionOverlay, tr: TreasureRun, nd: Dictionary) -> void:
	match str(nd.get("type", "")):
		"CHEST": chest(ov, tr, nd)
		"MERCHANT": merchant(ov, tr, nd)
		_: altar(ov, tr, nd)


static func _foe(ov: ExpeditionOverlay) -> Node2D: return ov._hud.get("enemy_actor") as Node2D if ov._hud != null else null


static func _done(ov: ExpeditionOverlay, tr: TreasureRun, wait: float = 0.0) -> void:
	tr.finish_node()
	if ov._board.is_open(): ov._board.dismiss()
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
	var mult: float = float((TreasureRun.cfg().get("chest", {}) as Dictionary).get("cursedMult", 2.0))
	ov.open_board({"title": "CURSED CHEST", "prop": "CHEST_BOUND", "tiles": [
			{"id": "loot", "icon": "chest_gold", "big": "x%d" % roundi(mult), "sub": Loc.t("Loot in the chest")},
			{"id": "map", "icon": "coin", "big": _pct(c), "sub": Loc.t("Loot of the map")}],
		"main": {"text": "BREAK THE CHAINS", "role": "special", "note": _curse_note(c), "act": func() -> void: open_chest(ov, tr, id, c)},
		"leave": {"text": "LEAVE IT SEALED", "act": func() -> void: _done(ov, tr)}})


static func _pct(c: Dictionary) -> String: return "+%d%%" % roundi(float(c.get("rewardPct", 0.0)) * 100.0)


## A Curse on the board's plate: its name and what it does.
static func _curse_note(c: Dictionary) -> Dictionary:
	return {"icon": str(c.get("icon", "skull")), "name": Loc.t(str(c.get("name", ""))), "text": Loc.t(str(c.get("desc", ""))), "harm": true}


## Opens the chest (`curse`: taken first, the loot doubled); the loot flies into the bag.
static func open_chest(ov: ExpeditionOverlay, tr: TreasureRun, id: String, curse: Dictionary) -> void:
	ov._sheet.dismiss()
	ov._board.show_prop("CHEST" if curse.is_empty() else "CHEST_GOLD", _foe(ov), {} if curse.is_empty() else _curse_note(curse))
	if not curse.is_empty(): tr.take_curse(ov._em(), str(curse["id"]))
	var before: Dictionary = tr.bag().duplicate()
	var mult: float = float((TreasureRun.cfg().get("chest", {}) as Dictionary).get("cursedMult", 2.0)) if not curse.is_empty() else 1.0
	var loot: Dictionary = tr.take(tr.roll_loot("CHEST", id, mult))
	if ov._hud != null: ThemeHelper.set_banner(ov._hud.get("state_banner_bg"), ov._hud.get("state_banner"), "CURSED CHEST OPENED" if not curse.is_empty() else "CHEST OPENED", Color(1.0, 0.88, 0.5), Color(0.78, 0.58, 0.24), true)
	TreasureOverlay.fly(ov, before, loot)
	ov.refresh_strip()
	_done(ov, tr, 2.4 if not curse.is_empty() else 1.4)   # the Curse's plate is read before the map comes back


## The wares at this tier: price scaled by the tier's loot and by the modes' gold multiplier (ModePay.price: the bag is scaled, so the wares are, and a
## merchant stays as dear against the bag); each sold once per merchant. The price shown is the price paid (`cost`).
static func stock(tr: TreasureRun) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for it: Variant in TreasureRun.cfg().get("merchant", []) as Array:
		var d: Dictionary = (it as Dictionary).duplicate()
		if tr.tier() < int(d.get("minTier", 1)): continue
		d["cost"] = ModePay.price(float(d.get("price", 100)) * float(tr.tdef().get("loot", 1.0)))
		out.append(d)
	return out


static func merchant(ov: ExpeditionOverlay, tr: TreasureRun, nd: Dictionary) -> void:
	var id: String = str(nd["id"])
	var gold: int = int(tr.bag().get("gold", 0))
	var mx: int = int(ov._current_hero_stats()["maxHp"])
	var hp: int = _hp(ov, mx)
	var tiles: Array[Dictionary] = []
	for it: Dictionary in stock(tr):
		var sold: bool = (tr.run["done"] as Array).has("%s|%s" % [id, str(it["id"])])
		var short: bool = gold < int(it["cost"])
		tiles.append(_ware(it).merged({"id": str(it["id"]), "gold": int(it["cost"]), "short": short and not sold, "sold": sold, "off": sold or short, "text": "BUY",
			"note": {"icon": str(it.get("icon", "star")), "name": Loc.t(str(it["name"])), "text": Loc.t(str(it.get("desc", "")))},
			"act": func() -> void: buy(ov, tr, id, it); merchant(ov, tr, nd)}))
	ov.open_board({"title": "WANDERING MERCHANT", "prop": "STALL", "pick": true, "none": "BUY", "tiles": tiles, "facts": func() -> Array: return [EventBoard.hp_chip(hp, mx)],
		"leave": {"text": "MOVE ON", "act": func() -> void: _done(ov, tr)}})


## A ware as the board's tile shows it: how much, and of what.
static func _ware(it: Dictionary) -> Dictionary:
	var out: Dictionary = {"icon": str(it.get("icon", "star")), "big": "x1", "sub": Loc.t(str(it["name"]))}
	if it.has("healPct"): out["big"] = "+%d%%" % roundi(float(it["healPct"]) * 100.0); out["sub"] = "HP"
	elif it.has("rarity"): out["big"] = Loc.t(str(it["rarity"])); out["sub"] = Loc.t("Blessing"); out["col"] = RewardSheet.RARITY_COLORS.get(str(it["rarity"]), UiTokens.GOLD_LIGHT)
	elif it.has("standardKeys"): out["big"] = "+%d" % int(it["standardKeys"]); out["sub"] = Loc.t("Normal Key")
	elif bool(it.get("relic", false)): out["sub"] = Loc.t("Relic")
	return out


static func _hp(ov: ExpeditionOverlay, mx: int) -> int:
	var hp: int = int(ov._em().get("persistent_hp"))
	return mx if hp < 0 else mini(mx, hp)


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
		if not r.is_empty(): em.call("add_blessing", str(r[0]["id"])); AbyssOverlay.toast(ov, Loc.up(str(r[0].get("name", ""))), Loc.t(str(r[0].get("desc", ""))), SKY)
	if it.has("standardKeys"): ov.get_tree().root.get_node("SaveManager").call("add_currency", "standardKeys", int(it["standardKeys"]), false)
	if bool(it.get("relic", false)):
		var rid: String = RelicVault.roll_drop("BOSS", tr.die(id, "relic"), true)
		if not rid.is_empty(): RelicVault.grant(rid, false); (tr.run["found"] as Array).append(rid); AbyssOverlay.toast(ov, Loc.t("RELIC: %s") % Loc.up(str(RelicVault.def(rid).get("name", ""))), RelicVault.describe(rid, maxi(1, RelicVault.level(rid))), GOLD)   # the template filled, not the raw {key} text
	tr.capture(em)
	ov.refresh_strip()
	return true


static func altar(ov: ExpeditionOverlay, tr: TreasureRun, nd: Dictionary) -> void:
	var id: String = str(nd["id"])
	var a: Dictionary = TreasureRun.cfg().get("altar", {}) as Dictionary
	var em: Node = ov._em()
	var mx: int = int(ov._current_hero_stats()["maxHp"])
	var hp: int = _hp(ov, mx)
	var cost: int = maxi(1, ceili(float(hp) * float(a.get("bloodPct", 0.25))))
	var c: Dictionary = tr.curse_offer(id, "altar")
	var rar: String = str(a.get("blessingRarity", "RARE"))
	var tiles: Array[Dictionary] = [{"id": "blood", "icon": "star", "big": Loc.t(rar), "sub": Loc.t("1 random Blessing"), "col": RewardSheet.RARITY_COLORS.get(rar, UiTokens.GOLD_LIGHT), "off": hp <= 1,
		"note": {"icon": "drop", "text": "-%d HP" % cost, "harm": true}, "text": "OFFER BLOOD", "act": func() -> void:
			em.set("persistent_hp", maxi(1, hp - cost))
			var r: Array[Dictionary] = em.call("roll_blessing_choices", 1, rar)
			if not r.is_empty(): em.call("add_blessing", str(r[0]["id"])); AbyssOverlay.toast(ov, Loc.up(str(r[0].get("name", ""))), Loc.t(str(r[0].get("desc", ""))), BLOOD)
			tr.capture(em); _done(ov, tr, 0.9)}]
	if not c.is_empty():
		tiles.append({"id": "curse", "icon": "coin", "big": _pct(c), "sub": Loc.t("Loot of the map"), "note": _curse_note(c), "text": "TAKE THE CURSE", "role": "special", "act": func() -> void:
			tr.take_curse(em, str(c["id"])); AbyssOverlay.toast(ov, Loc.t("CURSED: %s") % Loc.up(str(c.get("name", ""))), Loc.t("+%d%% loot for the rest of the map.") % roundi(float(c.get("rewardPct", 0.0)) * 100.0), CURSE)
			ov.refresh_strip(); _done(ov, tr, 0.9)})
	ov.open_board({"title": "BLOOD ALTAR", "prop": "ALTAR", "each": true, "tiles": tiles, "facts": func() -> Array: return [EventBoard.hp_chip(hp, mx)],
		"leave": {"text": "WALK ON", "act": func() -> void: _done(ov, tr)}})
