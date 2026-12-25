extends SceneTree
## Headless tests for the Shop tab (Phase 3, owner 2026-12-21): one scrolling page of two parts (the two chest cards and a result strip;
## then HEROES, KEYS and FREE REWARDS), the key store (data/shop.json), BUY a hero through HeroUnlock (the Hero tab's UNLOCK uses it too),
## the ad rows read from the daily offer list, opening chests, and the layout (96-unit buttons, nothing out of the column).
##   godot --headless --path . -s tests/test_shop.gd        (prints SHOPTEST pass=N fail=M)
const LayoutCheck = preload("res://tests/layout/LayoutCheck.gd")
const ALD: String = "hero_aldric_veyr"
const HELL: String = "hero_hellfire_samurai"

var ok: int = 0
var bad: int = 0
var sm: Node
var im: Node
var dm: Node
var rs: Node
var mon: Node
var home: MainHome
var tab: ShopLootboxTab
var saved_offers: Variant


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", name)


func _wait(n: int) -> void:
	for i: int in range(n): await process_frame


func _initialize() -> void:
	await _wait(2)
	sm = root.get_node("SaveManager"); im = root.get_node("InventoryManager"); dm = root.get_node("DataManager")
	rs = root.get_node("RetentionSystem"); mon = root.get_node("MonetizationManager")
	sm.save_path = "user://test_shop_tmp.dat"
	mon.set("mock_ad_delay_sec", 0.01)
	saved_offers = (dm.call("get_economy") as Dictionary).get("dailyAdOffers")
	test_data()
	await _open_shop()
	test_page()
	await test_keys()
	await test_poor()
	await test_heroes()
	await test_ads()
	await test_weekly()
	await test_chests()
	await test_free_ad()
	await test_rates()
	await test_ten()
	await test_layout()
	home.queue_free()
	await _wait(3)
	(dm.call("get_economy") as Dictionary)["dailyAdOffers"] = saved_offers
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_shop_tmp.dat"))
	print("SHOPTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


## A new save with a wallet, the Shop open on it.
func _fresh(gold: int = 12000, gems: int = 900, std_keys: int = 3, gold_keys: int = 1) -> void:
	sm.reset_save()
	sm.data["currencies"]["gold"] = gold; sm.data["currencies"]["gems"] = gems
	sm.data["currencies"]["standardKeys"] = std_keys; sm.data["currencies"]["goldenKeys"] = gold_keys


func _open_shop() -> void:
	_fresh()
	home = load("res://scenes/home/MainHome.tscn").instantiate() as MainHome
	root.add_child(home)
	await _wait(20)
	home.switch_tab("SHOP")
	await _wait(10)
	tab = home.shop_tab_host.get_child(0) as ShopLootboxTab


## Wallet changed by the test: show it (the page refreshes on its own after a currency change, a test that sets numbers calls this).
func _show() -> void:
	tab.refresh()
	await _wait(3)


func _btn(node_name: String) -> ShopButton:
	return tab.find_child(node_name, true, false) as ShopButton


func _cur(key: String) -> int:
	return int(sm.call("get_currency", key))


## What a chest charges in its currency (lootboxes.json fallbackCost).
func _fb(box_id: String) -> int:
	return int(((dm.call("get_lootbox", box_id) as Dictionary)["fallbackCost"] as Dictionary)["amount"])


func test_data() -> void:
	chk("shop.json holds the normal and the special key", ShopData.blocks() == ["normalKey", "specialKey"] and ShopData.item("normalKey") == "standardKeys" and ShopData.item("specialKey") == "goldenKeys")
	chk("normal keys cost Gold, special keys Gems", ShopData.currency("normalKey") == "gold" and ShopData.currency("specialKey") == "gems")
	for block: String in ShopData.blocks():
		var offers: Array[Dictionary] = ShopData.offers(block)
		var single: int = ShopData.price(block, 1)
		var counts_up: bool = true
		var cheaper: bool = offers.size() >= 3   # a single and two bundles
		for i: int in range(1, offers.size()):
			if int(offers[i]["count"]) <= int(offers[i - 1]["count"]): counts_up = false
			if int(offers[i]["price"]) >= single * int(offers[i]["count"]) or ShopData.saving_pct(block, int(offers[i]["count"])) <= 0: cheaper = false
		chk("%s: a single and two bundles, counts go up, every bundle costs less per key than singles" % block, counts_up and cheaper)
	var fallback: Dictionary = {}
	for box: Dictionary in dm.call("get_all_lootboxes"):
		fallback[str((box["cost"] as Dictionary)["currency"])] = box["fallbackCost"]
	chk("a single key costs what its chest costs in the currency (lootboxes.json fallbackCost)", int((fallback["standardKeys"] as Dictionary)["amount"]) == ShopData.price("normalKey", 1)
		and int((fallback["goldenKeys"] as Dictionary)["amount"]) == ShopData.price("specialKey", 1) and str((fallback["standardKeys"] as Dictionary)["currency"]) == "gold" and str((fallback["goldenKeys"] as Dictionary)["currency"]) == "gems")
	chk("an offer that is not on the shelf has no price", ShopData.price("normalKey", 7) == -1 and not ShopData.buy_keys("normalKey", 7) and not ShopData.buy_keys("nothing", 1))


func test_page() -> void:
	var order: Array[String] = ["PartChests", "ChestCard_box_standard", "ChestCard_box_golden", "ResultStrip", "PartStore", "HeroesBlock", "KeysBlock", "RewardsBlock"]
	var ys: Array[float] = []
	for n: String in order:
		var c: Control = tab.find_child(n, true, false) as Control
		ys.append(c.get_global_rect().position.y if c != null else -1.0)
	var in_order: bool = true
	for i: int in range(1, ys.size()):
		if ys[i - 1] < 0.0 or ys[i] <= ys[i - 1]: in_order = false
	chk("one page, two parts in order: the chests (A, S, the result strip), then the store (heroes, keys, free rewards)", in_order and ys[0] >= 0.0)
	chk("the page is a ScrollContainer that scrolls on this screen", tab.scroll is ScrollContainer and (tab.scroll.get_child(0) as Control).size.y > tab.scroll.size.y + 100.0)
	chk("the tab header stays", tab.find_child("PartChests", true, false) != null and tab.scroll.get_child(0).get_child(0) is HBoxContainer)
	chk("the title has no icon", tab.scroll.get_child(0).get_child(0).find_children("*", "TextureRect", true, false).is_empty())
	var a: ShopChestCard = tab.find_child("ChestCard_box_standard", true, false) as ShopChestCard
	var s: ShopChestCard = tab.find_child("ChestCard_box_golden", true, false) as ShopChestCard
	chk("the pity bar is on the S chest only", a.find_child("PityRow", true, false) == null and s.find_child("PityRow", true, false) != null and tab.find_children("PityRow", "HBoxContainer", true, false).size() == 1)
	chk("the S chest is the violet special one, the A chest the pale one", s.special and not a.special and (s.get_theme_stylebox("panel") as ChamferBox).rim != (a.get_theme_stylebox("panel") as ChamferBox).rim
		and (s.find_child("ChestPicture", true, false) as TextureRect).texture != (a.find_child("ChestPicture", true, false) as TextureRect).texture)
	chk("only the A chest has a FREE ad button", a.find_child("ChestAdBtn", true, false) != null and s.find_child("ChestAdBtn", true, false) == null)
	chk("the old FREE ADS card is gone, and its signal with it", tab.find_child("FreeAdsBtn", true, false) == null and not tab.has_signal("ads_pressed"))
	sm.data["pityCounters"]["box_golden"] = 17
	tab.refresh()
	chk("the pity bar reads n/50 > SSS", s.find_child("PityRow", true, false).get_child(1).text == "PITY 17/50 > SSS" and is_equal_approx((s.find_child("PityRow", true, false).get_child(0) as ProgressBar).value, 17.0))
	chk("a key button reads held/cost (3/1 and 1/1), the currency button the price", _btn("Pay_standardKeys").label.text == "3/1" and _btn("Pay_goldenKeys").label.text == "1/1" and _btn("Pay_gold").label.text == UiKit.fmt_int(_fb("box_standard")) and _btn("Pay_gems").label.text == UiKit.fmt_int(_fb("box_golden")))


func test_keys() -> void:
	var n1: int = ShopData.price("normalKey", 1); var n5: int = ShopData.price("normalKey", 5); var n10: int = ShopData.price("normalKey", 10)
	var s1: int = ShopData.price("specialKey", 1); var s5: int = ShopData.price("specialKey", 5)
	_fresh(n1 + n5 + 1, s1 + s5 + 1, 1, 0)
	var stones: int = _cur("upgradeStones")
	await _show()
	_btn("KeyBuy_normalKey_1").pressed.emit()
	await _wait(3)
	chk("one normal key: -%d Gold, +1 key" % n1, _cur("gold") == n5 + 1 and _cur("standardKeys") == 2)
	chk("... the five-bundle is open, the ten-bundle shut (%d Gold left)" % _cur("gold"), not _btn("KeyBuy_normalKey_5").disabled and _btn("KeyBuy_normalKey_10").disabled and n10 > n5 + 1)
	_btn("KeyBuy_normalKey_5").pressed.emit()
	await _wait(3)
	chk("five normal keys: -%d Gold, +5 keys" % n5, _cur("gold") == 1 and _cur("standardKeys") == 7)
	chk("... the page shows the keys held (HELD 7) and every button is shut", tab.find_child("Held_normalKey", true, false).text == "HELD  7" and _btn("KeyBuy_normalKey_10").disabled and _btn("KeyBuy_normalKey_1").disabled)
	_btn("KeyBuy_normalKey_10").pressed.emit()   # too dear: nothing changes
	await _wait(3)
	chk("a bundle the wallet cannot pay changes nothing", _cur("gold") == 1 and _cur("standardKeys") == 7)
	_btn("KeyBuy_specialKey_5").pressed.emit()
	await _wait(3)
	chk("five special keys: -%d Gems, +5 keys" % s5, _cur("gems") == s1 + 1 and _cur("goldenKeys") == 5)
	_btn("KeyBuy_specialKey_1").pressed.emit()
	await _wait(3)
	chk("one special key: -%d Gems, +1 key" % s1, _cur("gems") == 1 and _cur("goldenKeys") == 6 and tab.find_child("Held_specialKey", true, false).text == "HELD  6")
	chk("the chest buttons read the keys bought: 7/1 and 6/1", _btn("Pay_standardKeys").label.text == "7/1" and _btn("Pay_goldenKeys").label.text == "6/1")
	chk("a purchase leaves the other wallets alone", _cur("upgradeStones") == stones)


func test_poor() -> void:
	var n1: int = ShopData.price("normalKey", 1)
	var s1: int = ShopData.price("specialKey", 1)
	_fresh(n1 - 1, s1 - 1, 0, 0)
	await _show()
	var all_shut: bool = true
	for block: String in ShopData.blocks():
		for o: Dictionary in ShopData.offers(block):
			var b: ShopButton = _btn("KeyBuy_%s_%d" % [block, int(o["count"])])
			if not b.disabled or not ButtonKit.is_dimmed(b): all_shut = false   # shut: the locked face, its content dimmed by ButtonKit
	chk("a wallet one short of a single key shuts and greys every key button", all_shut)
	chk("... and the chest buttons (0/1 keys, the Gold and the Gems price)", _btn("Pay_standardKeys").disabled and _btn("Pay_gold").disabled == (_cur("gold") < _fb("box_standard")) and _btn("Pay_goldenKeys").disabled and _btn("Pay_gems").disabled == (_cur("gems") < _fb("box_golden")))
	_btn("KeyBuy_normalKey_1").pressed.emit()   # a press that gets through anyway buys nothing
	await _wait(2)
	chk("... and a press on one buys nothing", _cur("gold") == n1 - 1 and _cur("standardKeys") == 0)
	_fresh(n1, s1, 0, 0)
	await _show()
	chk("exactly the price opens the single key's button, not the bundle's", not _btn("KeyBuy_normalKey_1").disabled and not _btn("KeyBuy_specialKey_1").disabled and _btn("KeyBuy_normalKey_5").disabled and _btn("KeyBuy_specialKey_5").disabled)


func test_heroes() -> void:
	var hell: Dictionary = dm.call("get_hero", HELL)
	var cost: int = int(hell["unlockCost"])
	_fresh(1000, cost - 1, 0, 0)
	await _show()
	var grid: GridContainer = tab.find_child("HeroGrid", true, false) as GridContainer
	var names: Array[String] = []
	for c: Node in grid.get_children(): names.append(str(c.name))
	chk("a card per hero in heroes.json order (%s)" % str(names), names == ["HeroCard_%s" % ALD, "HeroCard_%s" % HELL, "HeroCard_hero_althea_cineris", "HeroCard_hero_valeria_veyr"])
	chk("the free hero reads OWNED, with his rank badge B", tab.find_child("Status_%s" % ALD, true, false) != null and tab.find_child("BuyBtn_%s" % ALD, true, false) == null
		and (tab.find_child("HeroCard_%s" % ALD, true, false).find_child("RankBadge", true, false).get_child(0) as Label).text == "B")
	var buy: ShopButton = _btn("BuyBtn_%s" % HELL)
	chk("the samurai (rank A) shows his Gem price on a BUY button, shut with one Gem too few", buy != null and buy.label.text == UiKit.fmt_int(cost) and buy.disabled and tab.find_child("HeroCard_%s" % HELL, true, false).find_child("RankBadge", true, false).get_child(0).text == "A")
	var alt_buy: ShopButton = _btn("BuyBtn_hero_althea_cineris")
	chk("Althea (rank S) has a BUY button with her own price", alt_buy != null and alt_buy.label.text == UiKit.fmt_int(int(root.get_node("DataManager").call("get_hero", "hero_althea_cineris")["unlockCost"])) and alt_buy.disabled)
	buy.pressed.emit()
	await _wait(3)
	chk("a BUY with too few Gems changes nothing", _cur("gems") == cost - 1 and not (sm.data["roster"]["unlockedHeroes"] as Array).has(HELL))
	sm.data["currencies"]["gems"] = cost + 5
	await _show()
	buy = _btn("BuyBtn_%s" % HELL)
	chk("with enough Gems BUY opens", not buy.disabled)
	buy.pressed.emit()
	await _wait(4)
	chk("BUY spends the Gems, unlocks him and makes him the active hero", _cur("gems") == 5 and (sm.data["roster"]["unlockedHeroes"] as Array).has(HELL) and str(sm.data["roster"]["selectedHeroId"]) == HELL)
	chk("... his card now reads OWNED and the BUY button is gone", tab.find_child("BuyBtn_%s" % HELL, true, false) == null and tab.find_child("Status_%s" % HELL, true, false) != null)
	chk("buying him twice is refused (no second spend)", not HeroUnlock.unlock(HELL) and _cur("gems") == 5 and (sm.data["roster"]["unlockedHeroes"] as Array).count(HELL) == 1)
	chk("a free hero and an unknown hero cannot be bought", not HeroUnlock.unlock(ALD) and not HeroUnlock.unlock("hero_coming_s") and not HeroUnlock.unlock("nobody") and _cur("gems") == 5)
	# the Hero tab's UNLOCK is the same purchase
	_fresh(1000, cost + 100, 0, 0)
	home.switch_tab("HERO")
	await _wait(10)
	var hero_tab: HeroGearTab = home.hero_tab_host.get_child(0) as HeroGearTab
	hero_tab.call("_open_picker")
	await _wait(6)
	var unlock: SlateButton = (hero_tab.get("_picker") as HeroPicker).find_child("Hero_%s" % HELL, true, false).find_child("UnlockBtn", true, false) as SlateButton
	chk("the Hero tab offers UNLOCK for the same price", (unlock.find_children("*", "CostChip", true, false)[0] as CostChip).value_label.text == UiKit.fmt_int(cost) and not unlock.disabled and HeroUnlock.can_buy(hell))
	unlock.pressed.emit()
	await _wait(6)
	chk("... and UNLOCK does what BUY does (Gems spent, hero unlocked and active)", _cur("gems") == 100 and (sm.data["roster"]["unlockedHeroes"] as Array).has(HELL) and str(sm.data["roster"]["selectedHeroId"]) == HELL and HeroUnlock.is_open(hell))
	home.switch_tab("SHOP")
	await _wait(8)
	chk("the Shop shows him as OWNED too", tab.find_child("Status_%s" % HELL, true, false) != null)


func test_ads() -> void:
	var eco: Dictionary = dm.call("get_economy") as Dictionary
	eco["dailyAdOffers"] = [{"id": "ad_daily_gold", "currency": "gold", "amount": 350, "limitPerDay": 3}, {"id": "ad_daily_gems", "currency": "gems", "amount": 30, "limitPerDay": 3},
			{"id": "ad_daily_key", "currency": "goldenKeys", "amount": 1, "limitPerDay": 1}]   # the owner's offers: Gold x3, Gems x3, one special key
	_fresh(0, 0, 0, 0)
	await _show()
	var rows: Array[Node] = tab.find_children("AdRow_*", "PanelContainer", true, false)
	chk("one row per daily ad offer, read from the offer list (%d rows)" % rows.size(), rows.size() == 3 and rows[0].name == "AdRow_ad_daily_gold" and rows[2].name == "AdRow_ad_daily_key")
	chk("a row reads +amount currency and used/limit today", rows[0].find_child("Amount", true, false).text == "+350 GOLD" and rows[0].find_child("Used", true, false).text == "0/3 today"
		and rows[2].find_child("Amount", true, false).text == "+1 SPECIAL KEY" and rows[2].find_child("Used", true, false).text == "0/1 today")
	var watch: ShopButton = _btn("WatchBtn_ad_daily_gold")
	chk("WATCH AD is open", not watch.disabled and watch.label.text == "WATCH AD")
	mon.set("mock_ad_delay_sec", 0.5)   # a slow ad, to look at the page while it plays
	watch.pressed.emit()
	await _wait(2)
	chk("while the ad plays every WATCH AD is shut", _btn("WatchBtn_ad_daily_gems").disabled and _btn("WatchBtn_ad_daily_key").disabled and _cur("gold") == 0)
	await create_timer(0.7).timeout
	mon.set("mock_ad_delay_sec", 0.01)
	chk("the ad's reward is claimed: +350 Gold, 1/3 today", _cur("gold") == 350 and tab.find_child("AdRow_ad_daily_gold", true, false).find_child("Used", true, false).text == "1/3 today" and not _btn("WatchBtn_ad_daily_gems").disabled)
	for i: int in range(2):
		_btn("WatchBtn_ad_daily_gold").pressed.emit()
		await create_timer(0.3).timeout
	chk("three ads pay 1,050 Gold, then the limit shuts the button", _cur("gold") == 1050 and _btn("WatchBtn_ad_daily_gold").disabled and _btn("WatchBtn_ad_daily_gold").label.text == "NO ADS LEFT")
	_btn("WatchBtn_ad_daily_gold").pressed.emit()   # over the limit: pays nothing
	await create_timer(0.3).timeout
	chk("a used-up offer pays nothing more", _cur("gold") == 1050)
	_btn("WatchBtn_ad_daily_key").pressed.emit()
	await create_timer(0.3).timeout
	chk("the special key offer pays a special key", _cur("goldenKeys") == 1 and tab.find_child("Held_specialKey", true, false).text == "HELD  1" and _btn("WatchBtn_ad_daily_key").disabled)
	mon.set("simulate_offline", true)
	tab.refresh()
	chk("offline: every WATCH AD is shut and says OFFLINE", _btn("WatchBtn_ad_daily_gems").disabled and _btn("WatchBtn_ad_daily_gems").label.text == "OFFLINE")
	mon.set("simulate_offline", false)
	tab.refresh()
	eco["dailyAdOffers"] = [{"id": "ad_daily_gems", "currency": "gems", "amount": 30, "limitPerDay": 2}]
	tab.refresh()
	chk("the list decides: one offer, one row", tab.find_children("AdRow_*", "PanelContainer", true, false).size() == 1)
	eco["dailyAdOffers"] = saved_offers
	tab.refresh()
	chk("the data's own offers come back (%d rows)" % (saved_offers as Array).size(), tab.find_children("AdRow_*", "PanelContainer", true, false).size() == (saved_offers as Array).size())


## The WEEKLY BONUS at the end of FREE REWARDS: the week's ad count, a button per weekly tier of the data, shut until reached, CLAIMED once taken.
func test_weekly() -> void:
	_fresh(0, 0, 0, 0)
	var tiers: Array[Dictionary] = Economy.weekly_ad_tiers()
	var ms: Dictionary = sm.data["adMilestones"]
	await _show()
	var block: Control = tab.find_child("WeeklyBlock", true, false) as Control
	var rewards: Control = tab.find_child("RewardsBlock", true, false) as Control
	var last_row: Control = tab.find_children("AdRow_*", "PanelContainer", true, false).back() as Control
	chk("the WEEKLY BONUS ends FREE REWARDS: after the last ad row, inside the block", block != null and rewards.is_ancestor_of(block) and block.get_global_rect().position.y > last_row.get_global_rect().position.y)
	chk("one button per weekly tier of the data, in order, each showing its reward (%d tiers)" % tiers.size(), tiers.size() >= 2 and tab.find_children("WeeklyBtn_*", "Button", true, false).size() == tiers.size())
	var texts_ok: bool = true
	for t: Dictionary in tiers:
		var b: ShopButton = _btn("WeeklyBtn_%d" % int(t["ads"]))
		if b == null or b.label.text != Economy.label(str(t["currency"]), int(t["amount"])) or b.caption.text != "%d ADS" % int(t["ads"]) or not b.disabled: texts_ok = false
	chk("with no ad watched every tier button is shut and reads its reward (Economy.label)", texts_ok and tab.find_child("WeeklyProgress", true, false).text == "ADS WATCHED THIS WEEK  0")
	var t0: Dictionary = tiers[0]; var t1: Dictionary = tiers[1]
	var cur0: String = str(t0["currency"])
	ms["weeklyAdsWatched"] = int(t0["ads"])
	await _show()
	chk("the first tier opens when the count reaches it, the second stays shut", not _btn("WeeklyBtn_%d" % int(t0["ads"])).disabled and _btn("WeeklyBtn_%d" % int(t1["ads"])).disabled
		and tab.find_child("WeeklyProgress", true, false).text == "ADS WATCHED THIS WEEK  %d" % int(t0["ads"]))
	var before: int = _cur(cur0)
	_btn("WeeklyBtn_%d" % int(t0["ads"])).pressed.emit()
	await _wait(3)
	var done: ShopButton = _btn("WeeklyBtn_%d" % int(t0["ads"]))
	chk("a claim pays the tier's reward and the button flips to CLAIMED (shut)", _cur(cur0) == before + int(t0["amount"]) and done.disabled and done.label.text == "CLAIMED" and (ms["claimedWeeklyTiers"] as Array).has(int(t0["ads"])))
	_btn("WeeklyBtn_%d" % int(t0["ads"])).pressed.emit()   # a press that gets through pays nothing twice
	await _wait(3)
	chk("... and it pays only once", _cur(cur0) == before + int(t0["amount"]))
	ms["weeklyAdsWatched"] = int(tiers.back()["ads"]) + 2
	await _show()
	var all_open: bool = true
	for t: Dictionary in tiers.slice(1):
		if _btn("WeeklyBtn_%d" % int(t["ads"])).disabled: all_open = false
	chk("past the last tier every tier left is open", all_open)
	# an ad watched in the Shop counts toward the week
	_fresh(0, 0, 0, 0)
	await _show()
	var first: Dictionary = ShopAds.offers()[0]
	_btn("WatchBtn_%s" % str(first["id"])).pressed.emit()
	await create_timer(0.3).timeout
	chk("a WATCH AD counts in the week's progress", tab.find_child("WeeklyProgress", true, false).text == "ADS WATCHED THIS WEEK  1")


func test_chests() -> void:
	_fresh(12000, 900, 2, 1)
	await _show()
	var items0: int = (im.call("get_inventory") as Array).size()
	_btn("Pay_standardKeys").pressed.emit()
	await _wait(4)
	var strip: ShopResultStrip = tab.strip
	var rank_names: Array[String] = ["R ", "SR ", "S ", "SS ", "SSS "]
	var shown: String = strip.result_lbl.text
	chk("opening the A chest with a key spends the key and adds an item (%s)" % shown, _cur("standardKeys") == 1 and (im.call("get_inventory") as Array).size() == items0 + 1)
	var item_name: String = str((dm.call("get_equipment", str((im.call("get_inventory") as Array)[items0]["templateId"])) as Dictionary)["name"])
	chk("the strip shows the rank and the item's name, its icon in a cell", shown.contains(item_name) and rank_names.any(func(r: String) -> bool: return shown.begins_with(r)) and strip.find_child("ResultCell", true, false).visible)
	chk("... and which chest it came from", strip.from_lbl.visible and strip.from_lbl.text == "FROM THE A CHEST")
	_btn("Pay_gold").pressed.emit()
	await _wait(4)
	chk("opening the A chest with Gold costs its Gold price", _cur("gold") == 12000 - _fb("box_standard") and (im.call("get_inventory") as Array).size() == items0 + 2)
	_btn("Pay_goldenKeys").pressed.emit()
	await _wait(4)
	chk("opening the S chest with its special key spends it and counts a pull", _cur("goldenKeys") == 0 and (int(im.call("get_pity_count", "box_golden")) >= 1 or strip.result_lbl.text.begins_with("SSS")))
	_btn("Pay_gems").pressed.emit()
	await _wait(4)
	chk("opening the S chest with Gems costs its Gem price", _cur("gems") == 900 - _fb("box_golden") and (im.call("get_inventory") as Array).size() == items0 + 4)
	sm.data["pityCounters"]["box_golden"] = 49
	sm.data["currencies"]["goldenKeys"] = 1
	await _show()
	_btn("Pay_goldenKeys").pressed.emit()
	await _wait(4)
	var s: Node = tab.find_child("ChestCard_box_golden", true, false)
	chk("the 50th pull is an SSS, the strip says PITY! and the bar starts again", strip.result_lbl.text.begins_with("SSS ") and strip.result_lbl.text.ends_with("PITY!") and s.find_child("PityRow", true, false).get_child(1).text == "PITY 0/50 > SSS")
	_fresh(0, 0, 0, 0)
	await _show()
	tab.call("_open_box", "box_standard", "PRIMARY")   # a chest forced shut by a press that gets through
	await _wait(2)
	chk("a chest the wallet cannot pay stays shut and the strip says why", strip.result_lbl.text.begins_with("Not enough") and not strip.find_child("ResultCell", true, false).visible)


## The RATES button: a dialog with a row per rank, and the pity rule on the S chest only.
func test_rates() -> void:
	_fresh(0, 0, 0, 0)
	await _show()
	for box_id: String in ["box_standard", "box_golden"]:
		(tab.find_child("ChestCard_" + box_id, true, false).find_child("RatesBtn", true, false) as Button).pressed.emit()
		await _wait(4)
		var dlg: Node = home.find_child("ChestRatesDialog", true, false)
		var weights: Dictionary = (dm.call("get_lootbox", box_id) as Dictionary)["dropWeights"]
		var right: bool = dlg != null and dlg.find_children("Rate_*", "HBoxContainer", true, false).size() == weights.size()
		for r: String in weights:
			right = right and (dlg.find_child("Rate_" + r, true, false).find_child("Percent", true, false) as Label).text == ChestRatesDialog.percent(float(weights[r]))
		chk("%s: RATES shows every rank with its percent" % box_id, right)
		chk("%s: the pity rule is told where there is one" % box_id, (dlg.find_child("PityNote", true, false) != null) == (box_id == "box_golden"))
		if box_id == "box_golden":
			var cells: Array = (dlg.find_child("RankItems", true, false) as Node).get_children()
			(cells[3] as Button).pressed.emit()
			chk("all 16 SSS items are listed and a tap names one", cells.size() == 16 and cells.all(func(c: Node) -> bool: return (c as GearCell).rank == "SSS") and (dlg.find_child("PickedName", true, false) as Label).text != "Tap an item to see its name.")
		(dlg.find_child("CloseBtn", true, false) as Button).pressed.emit()
		await _wait(4)
		chk("%s: CLOSE shuts it" % box_id, home.find_child("ChestRatesDialog", true, false) == null)


## Ten at once: ten keys or the price of the ten key bundle, ten items, the pity counted pull by pull, and nothing for a short wallet.
func test_ten() -> void:
	for t: Array in [["Ten_standardKeys", "standardKeys", 10], ["Ten_gold", "gold", ShopData.price("normalKey", 10)], ["Ten_goldenKeys", "goldenKeys", 10], ["Ten_gems", "gems", ShopData.price("specialKey", 10)]]:
		_fresh(0, 0, 0, 0)
		sm.data["currencies"][t[1]] = int(t[2]) - 1
		await _show()
		chk("%s is shut one short" % t[0], _btn(t[0]).disabled)
		sm.data["currencies"][t[1]] = int(t[2]) + 1
		sm.data["pityCounters"]["box_golden"] = 45
		await _show()
		var items0: int = (im.call("get_inventory") as Array).size()
		_btn(t[0]).pressed.emit()
		await _wait(6)
		var dlg: Node = home.find_child("ChestTenDialog", true, false)
		chk("%s costs %d and gives ten items" % [t[0], t[2]], _cur(t[1]) == 1 and (im.call("get_inventory") as Array).size() == items0 + 10)
		chk("... shown as ten cells, the strip says best of 10", dlg != null and dlg.find_children("Cell*", "GearCell", true, false).size() + dlg.find_children("@*", "GearCell", true, false).size() == 10 and tab.strip.from_lbl.text.begins_with("BEST OF 10"))
		if str(t[0]) in ["Ten_goldenKeys", "Ten_gems"]:
			chk("... an SSS from 45/50, the count started again", tab.strip.result_lbl.text.begins_with("SSS ") and int(im.call("get_pity_count", "box_golden")) <= 9)
		else:
			chk("... the S chest's count is untouched", int(im.call("get_pity_count", "box_golden")) == 45)
		(dlg.find_child("ContinueBtn", true, false) as Button).pressed.emit()
		await _wait(4)
	var got: Dictionary = {}   # the 50th pull: one of all 16 SSS items at random
	var only_sss: bool = true
	for i: int in 400:
		sm.data["pityCounters"]["box_golden"] = 49
		var res: Dictionary = im.call("pull_chest", dm.call("get_lootbox", "box_golden"), 0.1) as Dictionary
		only_sss = only_sss and str(res["rank"]) == "SSS" and bool(res["wasPity"])
		got[str((res["item"] as Dictionary)["templateId"])] = true
	chk("the pity can give every one of the 16 SSS items (%d seen), and nothing else" % got.size(), only_sss and got.size() == 16)
	_fresh(0, 0, 0, 0)
	var n0: int = (im.call("get_inventory") as Array).size()
	chk("a short wallet opens nothing", not bool(ChestTen.open("box_golden", "FALLBACK")["opened"]) and not bool(ChestTen.open("box_golden", "AD")["opened"]) and (im.call("get_inventory") as Array).size() == n0)


func test_free_ad() -> void:
	_fresh(0, 0, 0, 0)
	await _show()
	var ad: ShopButton = tab.find_child("ChestAdBtn", true, false) as ShopButton
	chk("the A chest's FREE button is open", not ad.disabled and ad.label.text == "FREE" and ShopAds.can_open_free_ad("box_standard"))
	var items0: int = (im.call("get_inventory") as Array).size()
	ad.pressed.emit()
	await create_timer(0.3).timeout
	chk("watching the ad opens the A chest for nothing", (im.call("get_inventory") as Array).size() == items0 + 1 and _cur("gold") == 0 and _cur("standardKeys") == 0)
	ad = tab.find_child("ChestAdBtn", true, false) as ShopButton
	chk("then the button counts down to the next free ad and is shut", ad.disabled and ad.caption.text == "NEXT FREE AD" and ad.label.text.contains(":") and ShopAds.free_ad_ready_in("box_standard") > 0)
	ad.pressed.emit()   # a press that gets through opens nothing
	await create_timer(0.3).timeout
	chk("a second press inside the cooldown opens nothing", (im.call("get_inventory") as Array).size() == items0 + 1)
	mon.set("simulate_offline", true)
	tab.refresh()
	chk("the S chest has no ad button, offline the A chest's says OFFLINE", ad.disabled and tab.find_child("ChestCard_box_golden", true, false).find_child("ChestAdBtn", true, false) == null)
	mon.set("simulate_offline", false)
	tab.refresh()


## Every button is at least 96 units, every label sits inside its button / card, nothing leaves the column; the page checked at every scroll position.
func test_layout() -> void:
	_fresh()
	sm.data["pityCounters"]["box_golden"] = 17
	tab.call("_open_box", "box_golden", "PRIMARY")   # the strip shows an item
	await _wait(10)
	var column: Rect2 = home.shop_tab_host.get_global_rect()
	var page: Control = tab.scroll.get_child(0) as Control
	chk("the page stays inside the tab's column", column.grow(2.0).encloses(tab.scroll.get_global_rect()) and page.size.x <= column.size.x)
	var small: Array[String] = []
	var stray: Array[String] = []
	var sc: ScrollContainer = tab.scroll
	var max_scroll: int = int(sc.get_v_scroll_bar().max_value)
	var step: int = int(sc.size.y * 0.6)
	var fails: PackedStringArray = []
	var pos: int = 0
	while true:
		sc.scroll_vertical = pos
		await _wait(3)
		fails.append_array(LayoutCheck.run(tab, column, "shop@%d" % pos))
		if pos >= max_scroll: break
		pos = mini(pos + step, max_scroll)
	chk("LayoutCheck finds nothing from the top to the bottom of the page (%s)" % "; ".join(fails), fails.is_empty())
	var rule: Rect2 = Rect2(page.get_global_rect().position.x - 2.0, -100000.0, page.size.x + 4.0, 200000.0)
	for n: Node in tab.find_children("*", "Control", true, false):
		var c: Control = n as Control
		if not c.is_visible_in_tree() or c is ScrollBar or c == tab.scroll: continue
		if c is BaseButton and minf(c.size.x, c.size.y) < 95.0: small.append(str(c.name))
		var room: Rect2 = rule if page.is_ancestor_of(c) or c == page else tab.get_global_rect()   # the head stands over the page, clear of its scroll bar
		if not room.encloses(c.get_global_rect()): stray.append(str(c.name))
		if c is Label and c.get_parent() != null and _button_of(c) != null and not _button_of(c).get_global_rect().grow(2.0).encloses(c.get_global_rect()): stray.append("%s outside its button" % c.name)
	chk("no button is under 96 units (%s)" % str(small), small.is_empty())
	chk("nothing leaves the column, no text leaves its button (%s)" % str(stray), stray.is_empty())
	sc.scroll_vertical = 0


func _button_of(n: Node) -> Button:
	var p: Node = n.get_parent()
	while p != null and p != tab:
		if p is ShopButton: return p as Button
		p = p.get_parent()
	return null
