class_name BattleBackdrop
## Which background a fight is drawn on, and the lamps painted in it (they flicker: BattleAtmosphere.set_lamps). A campaign stage names its own
## (data/stages.json `background`); the modes go through the same places. The owner's pictures: art_src/backgrounds/make_bg.py. In chapters 4 and 5
## the campaign uses the pictures without the painted disc ("_sky"), as SkyHud draws the live one.

const DIR: String = "res://assets/sprites/backgrounds/"
const PLACES: Array[String] = ["bg_battle", "bg_ch2", "bg_ch3", "bg_ch4", "bg_ch5"]   # one a chapter: the bridge, the swamp, the mist, the blood moon, the black sun
const ART: Vector2 = Vector2(1080.0, 1920.0)   # the lamps' coordinates
const LAMPS: Dictionary = {
	"bg_ch2": {"at": [Vector2(148.0, 716.0), Vector2(930.0, 718.0)], "col": Color("b9d85a")},
	"bg_ch3": {"at": [Vector2(102.0, 656.0), Vector2(976.0, 652.0)], "col": Color("7fd8ee")},
	"bg_ch4": {"at": [Vector2(114.0, 682.0), Vector2(966.0, 682.0)], "col": Color("ff9a58")},
	"bg_ch5": {"at": [Vector2(112.0, 684.0), Vector2(964.0, 684.0)], "col": Color("ffe2a0")},
}


static func name_for(em: Node) -> String:
	if em == null or not bool(em.get("active_run")): return PLACES[0]
	var n: int = int(em.get("stage"))
	match str(em.get("mode")):
		"STAGE": return str((em.get("stage_data") as Dictionary).get("background", PLACES[0]))
		"ABYSS": return place((int((em.get("abyss") as AbyssRun).floor_num) - 1) / 10)   # ten floors a place, the black sun from floor 41
		"TRIAL": return place(int(str((TrialRun.cfg().get("refStages", ["1:1"]) as Array)[clampi(n - 1, 0, 9)]).get_slice(":", 0)) - 1)
		"BOUNTY": return place(mini(n, 2))   # Easy, Medium, Hard
		"TREASURE": return place(mini(int((em.get("treasure") as TreasureRun).run.get("tier", 1)) - 1, 2))
		"BOSSRUSH": return PLACES[3] if (em.get("rush") as BossRushRun).variant == "NORMAL" else PLACES[4]
		"SURVIVAL": return PLACES[4]
	return PLACES[0]


static func place(i: int) -> String: return PLACES[clampi(i, 0, PLACES.size() - 1)]


## Puts the fight's background on `world`'s BgTexture; called when the battle opens and at every new node (the Abyss walks on).
static func dress(world: Node, em: Node) -> void:
	var bg: TextureRect = world.get_node_or_null("BgTexture") as TextureRect
	if bg == null: return
	var id: String = name_for(em)
	if str(bg.get_meta(&"place", "")) == id: return
	bg.set_meta(&"place", id)
	bg.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; bg.texture = load(DIR + id + ".png") as Texture2D; bg.visible = true
	for n: String in ["Background", "ArenaBackdrop"]:   # nothing of them is seen behind a picture that covers the screen, and the phone paints them all the same
		var c: CanvasItem = world.get_node_or_null(n) as CanvasItem
		if c != null: c.visible = false
	place_lamps(world)


## The lamps where the picture has them on this screen (it covers the screen: scaled up and cut at the sides on a long one).
static func place_lamps(world: Node) -> void:
	var bg: TextureRect = world.get_node_or_null("BgTexture") as TextureRect
	var atmo: BattleAtmosphere = world.get_node_or_null("BattleAtmosphere") as BattleAtmosphere
	if bg == null or atmo == null: return
	var l: Dictionary = LAMPS.get(str(bg.get_meta(&"place", "")).trim_suffix("_sky"), {}) as Dictionary
	var k: float = maxf(bg.size.x / ART.x, bg.size.y / ART.y)
	atmo.set_lamps((l.get("at", []) as Array).map(func(p: Vector2) -> Vector2: return bg.position + (bg.size - ART * k) * 0.5 + p * k), l.get("col", Color.WHITE) as Color)
