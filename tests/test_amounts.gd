extends SceneTree
## Amounts of resources read the same on every screen (999, 1.2K, 14.4K, 1.2M; the owner, 2026-12-27): UiKit.fmt_short, cut off for what the player has or
## gets, rounded up for a price. The second half reads the code: a full number (fmt_int, a bare str or %d) beside a resource fails here.
##   godot --headless --path . -s tests/test_amounts.gd

## What still writes a full number: none of it is a resource.
const FULL: Dictionary = {"scenes/ui/UiKit.gd": 2, "scenes/archive/ArchiveTab.gd": 1, "scenes/archive/FeatRow.gd": 2, "scenes/archive/ArchiveShelf.gd": 1,
	"scenes/archive/ArchiveRecords.gd": 1, "scenes/home/HeroStage.gd": 2, "scenes/battle/ExpCard.gd": 1, "scenes/ui/LevelBar.gd": 2}

var passed: int = 0
var failed: int = 0


func chk(what: String, ok: bool) -> void:
	if ok: passed += 1
	else: failed += 1; print("FAIL ", what)


func _initialize() -> void:
	await process_frame
	for lang: String in ["en", "vi"]:
		Loc.set_language(lang)
		numbers("," if lang == "vi" else ".")
	Loc.set_language("en")
	chips()
	var files: Array[String] = []
	_walk("res://scenes", files); _walk("res://autoload", files)
	chk("the code is there to read (%d files)" % files.size(), files.size() > 300)
	for f: String in files: read(f)
	print("AMOUNTS pass=%d fail=%d" % [passed, failed])
	quit(1 if failed > 0 else 0)


func numbers(dot: String) -> void:
	for p: Array in [[999, "999"], [1000, "1K"], [1250, "1#3K"], [1200, "1#2K"], [3630, "3#7K"], [12000, "12K"], [14444, "14#5K"], [99950, "100K"], [123001, "124K"], [999999, "1M"], [1250000, "1#3M"]]:
		chk("a price of %d reads %s" % p, UiKit.fmt_short(int(p[0]), true) == str(p[1]).replace("#", dot))
	for p: Array in [[1250, "1#2K"], [14444, "14#4K"], [1250000, "1#2M"]]:
		chk("%d in the purse reads %s" % p, UiKit.fmt_short(int(p[0])) == str(p[1]).replace("#", dot))
	var worse: bool = false
	for n: int in range(1, 200000, 37):   # what one has never reads more than a price he cannot pay
		if _worth(UiKit.fmt_short(n), dot) > n or _worth(UiKit.fmt_short(n, true), dot) < n: worse = true
	chk("a purse is never flattered and a price never hidden", not worse)


func _worth(txt: String, dot: String) -> int:
	return roundi(txt.trim_suffix("K").replace(dot, ".").to_float() * (1000.0 if txt.ends_with("K") else 1.0))


func chips() -> void:
	var c: CostChip = CostChip.new().setup("gold", 1250)
	chk("a chip of what one has", c.value_label.text == "1.2K")
	c.as_price()
	chk("a chip of a price", c.value_label.text == "1.3K")
	c.set_amount(14444)
	chk("... stays a price when it changes", c.value_label.text == "14.5K")
	var t: CurrencyChip = CurrencyChip.new().setup(UiKit.icon_rect("coin", 48), UiKit.CREAM)
	t.show_amount(1250000)
	chk("a chip of a top bar", t.value_label.text == "1.2M")
	c.free(); t.free()


func _walk(dir: String, out: Array[String]) -> void:
	for d: String in DirAccess.get_directories_at(dir): _walk(dir + "/" + d, out)
	for f: String in DirAccess.get_files_at(dir):
		if f.ends_with(".gd"): out.append(dir + "/" + f)


func read(path: String) -> void:
	var short_path: String = path.trim_prefix("res://")
	var full: int = 0
	var bare := RegEx.create_from_string("\\.text = (\"[+×x-]*%d[^\"]*\" % |str\\().*(gold|gems|hellEmber|upgradeStones|\\[\"amount\"\\]|get_currency)")
	var words := RegEx.create_from_string("\"[^\"]*%d (GOLD|Gold|GEMS|Gems|STONES|Stones|HELL EMBER|Hell Ember)")
	for line: String in FileAccess.get_file_as_string(path).split("\n"):
		if line.strip_edges().begins_with("#"): continue
		full += line.count("fmt_int(")
		if bare.search(line) != null or words.search(line) != null: chk("%s writes an amount by hand: %s" % [short_path, line.strip_edges().left(120)], false)
	chk("%s: %d full numbers, %d known" % [short_path, full, int(FULL.get(short_path, 0))], full <= int(FULL.get(short_path, 0)))
