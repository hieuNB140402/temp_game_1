extends "res://tools/rig/buttons_screens_base.gd"
## The reading pages of the ARCHIVE: achievements, records, chronicle, Relics, dictionary, each also after a tap; `new` is a new player.
##   <Xvfb, see CLAUDE.md> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/archive_books_shot.gd -- <out dir> [books new]


func _tag() -> String: return "books"
func _groups() -> Array[String]: return ["books", "new"]


func stats() -> void:
	rich_save({"all_cleared": true})
	sm.data["archive"] = {"met": ["enemy_gargoyle", "enemy_spearman", "enemy_kobold_mage", "enemy_malvok", "enemy_lantern_warlock", "enemy_veyrath"], "kills": {"enemy_malvok": 14}, "wins": {"hero_aldric_veyr": 34},
		"claimed": {"feat_wins": [0], "feat_perfectParry": [0], "feat_stages": [0, 1]},
		"stats": {"parry": 212, "perfectParry": 88, "dodge": 131, "perfectDodge": 34, "hits": 97, "stagger": 23, "execute": 14, "flawless": 4, "flawlessElite": 0, "bestChain": 9, "bestHit": 1264, "losses": 7}}


## The picture as it is, never pressed into 16:9.
func snap(num: int, shot_name: String) -> void:
	_cut_audit(shot_name)
	var path: String = "%s/%02d_%s.png" % [out, num, shot_name]
	root.get_viewport().get_texture().get_image().save_png(path)
	written.append(path)


func page(home: MainHome, section: String) -> GearSheet:
	home._open_archive(section)
	await _wait(16)
	return home.popup_host.get_child(home.popup_host.get_child_count() - 1) as GearSheet


func g_books() -> void:
	stats()
	var home: MainHome = await make_home("ARCHIVE")
	var feats: ArchiveFeats = await page(home, "FEATS") as ArchiveFeats
	snap(1, "feats"); feats.show_group("BATTLE"); await _wait(4); snap(2, "feats_combat")
	feats.claim_btn.pressed.emit(); await _wait(4); snap(3, "feats_claimed"); feats.close()
	var rec: GearSheet = await page(home, "RECORDS")
	snap(4, "records"); rec.close()
	var chron: ArchiveChronicle = await page(home, "CHRONICLE") as ArchiveChronicle
	snap(5, "chronicle"); chron.open_chapter(1); chron.read(6); await _wait(14); snap(6, "chronicle_1"); chron.open_chapter(0); await _wait(14); snap(7, "chronicle_0"); chron.close()
	var rel: ArchiveRelics = await page(home, "RELICS") as ArchiveRelics
	snap(8, "relics"); rel.pick(str(rel.cells.keys()[2])); await _wait(4); snap(9, "relics_dark"); rel.close()
	var lex: ArchiveLexicon = await page(home, "LEXICON") as ArchiveLexicon
	snap(10, "lexicon"); lex.pick(lex.cells.size() - 1); (lex.find_children("*", "StoneScroll", true, false)[0] as ScrollContainer).scroll_vertical = 9999; await _wait(4); snap(11, "lexicon_end"); lex.close()
	home.queue_free()
	await _wait(3)


func g_new() -> void:
	rich_save({})
	sm.data["archive"] = {}
	sm.data["progression"]["clearedStages"] = {}
	sm.data["relics"]["owned"] = {}
	var home: MainHome = await make_home("ARCHIVE")
	var n: int = 21
	for s: String in ["FEATS", "RECORDS", "CHRONICLE", "RELICS"]:
		var p: GearSheet = await page(home, s)
		snap(n, "new_" + s.to_lower()); n += 1
		p.close()
