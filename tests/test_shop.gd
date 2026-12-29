extends SceneTree
## Headless tests for the Shop tab (Phase 3, owner 2026-12-21): one chest on the plinth with two
## buttons, three doors to the pages HEROES, KEYS and FREE REWARDS (owner, 2026-12-25), the key store (data/shop.json), BUY a hero through HeroUnlock (the Hero tab's UNLOCK uses it too),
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
	await test_doors()
	await test_keys()
	await test_poor()
	await test_heroes()
	await test_ads()
	await test_weekly()
	await test_chests()
	await test_free_ad()
	await test_show()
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


## Puts a chest on the plinth with these keys and this wallet.
func _chest(id: String, cur: Dictionary = {}) -> ShopShrine:
	for k: String in cur: sm.data["currencies"][k] = cur[k]
	tab._rest = 0.0
	tab.shrine.show_box(id)
	tab.refresh()
	return tab.shrine


func _btn(node_name: String) -> ShopButton:
	tab._rest = 0.0   # a finger that takes its time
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
	var shr: ShopShrine = tab.shrine
	chk("the Shop opens on the chests, the S chest on the plinth, no page behind a door showing", tab.page == "CHESTS" and shr.visible and not tab.scroll.visible and shr.box_id == "box_golden" and shr.is_special())
	chk("the first page fits the screen: stage, plate, doors one under the other, nothing past the foot", shr.get_global_rect().end.y <= home.shop_tab_host.get_global_rect().end.y and shr.get_combined_minimum_size().y <= shr.size.y + 1.0
		and shr.get_child(0).position.y < shr.get_child(1).position.y and shr.get_child(1).position.y < shr.get_child(2).position.y)
	chk("the title has no icon", tab.find_child("ScreenHead", true, false).get_child(0).find_children("*", "TextureRect", true, false).is_empty())
	chk("the S chest: the pity bar and no FREE button", shr.pity_bar.is_visible_in_tree() and not shr.ad_btn.visible)
	sm.data["pityCounters"]["box_golden"] = 17
	tab.refresh()
	chk("the pity reads 17/50, the SSS badge at its end", shr.pity_lbl.text == "17/50" and is_equal_approx(shr.pity_bar.value, 17.0) and shr.find_child("PityRank", true, false).get_child_count() == 1)
	var ranks: Node = shr.find_child("ChestRanks", true, false)
	var pic: Texture2D = (shr.find_child("ChestPicture", true, false) as TextureRect).texture
	var s_ranks: int = ranks.get_child_count()
	(shr.find_child("NextChestBtn", true, false) as Button).pressed.emit()
	chk("the arrow brings the A chest: its picture, its ranks, the FREE button instead of the pity", shr.box_id == "box_standard" and (shr.find_child("ChestPicture", true, false) as TextureRect).texture != pic
		and s_ranks == 5 and ranks.get_child_count() == 4 and shr.ad_btn.visible and not shr.pity_bar.is_visible_in_tree())
	(shr.find_child("PrevChestBtn", true, false) as Button).pressed.emit()
	chk("... the other arrow brings the S chest back, a dot on the arrows for the free opening that waits", shr.box_id == "box_golden" and shr.stage.dots[0].visible and shr.stage.dots[1].visible)
	# the payment: keys first, the currency without enough of them
	_chest("box_golden", {"goldenKeys": 1, "gems": 900})
	chk("one key: OPEN x1 takes the key and shows no price, OPEN x10 asks Gems and is shut at 900", shr.mode_for(1) == "PRIMARY" and not shr.one_btn.label.visible and shr.one_btn.caption.text == "×1" and shr.mode_for(10) == "FALLBACK" and shr.ten_btn.label.text == UiKit.fmt_short(ShopData.price("specialKey", 10), true) and shr.ten_btn.disabled)
	_chest("box_golden", {"goldenKeys": 0})
	chk("no key: OPEN x1 asks the Gem price", shr.mode_for(1) == "FALLBACK" and shr.one_btn.label.text == UiKit.fmt_short(_fb("box_golden"), true) and not shr.one_btn.disabled)
	_chest("box_standard", {"standardKeys": 10, "gold": 0})
	chk("ten keys: OPEN x10 takes them with no Gold at all", shr.mode_for(10) == "PRIMARY" and not shr.ten_btn.label.visible and not shr.ten_btn.disabled)


## The three doors, what they say, and BACK: a page, the chests, Home.
func test_doors() -> void:
	_fresh()
	await _show()
	chk("a red dot on FREE while ads are left, none on KEYS", (tab.shrine.doors["REWARDS"] as ShopDoor).dot.visible and not (tab.shrine.doors["KEYS"] as ShopDoor).dot.visible)
	var blocks: Dictionary = {"HEROES": "HeroesBlock", "KEYS": "KeysBlock", "REWARDS": "RewardsBlock"}
	for p: String in blocks:
		(tab.shrine.doors[p] as ShopDoor).pressed.emit()
		await _wait(3)
		var open: Array = blocks.values().filter(func(n: String) -> bool: return (tab.find_child(n, true, false) as Control).is_visible_in_tree())
		chk("the door %s opens its page alone" % p, open == [blocks[p]] and not tab.shrine.visible)
		(tab.find_child("BackBtn", true, false) as Button).pressed.emit()
		await _wait(2)
		chk("... and BACK returns to the chests, still in the Shop", tab.page == "CHESTS" and tab.shrine.visible and home.shop_tab_host.visible)
	tab.open_page("KEYS")
	home.notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	chk("the phone's Back does the same", tab.page == "CHESTS" and home.shop_tab_host.visible)
	home.notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	await _wait(2)
	chk("... and from the chests it goes Home", not home.shop_tab_host.visible)
	home.switch_tab("SHOP")
	tab.open_page("HEROES")
	home.switch_tab("HOME"); home.switch_tab("SHOP")
	await _wait(8)
	chk("the Shop always opens on the chests", tab.page == "CHESTS")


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
	chk("... the page shows the keys held (x7) and every button is shut", tab.find_child("Held_normalKey", true, false).text == "×7" and _btn("KeyBuy_normalKey_10").disabled and _btn("KeyBuy_normalKey_1").disabled)
	_btn("KeyBuy_normalKey_10").pressed.emit()   # too dear: nothing changes
	await _wait(3)
	chk("a bundle the wallet cannot pay changes nothing", _cur("gold") == 1 and _cur("standardKeys") == 7)
	_btn("KeyBuy_specialKey_5").pressed.emit()
	await _wait(3)
	chk("five special keys: -%d Gems, +5 keys" % s5, _cur("gems") == s1 + 1 and _cur("goldenKeys") == 5)
	_btn("KeyBuy_specialKey_1").pressed.emit()
	await _wait(3)
	chk("one special key: -%d Gems, +1 key" % s1, _cur("gems") == 1 and _cur("goldenKeys") == 6 and tab.find_child("Held_specialKey", true, false).text == "×6")
	var held: Callable = func(b: String) -> String: return (_chest(b).stage.find_child("KeysHeld", true, false) as CostChip).value_label.text
	chk("the plate beside the chest reads the keys bought: 7 and 6", held.call("box_standard") == "7" and held.call("box_golden") == "6")
	chk("a purchase leaves the other wallets alone", _cur("upgradeStones") == stones)


func test_poor() -> void:
	var n1: int = ShopData.price("normalKey", 1)
	var s1: int = ShopData.price("specialKey", 1)
	_fresh(n1 - 1, s1 - 1, 0, 0)
	await _show()
	tab.open_page("KEYS")   # a button dims as it is drawn
	await _wait(3)
	var all_shut: bool = true
	for block: String in ShopData.blocks():
		for o: Dictionary in ShopData.offers(block):
			var b: ShopButton = _btn("KeyBuy_%s_%d" % [block, int(o["count"])])
			if not b.disabled or not ButtonKit.is_dimmed(b): all_shut = false   # shut: the locked face, its content dimmed by ButtonKit
	chk("a wallet one short of a single key shuts and greys every key button", all_shut)
	for id: String in ["box_standard", "box_golden"]:
		var shr: ShopShrine = _chest(id)
		chk("... and both buttons of %s" % id, shr.one_btn.disabled and shr.ten_btn.disabled and ButtonKit.is_dimmed(shr.one_btn))
	_btn("KeyBuy_normalKey_1").pressed.emit()   # a press that gets through anyway buys nothing
	await _wait(2)
	chk("... and a press on one buys nothing", _cur("gold") == n1 - 1 and _cur("standardKeys") == 0)
	_fresh(n1, s1, 0, 0)
	await _show()
	chk("exactly the price opens the single key's button, not the bundle's", not _btn("KeyBuy_normalKey_1").disabled and not _btn("KeyBuy_specialKey_1").disabled and _btn("KeyBuy_normalKey_5").disabled and _btn("KeyBuy_specialKey_5").disabled)
	tab.open_page("CHESTS")


func test_heroes() -> void:
	var hell: Dictionary = dm.call("get_hero", HELL)
	var cost: int = int(hell["unlockCost"])
	_fresh(1000, cost - 1, 0, 0)
	await _show()
	var grid: GridContainer = tab.find_child("HeroGrid", true, false) as GridContainer
	var names: Array[String] = []
	for c: Node in grid.get_children(): names.append(str(c.name))
	chk("a card per hero in heroes.json order (%s)" % str(names), names == ["HeroCard_%s" % ALD, "HeroCard_%s" % HELL, "HeroCard_hero_althea_cineris", "HeroCard_hero_valeria_veyr"])
	chk("the free hero carries the tick, with his rank badge B", tab.find_child("Status_%s" % ALD, true, false) != null and tab.find_child("BuyBtn_%s" % ALD, true, false) == null
		and (tab.find_child("HeroCard_%s" % ALD, true, false).find_child("RankBadge", true, false).get_child(0) as Label).text == "B")
	var buy: ShopButton = _btn("BuyBtn_%s" % HELL)
	chk("the samurai (rank A) shows his Gem price on a BUY button, shut with one Gem too few", buy != null and buy.label.text == UiKit.fmt_short(cost, true) and buy.disabled and tab.find_child("HeroCard_%s" % HELL, true, false).find_child("RankBadge", true, false).get_child(0).text == "A")
	var alt_buy: ShopButton = _btn("BuyBtn_hero_althea_cineris")
	chk("Althea (rank S) has a BUY button with her own price", alt_buy != null and alt_buy.label.text == UiKit.fmt_short(int(root.get_node("DataManager").call("get_hero", "hero_althea_cineris")["unlockCost"]), true) and alt_buy.disabled)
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
	chk("the Hero tab offers UNLOCK for the same price", (unlock.find_children("*", "CostChip", true, false)[0] as CostChip).value_label.text == UiKit.fmt_short(cost, true) and not unlock.disabled and HeroUnlock.can_buy(hell))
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
	chk("a row reads +amount, its button used/limit", rows[0].find_child("Amount", true, false).text == "+350" and _btn("WatchBtn_ad_daily_gold").label.text == "0/3"
		and rows[2].find_child("Amount", true, false).text == "+1" and _btn("WatchBtn_ad_daily_key").label.text == "0/1")
	var watch: ShopButton = _btn("WatchBtn_ad_daily_gold")
	chk("the ad button is open", not watch.disabled)
	mon.set("mock_ad_delay_sec", 0.5)   # a slow ad, to look at the page while it plays
	watch.pressed.emit()
	await _wait(2)
	chk("while the ad plays every WATCH AD is shut", _btn("WatchBtn_ad_daily_gems").disabled and _btn("WatchBtn_ad_daily_key").disabled and _cur("gold") == 0)
	await create_timer(0.7).timeout
	mon.set("mock_ad_delay_sec", 0.01)
	chk("the ad's reward is claimed: +350 Gold, 1/3 today", _cur("gold") == 350 and _btn("WatchBtn_ad_daily_gold").label.text == "1/3" and not _btn("WatchBtn_ad_daily_gems").disabled)
	for i: int in range(2):
		_btn("WatchBtn_ad_daily_gold").pressed.emit()
		await create_timer(0.3).timeout
	chk("three ads pay 1,050 Gold, then the limit shuts the button", _cur("gold") == 1050 and _btn("WatchBtn_ad_daily_gold").disabled and _btn("WatchBtn_ad_daily_gold").label.text == "3/3")
	_btn("WatchBtn_ad_daily_gold").pressed.emit()   # over the limit: pays nothing
	await create_timer(0.3).timeout
	chk("a used-up offer pays nothing more", _cur("gold") == 1050)
	_btn("WatchBtn_ad_daily_key").pressed.emit()
	await create_timer(0.3).timeout
	chk("the special key offer pays a special key", _cur("goldenKeys") == 1 and tab.find_child("Held_specialKey", true, false).text == "×1" and _btn("WatchBtn_ad_daily_key").disabled)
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
		if b == null or b.label.text != "×%d" % int(t["amount"]) or (tab.find_child("Tier_%d" % int(t["ads"]), true, false) as Label).text != str(int(t["ads"])) or not b.disabled: texts_ok = false
	chk("with no ad watched every tier button is shut and reads its reward", texts_ok and tab.find_child("WeeklyProgress", true, false).text == "0/%d" % int(tiers.back()["ads"]))
	var t0: Dictionary = tiers[0]; var t1: Dictionary = tiers[1]
	var cur0: String = str(t0["currency"])
	ms["weeklyAdsWatched"] = int(t0["ads"])
	await _show()
	chk("the first tier opens when the count reaches it, the second stays shut", not _btn("WeeklyBtn_%d" % int(t0["ads"])).disabled and _btn("WeeklyBtn_%d" % int(t1["ads"])).disabled
		and tab.find_child("WeeklyProgress", true, false).text == "%d/%d" % [int(t0["ads"]), int(tiers.back()["ads"])])
	var before: int = _cur(cur0)
	_btn("WeeklyBtn_%d" % int(t0["ads"])).pressed.emit()
	await _wait(3)
	var done: ShopButton = _btn("WeeklyBtn_%d" % int(t0["ads"]))
	chk("a claim pays the tier's reward and the button flips to a tick (shut)", _cur(cur0) == before + int(t0["amount"]) and done.disabled and done.label.text.is_empty() and (ms["claimedWeeklyTiers"] as Array).has(int(t0["ads"])))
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
	chk("a WATCH AD counts in the week's progress", tab.find_child("WeeklyProgress", true, false).text == "1/%d" % int(tiers.back()["ads"]))


## The opening that shows: its item's name, and its best rank.
func _picked() -> String: return ((home.find_child("ChestShow", true, false) as Node).find_child("PickedName", true, false) as Label).text
func _best_rank() -> String: return str(((home.find_child("ChestShow", true, false) as ChestShow)._prizes._results.back() as Dictionary)["rank"])


func test_chests() -> void:
	_fresh(12000, 900, 2, 1)
	await _show()
	var items0: int = (im.call("get_inventory") as Array).size()
	_chest("box_standard").one_btn.pressed.emit()
	await _wait(4)
	var strip: ShopResultStrip = tab.strip
	chk("no strip tells again what the opening shows", not strip.visible)
	var shown: String = _picked()
	chk("opening the A chest with a key spends the key and adds an item (%s)" % shown, _cur("standardKeys") == 1 and (im.call("get_inventory") as Array).size() == items0 + 1)
	var item_name: String = str((dm.call("get_equipment", str((im.call("get_inventory") as Array)[items0]["templateId"])) as Dictionary)["name"])
	chk("the opening names the item", shown == item_name)
	_chest("box_standard", {"standardKeys": 0}).one_btn.pressed.emit()
	await _wait(4)
	chk("opening the A chest with Gold costs its Gold price", _cur("gold") == 12000 - _fb("box_standard") and (im.call("get_inventory") as Array).size() == items0 + 2)
	_chest("box_golden").one_btn.pressed.emit()
	await _wait(4)
	chk("opening the S chest with its special key spends it and counts a pull", _cur("goldenKeys") == 0 and (int(im.call("get_pity_count", "box_golden")) >= 1 or _best_rank() == "SSS"))
	_chest("box_golden").one_btn.pressed.emit()
	await _wait(4)
	chk("opening the S chest with Gems costs its Gem price", _cur("gems") == 900 - _fb("box_golden") and (im.call("get_inventory") as Array).size() == items0 + 4)
	sm.data["pityCounters"]["box_golden"] = 49
	sm.data["currencies"]["goldenKeys"] = 1
	await _show()
	_chest("box_golden").one_btn.pressed.emit()
	await _wait(4)
	var says: Array = home.find_child("ChestShow", true, false).find_children("*", "Label", true, false)
	chk("the 50th pull is an SSS, the opening says PITY! and the bar starts again", _best_rank() == "SSS" and says.any(func(l: Node) -> bool: return (l as Label).text == "PITY!") and tab.shrine.pity_lbl.text == "0/50")
	_fresh(0, 0, 0, 0)
	await _show()
	tab.call("_open_box", "box_standard", "PRIMARY")   # a chest forced shut by a press that gets through
	await _wait(2)
	chk("a chest the wallet cannot pay stays shut and the strip says why", tab.strip.result_lbl.text.begins_with("Not enough") and tab.strip.is_visible_in_tree() and tab.strip.size.y < 260.0 and tab.strip.get_global_rect().end.y <= tab.shrine.stage.get_global_rect().end.y + 1.0)
	sm.data["currencies"]["standardKeys"] = 1
	tab.call("_open_box", "box_standard", "PRIMARY")
	await _wait(2)
	chk("... and it goes when a chest opens", not tab.strip.visible)


## The opening itself: shut until its beats are done, a tap jumps to the end, only CONTINUE closes it, what it shows is what went into the bag, Back does the same, the stage's own chest hides.
func test_show() -> void:
	_fresh(0, 0, 0, 30)
	sm.data["pityCounters"]["box_golden"] = 49
	await _show()
	var pic: TextureRect = tab.shrine.find_child("ChestPicture", true, false) as TextureRect
	var items0: int = (im.call("get_inventory") as Array).size()
	_chest("box_golden").one_btn.pressed.emit()
	await _wait(3)
	var show: ChestShow = home.find_child("ChestShow", true, false) as ChestShow
	var inv: Array = im.call("get_inventory") as Array
	chk("the opening lies over the page, the page's own chest is gone, the piece is in the bag already", show != null and pic.self_modulate.a == 0.0 and inv.size() == items0 + 1)
	chk("... nothing to press before it is done", not show.is_done() and not show.button.visible)
	chk("... it shows what was granted", str((show.things()[0]["item"] as Dictionary)["instanceId"]) == str((inv.back() as Dictionary)["instanceId"]))
	var click := InputEventMouseButton.new()
	click.button_index = MOUSE_BUTTON_LEFT; click.pressed = true
	show._gui_input(click)
	await _wait(2)
	chk("a tap jumps to the end: CONTINUE, the name, PITY!", show.is_done() and show.button.visible and (show.find_child("PickedName", true, false) as Label).is_visible_in_tree() and show.find_children("*", "Label", true, false).any(func(l: Node) -> bool: return (l as Label).text == "PITY!"))
	show._gui_input(click)
	await _wait(2)
	chk("... a second tap beside the button closes nothing", is_instance_valid(show) and not show.is_queued_for_deletion())
	show.button.pressed.emit()
	await _wait(3)
	chk("CONTINUE closes it and the chest is back on the page", home.find_child("ChestShow", true, false) == null and pic.self_modulate.a == 1.0)
	Harvest.finish()
	_chest("box_golden").ten_btn.pressed.emit()
	await _wait(3)
	show = home.find_child("ChestShow", true, false) as ChestShow
	var last: Array = (im.call("get_inventory") as Array).slice(-10).map(func(i: Dictionary) -> String: return str(i["instanceId"]))
	var shown: Array = show.things().map(func(t: Dictionary) -> String: return str((t["item"] as Dictionary)["instanceId"]))
	last.sort(); shown.sort()
	chk("ten: exactly the ten that were granted", last == shown)
	show.notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	await _wait(2)
	chk("Back jumps to the end first", is_instance_valid(show) and show.is_done())
	var cell: GearCell = show.find_child("Cell3", true, false) as GearCell
	cell.pressed.emit()
	chk("a tap on one of the ten names it", (show.find_child("PickedName", true, false) as Label).is_visible_in_tree() and (show.find_child("PickedName", true, false) as Label).text != "")
	show.notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	await _wait(3)
	chk("... then closes it", home.find_child("ChestShow", true, false) == null)
	Harvest.finish()
	seed(3)
	_chest("box_golden").one_btn.pressed.emit()   # left alone it comes to its end by itself
	show = home.find_child("ChestShow", true, false) as ChestShow
	var n: int = 0
	while not show.is_done() and n < 600:
		show._process(1.0 / 60.0); n += 1
	chk("left alone it ends by itself within 4 s (%.1f)" % (float(n) / 60.0), show.is_done() and n < 240 and show.button.visible)
	show.close()
	Harvest.finish()


## The RATES button: a dialog with a row per rank, and the pity rule on the S chest only.
func test_rates() -> void:
	_fresh(0, 0, 0, 0)
	await _show()
	for box_id: String in ["box_standard", "box_golden"]:
		(_chest(box_id).find_child("RatesBtn", true, false) as Button).pressed.emit()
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
			chk("all 16 SSS items are listed and a tap names one", cells.size() == 16 and cells.all(func(c: Node) -> bool: return (c as GearCell).rank == "SSS") and (dlg.find_child("PickedName", true, false) as Label).text != "")
		(dlg.find_child("CloseBtn", true, false) as Button).pressed.emit()
		await _wait(4)
		chk("%s: CLOSE shuts it" % box_id, home.find_child("ChestRatesDialog", true, false) == null)


## Ten at once: ten keys or the price of the ten key bundle, ten items, the pity counted pull by pull, and nothing for a short wallet.
func test_ten() -> void:
	for t: Array in [["box_standard", "standardKeys", 10], ["box_standard", "gold", ShopData.price("normalKey", 10)], ["box_golden", "goldenKeys", 10], ["box_golden", "gems", ShopData.price("specialKey", 10)]]:
		_fresh(0, 0, 0, 0)
		sm.data["currencies"][t[1]] = int(t[2]) - 1
		await _show()
		chk("%s ten for %s is shut one short" % [t[0], t[1]], _chest(t[0]).ten_btn.disabled)
		sm.data["currencies"][t[1]] = int(t[2]) + 1
		sm.data["pityCounters"]["box_golden"] = 45
		await _show()
		var items0: int = (im.call("get_inventory") as Array).size()
		_chest(t[0]).ten_btn.pressed.emit()
		await _wait(6)
		var dlg: ChestShow = home.find_child("ChestShow", true, false) as ChestShow
		chk("%s ten costs %d %s and gives ten items" % [t[0], t[2], t[1]], _cur(t[1]) == 1 and (im.call("get_inventory") as Array).size() == items0 + 10)
		chk("... shown as ten cells, no strip on the page", not tab.strip.visible and dlg != null and dlg.find_children("Cell*", "GearCell", true, false).size() == 10)
		if t[0] == "box_golden":
			chk("... an SSS from 45/50, the count started again", _best_rank() == "SSS" and int(im.call("get_pity_count", "box_golden")) <= 9)
		else:
			chk("... the S chest's count is untouched", int(im.call("get_pity_count", "box_golden")) == 45)
		dlg.skip()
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
	_chest("box_standard")
	var ad: ShopButton = tab.shrine.ad_btn
	chk("the A chest's FREE button is open", not ad.disabled and ad.label.text == "FREE" and ShopAds.can_open_free_ad("box_standard"))
	var items0: int = (im.call("get_inventory") as Array).size()
	ad.pressed.emit()
	await create_timer(0.3).timeout
	chk("watching the ad opens the A chest for nothing", (im.call("get_inventory") as Array).size() == items0 + 1 and _cur("gold") == 0 and _cur("standardKeys") == 0)
	chk("then the button counts down to the next free ad and is shut", ad.disabled and ad.label.text.contains(":") and ShopAds.free_ad_ready_in("box_standard") > 0)
	ad.pressed.emit()   # a press that gets through opens nothing
	await create_timer(0.3).timeout
	chk("a second press inside the cooldown opens nothing", (im.call("get_inventory") as Array).size() == items0 + 1)
	mon.set("simulate_offline", true)
	tab.refresh()
	chk("offline the FREE button says OFFLINE", ad.disabled and ad.label.text == "OFFLINE")
	mon.set("simulate_offline", false)
	tab.refresh()


## On every page: buttons of at least 96 units, every label inside its button, nothing out of the column.
func test_layout() -> void:
	_fresh()
	sm.data["pityCounters"]["box_golden"] = 17
	var column: Rect2 = home.shop_tab_host.get_global_rect()
	for p: String in ["box_golden", "box_standard", "strip", "HEROES", "KEYS", "REWARDS"]:
		if ShopLootboxTab.TITLES.has(p): tab.open_page(p)
		elif p == "strip": tab.shrine.stage.answer({"opened": false, "reason": "PAYMENT_FAILED"})
		else: _chest(p)
		await _wait(10)
		Harvest.finish()   # the pieces still on their way to the bag are no buttons
		var fails: PackedStringArray = LayoutCheck.run(tab, column, "shop@%s" % p)
		chk("%s: LayoutCheck finds nothing (%s)" % [p, "; ".join(fails)], fails.is_empty())
		var small: Array[String] = []
		var stray: Array[String] = []
		for n: Node in tab.find_children("*", "Control", true, false):
			var c: Control = n as Control
			if not c.is_visible_in_tree() or c is ScrollBar or c.name.begins_with("@TextureRect") or c.get_parent() is RedDot: continue   # the glow may reach past the stage
			if c is BaseButton and minf(c.size.x, c.size.y) < 95.0: small.append(str(c.name))
			if not column.grow(1.0).encloses(c.get_global_rect()): stray.append(str(c.name))
			if c is Label and _button_of(c) != null and not _button_of(c).get_global_rect().grow(2.0).encloses(c.get_global_rect()): stray.append("%s outside its button" % c.name)
		var on_rim: Array[String] = []   # words keep clear of the stone rims (owner, 2026-12-25)
		for b: Node in tab.find_children("*", "ShopButton", true, false):
			var face: Rect2 = (b as Control).get_global_rect().grow_individual(-ShopButton.SIDE + 1.0, -(b as Control).size.y * 0.2, -ShopButton.SIDE + 1.0, -(b as Control).size.y * 0.2)
			for l: Label in [(b as ShopButton).caption, (b as ShopButton).label]:
				var r: Rect2 = l.get_global_rect()
				r = Rect2(r.position.x, r.get_center().y - l.get_theme_font_size("font_size") * 0.5, r.size.x, l.get_theme_font_size("font_size"))
				if l.is_visible_in_tree() and not face.encloses(r): on_rim.append("%s/%s" % [b.name, l.text])
		for c: Node in tab.find_children("*", "PanelContainer", true, false):
			var box: StyleBox = (c as Control).get_theme_stylebox("panel")
			for l: Node in c.find_children("*", "Label", true, false):
				if (l as Label).is_visible_in_tree() and box is ChamferBox and (c as Control).size.y > 130.0 and not (c as Control).get_global_rect().grow(-24.0).encloses((l as Control).get_global_rect()): on_rim.append("%s/%s" % [c.name, (l as Label).text])
		chk("%s: no word on a rim (%s)" % [p, str(on_rim)], on_rim.is_empty())
		chk("%s: no button under 96 units (%s), nothing leaves the column or its button (%s)" % [p, str(small), str(stray)], small.is_empty() and stray.is_empty())
	tab.open_page("CHESTS")


func _button_of(n: Node) -> Button:
	var p: Node = n.get_parent()
	while p != null and p != tab:
		if p is ShopButton: return p as Button
		p = p.get_parent()
	return null
