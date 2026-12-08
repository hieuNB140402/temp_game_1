extends Node
## Hybrid-Casual Ads & IAP wrapper with Editor Mock Mode, VIP Skip Ads, and Interstitial guardrails.

const INTERSTITIAL_COOLDOWN_SEC: int = 180
const MIN_INTERSTITIAL_STAGE: int = 6

@export var mock_ad_delay_sec: float = 1.0
var simulate_offline: bool = false

var _admob_plugin: Object = null
var _billing_plugin: Object = null
var _pending_reward_placement: String = ""


func _ready() -> void:
	if OS.has_feature("mobile"):
		_init_mobile_plugins()


func is_mobile_runtime() -> bool:
	return OS.has_feature("mobile")


func is_online() -> bool:
	if simulate_offline:
		return false
	if is_mobile_runtime():
		return _admob_plugin != null or _billing_plugin != null
	return true


func has_vip_skip_ads() -> bool:
	var mon: Dictionary = SaveManager.data.get("monetization", {})
	return bool(mon.get("hasVipSkipAds", false))


func has_no_ads() -> bool:
	var mon: Dictionary = SaveManager.data.get("monetization", {})
	return bool(mon.get("hasNoAds", false)) or has_vip_skip_ads()


func show_rewarded_ad(placement_id: String) -> void:
	if has_vip_skip_ads():
		EventBus.ad_reward_granted.emit(placement_id)
		return
	if not is_online():
		EventBus.ad_failed_or_closed.emit(placement_id)
		return
	if is_mobile_runtime() and _admob_plugin != null:
		_pending_reward_placement = placement_id
		_admob_plugin.call("show_rewarded_ad")
		return

	# Editor / PC Mock Mode
	var delay: float = maxf(0.01, mock_ad_delay_sec)
	await get_tree().create_timer(delay).timeout
	if simulate_offline:
		EventBus.ad_failed_or_closed.emit(placement_id)
		return
	EventBus.ad_reward_granted.emit(placement_id)


func can_show_interstitial(stage_num: int, was_boss_defeat: bool, now_ts: int = -1) -> bool:
	if has_no_ads() or not is_online():
		return false
	if stage_num < MIN_INTERSTITIAL_STAGE:
		return false
	if was_boss_defeat:
		return false
	var now: int = SaveManager.get_now_unix(now_ts)
	var last_ts: int = int(SaveManager.data.get("monetization", {}).get("interstitialLastShownTimestamp", 0))
	return (now - last_ts) >= INTERSTITIAL_COOLDOWN_SEC


func try_show_interstitial(stage_num: int, was_boss_defeat: bool, now_ts: int = -1) -> bool:
	if not can_show_interstitial(stage_num, was_boss_defeat, now_ts):
		return false
	var now: int = SaveManager.get_now_unix(now_ts)
	var mon: Dictionary = SaveManager.data.get("monetization", {})
	mon["interstitialLastShownTimestamp"] = now
	SaveManager.data["monetization"] = mon
	SaveManager.save_game(now_ts)
	if is_mobile_runtime() and _admob_plugin != null:
		_admob_plugin.call("show_interstitial")
	return true


func purchase_iap(product_id: String) -> bool:
	if product_id.is_empty():
		return false
	if not is_online():
		return false
	if is_mobile_runtime() and _billing_plugin != null:
		_billing_plugin.call("purchase", product_id)
		return true

	# Editor / PC Mock Mode: instant IAP success
	_apply_iap_entitlement(product_id)
	EventBus.iap_purchase_succeeded.emit(product_id)
	return true


func restore_purchases() -> Array[String]:
	var mon: Dictionary = SaveManager.data.get("monetization", {})
	var purchased: Array = mon.get("purchasedProducts", [])
	var restored: Array[String] = []
	if is_mobile_runtime() and _billing_plugin != null:
		_billing_plugin.call("queryPurchases", "inapp")
	for pid: Variant in purchased:
		var s: String = str(pid)
		restored.append(s)
		_sync_non_consumable_flag(s)
	SaveManager.save_game()
	return restored


func _apply_iap_entitlement(product_id: String) -> void:
	var mon: Dictionary = SaveManager.data.get("monetization", {})
	var purchased: Array = mon.get("purchasedProducts", [])
	var first_time: bool = not purchased.has(product_id)
	if first_time:
		purchased.append(product_id)
		mon["purchasedProducts"] = purchased
		SaveManager.data["monetization"] = mon

	_sync_non_consumable_flag(product_id)
	if not first_time:
		SaveManager.save_game()
		return

	if product_id == "starter_pack_v1":
		SaveManager.add_currency("gems", 500, false)
		InventoryManager.add_equipment_instance("eq_oathbreaker_blade", "RARE", 1, false)
	elif product_id == "chapter_pass_ch1":
		SaveManager.add_currency("gems", 1000, false)
		SaveManager.add_currency("goldenKeys", 3, false)
	elif product_id.begins_with("hero_unlock_"):
		_unlock_hero_by_product(product_id)
	SaveManager.save_game()


func _sync_non_consumable_flag(product_id: String) -> void:
	var mon: Dictionary = SaveManager.data.get("monetization", {})
	if product_id == "no_ads":
		mon["hasNoAds"] = true
	elif product_id == "vip_skip_ads":
		mon["hasVipSkipAds"] = true
		mon["hasNoAds"] = true
	SaveManager.data["monetization"] = mon


func _unlock_hero_by_product(product_id: String) -> void:
	for hero: Dictionary in DataManager.get_all_heroes():
		if str(hero.get("iapProductId", "")) == product_id:
			var roster: Dictionary = SaveManager.data.get("roster", {})
			var unlocked: Array = roster.get("unlockedHeroes", [])
			var hid: String = str(hero["id"])
			if not unlocked.has(hid):
				unlocked.append(hid)
			roster["unlockedHeroes"] = unlocked
			SaveManager.data["roster"] = roster


func _init_mobile_plugins() -> void:
	if Engine.has_singleton("PoingAdMob"):
		_admob_plugin = Engine.get_singleton("PoingAdMob")
		if _admob_plugin.has_signal("rewarded_ad_earned"):
			_admob_plugin.connect("rewarded_ad_earned", _on_admob_rewarded)
		if _admob_plugin.has_signal("rewarded_ad_failed_to_load"):
			_admob_plugin.connect("rewarded_ad_failed_to_load", _on_admob_failed)
	if Engine.has_singleton("GodotGooglePlayBilling"):
		_billing_plugin = Engine.get_singleton("GodotGooglePlayBilling")
		if _billing_plugin.has_signal("purchases_updated"):
			_billing_plugin.connect("purchases_updated", _on_play_purchases_updated)


func _on_admob_rewarded(_reward_item: Variant = null) -> void:
	if not _pending_reward_placement.is_empty():
		var placement: String = _pending_reward_placement
		_pending_reward_placement = ""
		EventBus.ad_reward_granted.emit(placement)


func _on_admob_failed(_err: Variant = null) -> void:
	if not _pending_reward_placement.is_empty():
		var placement: String = _pending_reward_placement
		_pending_reward_placement = ""
		EventBus.ad_failed_or_closed.emit(placement)


func _on_play_purchases_updated(purchases: Array) -> void:
	for p: Variant in purchases:
		if typeof(p) == TYPE_DICTIONARY:
			var sku: String = str(p.get("sku", ""))
			if not sku.is_empty():
				_apply_iap_entitlement(sku)
				EventBus.iap_purchase_succeeded.emit(sku)
				if _billing_plugin != null and _billing_plugin.has_method("acknowledgePurchase"):
					_billing_plugin.call("acknowledgePurchase", str(p.get("purchase_token", "")))
