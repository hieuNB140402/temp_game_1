extends SceneTree
## Headless tests for the effects of Malvok's attacks (Task 20.182, "the iron he melted down"; data/enemies.json "enemy_malvok"): every sheet his
## attacks name is there, drawn on the hero's pixel where it is new; what bursts out of the hero waits for the hit; the broken floor stays after an early
## dodge; the wakes begin before the blow; the thrown chain and the howl reach the hero by the blow; the two old sheets are named nowhere.
##   godot --headless --path . -s tests/test_malvok.gd        (prints MALVOKTEST pass=N fail=M)
const ID: String = "enemy_malvok"
const DIR: String = "res://assets/sprites/vfx/enemy_malvok/"
const OLD_STILL: Array[String] = ["heavy_step", "rush_wake"]
const OUT_OF_HIM: Dictionary = {
	"atk_claw": ["claw_out"], "atk_ripper_1": ["claw_out"], "atk_ripper_2": ["chain_out"], "atk_dash": ["key_back", "key_front"],
	"atk_dash_feint": ["key_back", "key_front"], "atk_horn": ["horn_out"], "atk_stomp": ["stomp_front"], "atk_tailwhip": ["chain_lash"]}
const FLOOR: Dictionary = {"atk_cleave": ["cleave_burst"], "atk_cleave_chain": ["cleave_burst"], "atk_ripper_3": ["cleave_burst"], "atk_stomp": ["stomp_quake", "stomp_back"]}
const WAKES: Dictionary = {
	"atk_cleave": "cleave_arc", "atk_cleave_chain": "cleave_arc", "atk_claw": "claw_rake", "atk_ripper_1": "claw_rake", "atk_ripper_2": "rip_arc",
	"atk_ripper_3": "fall_arc", "atk_dash": "lunge_pierce", "atk_dash_feint": "lunge_pierce", "atk_horn": "horn_arc"}
var ok: int = 0
var bad: int = 0


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else:
		bad += 1
		print("FAIL ", name)


func _init() -> void:
	var all: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/enemies.json")) as Dictionary
	var him: Dictionary = {}
	for e: Variant in all["enemies"] as Array:
		if str((e as Dictionary)["id"]) == ID: him = e as Dictionary
	var seen: Dictionary = {}
	for a: Variant in him["attacks"] as Array:
		for h: Variant in (a as Dictionary)["hits"] as Array:
			_hit(str((a as Dictionary)["id"]), h as Dictionary, seen)
	for clip: String in WAKES: chk("%s is still one of his blows" % clip, seen.has(clip))
	for n: String in ["howl_ring", "tail_arc"]:
		chk("%s: the old sheet is gone" % n, not DirAccess.dir_exists_absolute(DIR + n) and not JSON.stringify(him).contains(n))
	print("MALVOKTEST pass=%d fail=%d" % [ok, bad])
	quit(0 if bad == 0 else 1)


func _hit(attack: String, h: Dictionary, seen: Dictionary) -> void:
	var clip: String = str(h.get("clip", ""))
	var tag: String = "%s, %s" % [attack, clip]
	var rows: Dictionary = {}
	seen[clip] = true
	for r: Variant in h.get("fx", []) as Array:
		var row: Dictionary = r as Dictionary
		if not row.has("id"): continue
		var n: String = str(row["id"]).get_file()
		chk("%s: the sheet of %s is there" % [tag, n], FileAccess.file_exists(str(row["id"]) + "/sheet.json"))
		if not n in OLD_STILL: chk("%s: %s on the hero's pixel" % [tag, n], is_equal_approx(float(row["px"]), 4.96))
		if row.has("to"): chk("%s: %s is at him by the blow" % [tag, n], float(row["t"]) + float(row["travel"]) >= 0.0 and float(row["t"]) < 0.0)
		rows[n] = row
	for n: String in OUT_OF_HIM.get(clip, []) as Array: chk("%s: %s waits for a hit" % [tag, n], rows.has(n) and str((rows[n] as Dictionary).get("on", "")) == "HIT")
	for n: String in FLOOR.get(clip, []) as Array: chk("%s: %s comes after an early dodge too" % [tag, n], rows.has(n) and bool((rows[n] as Dictionary).get("stays", false)) and not (rows[n] as Dictionary).has("on"))
	if WAKES.has(clip): chk("%s: the wake begins before the blow" % tag, rows.has(WAKES[clip]) and float((rows[WAKES[clip]] as Dictionary)["t"]) <= -0.1)
