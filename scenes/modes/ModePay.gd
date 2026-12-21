class_name ModePay
extends RefCounted
## The payout multiplier of the modes (redesign phase 3): data/economy.json `modeRewards` {goldMult, stonesMult, gemsMult} scales the Gold,
## Upgrade Stones and Gems every mode pays (Bounty Hunt, Trial Tower, Boss Rush, Survival Arena, Endless Abyss, Treasure Hunt, the Cursed
## Expedition's mark gems). A missing key, or the whole block, is 1.0. Keys, Hell Ember, Relics and gear are never scaled. Every mode calls
## this where it builds the amount it shows and pays, so the number on screen is the number paid; an amount that is already scaled (a
## bag, a pot, a share of a reward) must not go through it again.

const KEYS: Dictionary = {"gold": "goldMult", "upgradeStones": "stonesMult", "gems": "gemsMult"}


static func cfg() -> Dictionary:
	var dm: Node = ModeCatalog._dm()
	var eco: Variant = dm.call("get_economy") if dm.has_method("get_economy") else {}
	var block: Variant = (eco as Dictionary).get("modeRewards", {}) if typeof(eco) == TYPE_DICTIONARY else {}
	return block as Dictionary if typeof(block) == TYPE_DICTIONARY else {}


## The multiplier of `currency` ("gold", "upgradeStones", "gems"); 1.0 for any other and for a key the data does not have.
static func mult(currency: String) -> float:
	if not KEYS.has(currency): return 1.0
	return maxf(0.0, float(cfg().get(str(KEYS[currency]), 1.0)))


## `n` of `currency` as the mode pays it: times the multiplier, rounded, and never below 1 for a positive amount (a multiplier of 0 pays 0).
static func amount(currency: String, n: float) -> int:
	if n <= 0.0 or not KEYS.has(currency): return roundi(n)
	var m: float = mult(currency)
	return 0 if m <= 0.0 else maxi(1, roundi(n * m))


## A copy of `reward` with its gold, stones and gems scaled; every other key (keys, Hell Ember, relic, gear) is as it was.
static func scale(reward: Dictionary) -> Dictionary:
	var out: Dictionary = reward.duplicate(true)
	for k: String in KEYS:
		if out.has(k): out[k] = amount(k, float(out[k]))
	return out


## What a mode's merchant asks, in the gold of the mode's own bag: `base` (the table's price, times the tier's loot) times the gold multiplier, so a
## ware stays as dear against the bag as it was; rounded to `grain` (Treasure's prices go in fives), never below 1. No block: `base` to the grain.
static func price(base: float, grain: int = 5) -> int:
	var g: float = float(maxi(1, grain))
	return maxi(1, roundi(base * mult("gold") / g) * maxi(1, grain))
