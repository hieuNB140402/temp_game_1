extends Node
## Rewarded ads wrapper with an Editor Mock Mode. There is no IAP and no interstitial (docs/ai_specs/10_redesign.md section 1: the game
## earns only from rewarded ads). On a phone the AdMob plugin shows the ad; in the Editor / on a PC a mock ad waits 1 s and then
## grants the reward, so every ad loop is testable without a device.

@export var mock_ad_delay_sec: float = 1.0
var simulate_offline: bool = false

var _admob_plugin: Object = null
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
		return _admob_plugin != null
	return true


func show_rewarded_ad(placement_id: String) -> void:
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


func _init_mobile_plugins() -> void:
	if Engine.has_singleton("PoingAdMob"):
		_admob_plugin = Engine.get_singleton("PoingAdMob")
		if _admob_plugin.has_signal("rewarded_ad_earned"):
			_admob_plugin.connect("rewarded_ad_earned", _on_admob_rewarded)
		if _admob_plugin.has_signal("rewarded_ad_failed_to_load"):
			_admob_plugin.connect("rewarded_ad_failed_to_load", _on_admob_failed)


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
