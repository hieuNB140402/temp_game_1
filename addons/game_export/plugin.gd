@tool
extends EditorPlugin
## Hooks game_export.gd into every export.

var _export: EditorExportPlugin


func _enter_tree() -> void:
	_export = (load("res://addons/game_export/game_export.gd") as GDScript).new() as EditorExportPlugin
	add_export_plugin(_export)


func _exit_tree() -> void:
	remove_export_plugin(_export)
