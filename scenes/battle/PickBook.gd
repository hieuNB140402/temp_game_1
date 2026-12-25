class_name PickBook
extends RefCounted
## What stands on the cards of RewardSheet (PickCard): a Blessing or Curse as a value and what it is of, and the choices of the Crossroads, the
## pre-boss sanctuary and the Blood Contract. Every number is read from the data.

## A stat bonus: its icon, how it is written and what it is of, in the order a card names them.
const BONUS: Array[Array] = [["atkPct", "sword", "%", "Attack"], ["defPct", "shield", "%", "Defense"], ["maxHpPct", "heart", "%", "Max HP"], ["critRate", "star", "%", "Crit rate"],
	["critDamage", "star", "%", "Crit damage"], ["parryWindowMs", "st_parry_up", "ms", "Parry window"], ["breakMult", "bolt", "%", "Break"], ["goldPct", "coin", "%", "Gold per win"]]
const EPIC: Color = Color("ffc94a")
const RARE: Color = Color("5fc4ff")


## A choice as RewardSheet gets it (a Blessing of the data, a Curse, a mode's rest or spoils) -> a card.
static func card(c: Dictionary) -> Dictionary:
	var rar: String = str(c.get("rarity", "COMMON"))
	var locked: String = str(c.get("locked", ""))
	var out: Dictionary = {"id": str(c.get("id", "")), "name": Loc.t(str(c.get("name", ""))), "col": RewardSheet.RARITY_COLORS.get(rar, Color.WHITE), "off": not locked.is_empty(), "glint": rar == "EPIC"}
	if rar in ["COMMON", "RARE", "EPIC"]: out["foot"] = Loc.t(rar)
	var facts: Array[Dictionary] = facts_of(c)
	if c.has("big") or facts.is_empty():   # the modes say it themselves
		out["icon"] = str(c.get("icon", "star"))
		for k: String in ["big", "sub"]: if c.has(k): out[k] = c[k]
		out["note"] = Loc.t(locked if not locked.is_empty() else str(c.get("note", c.get("desc", ""))))
		if str(out["note"]).is_empty(): out.erase("note")
		if rar == "CURSE": out["harm"] = true
		return out
	out["icon"] = facts[0]["icon"]; out["big"] = facts[0]["value"]; out["sub"] = facts[0]["of"]
	if facts.size() > 1: out["rows"] = facts.slice(1).map(func(f: Dictionary) -> Dictionary: return {"icon": f["icon"], "text": "%s %s" % [f["value"], f["of"]]})
	return out


## What a Blessing gives: [{icon, value, of}], the AP of a Parry first.
static func facts_of(bl: Dictionary) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for t: Variant in bl.get("triggers", []) as Array:
		var tr: Dictionary = t as Dictionary
		if tr.has("gainAp") and str(tr.get("on", "")) == "parry":
			out.append({"icon": "energy", "value": "+%d AP" % int(tr["gainAp"]), "of": Loc.t("each Perfect Parry" if bool(tr.get("perfect", false)) else "each Parry")})
	var b: Dictionary = bl.get("bonuses", {}) as Dictionary
	for row: Array in BONUS:
		if not b.has(row[0]): continue
		var v: float = float(b[row[0]])
		out.append({"icon": row[1], "value": ("%+d%%" % roundi(v * 100.0)) if row[2] == "%" else "%+dms" % roundi(v), "of": Loc.t(str(row[3]))})
	return out


## The Ashen Crossroads (`rest`: the pre-boss sanctuary). `cx`: data/expedition.json `crossroads`; `act`: id -> what a tap does.
static func roads(cx: Dictionary, rest: bool, online: bool, gold: int, act: Dictionary) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	out.append({"id": "campfire", "art": "campfire", "name": Loc.t("Campfire"), "big": "+%d%% HP" % roundi(float(cx["campfireHealPct"]) * 100.0), "sub": Loc.t("Free")})
	var fire: Dictionary = {"id": "bonfire", "art": "bonfire", "name": Loc.t("Sacred Bonfire"), "big": "+%d%% HP" % roundi(float(cx["bonfireHealPct"]) * 100.0), "sub": "+%d AP" % int(cx["bonfireAp"]), "cost": {"ad": true}}
	if not online: fire["off"] = true; fire["sub"] = Loc.t("OFFLINE")
	out.append(fire)
	if rest:
		out.append({"id": "whetstone", "art": "whetstone", "name": Loc.t("Whetstone"), "col": RARE, "big": Loc.t("RARE"), "sub": Loc.t("1 random Blessing")})
	else:
		out.append({"id": "altar", "art": "altar", "name": Loc.t("Cursed Altar"), "col": EPIC, "big": Loc.t("EPIC"), "sub": Loc.t("1 random Blessing"), "cost": {"text": "-%d%% HP" % roundi(float(cx["altarHpCostPct"]) * 100.0)}})
		var price: int = int(cx["merchantGold"])
		out.append({"id": "merchant", "art": "merchant", "name": Loc.t("Merchant"), "col": RARE, "big": Loc.t("RARE"), "sub": "%s  •  +%d AP" % [Loc.t("1 random Blessing"), int(cx["merchantAp"])],
			"cost": {"gold": price, "short": gold < price}, "off": gold < price})
	for d: Dictionary in out: d["act"] = act[d["id"]]
	return out


## The Blood Contracts of the data, and the way past them. `sign_it`: what a tap does with the contract's id ("" declines).
static func contracts(list: Array, sign_it: Callable) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for v: Variant in list:
		if typeof(v) != TYPE_DICTIONARY: continue
		var c: Dictionary = v as Dictionary
		var cid: String = str(c.get("id", ""))
		var rows: Array[Dictionary] = []
		if bool(c.get("guaranteedEpicBlessing", false)): rows.append({"icon": "star", "text": Loc.t("EPIC Blessing")})
		if int(c.get("bonusKeys", 0)) > 0: rows.append({"icon": "key", "text": "+%d" % int(c["bonusKeys"])})
		for m: Array in [["goldMult", "coin", "Gold"], ["stoneMult", "stone", "Stones"]]:
			if float(c.get(m[0], 1.0)) > 1.0: rows.append({"icon": m[1], "text": "x%s %s" % [String.num(float(c[m[0]]), 1), Loc.t(str(m[2]))]})
		rows.append({"icon": "skull", "text": Loc.t("Foe ATK +%d%%") % roundi((float(c.get("enemyAtkMult", 1.0)) - 1.0) * 100.0), "bad": true})
		if int(c.get("parryPenaltyMs", 0)) > 0: rows.append({"icon": "st_parry_up", "text": Loc.t("Parry -%dms") % int(c["parryPenaltyMs"]), "bad": true})
		var full: String = Loc.t(str(c.get("name", "")))   # "Blood Pact: Greed": the title says the first half
		out.append({"id": cid, "art": "razor" if bool(c.get("guaranteedEpicBlessing", false)) else "greed", "name": full.get_slice(": ", 1) if full.contains(": ") else full, "col": Color("ff7a68"), "rows": rows, "act": sign_it.bind(cid)})
	out.append({"id": "decline", "art": "decline", "name": Loc.t("Decline"), "note": Loc.t("Fight as it is"), "act": sign_it.bind("")})
	return out
