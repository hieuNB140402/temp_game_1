---
paths:
  - "**/*.tscn"
  - "**/*.tres"
  - "**/*.uid"
  - "project.godot"
  - "export_presets.cfg"
---
# Editing Godot scene, resource and project files by hand

Godot writes these files itself. Prefer the editor for structural changes (re-parenting, new sub-scenes); small
text-obvious edits by hand are fine if every rule below holds. Idea adapted from Donchitos/Claude-Code-Game-Studios
(`.claude/rules/scene-files.md`, MIT); the last two sections are specific to this project.

## Format
1. Never change `format=` in the `[gd_scene ...]` / `[gd_resource ...]` header. `load_steps` may stay as it is; the
   editor recomputes it on save.
2. Every `[ext_resource id="..."]` and `[sub_resource id="..."]` id is unique within its file, and every
   `ExtResource("...")` / `SubResource("...")` points at one that exists.
3. Godot 4.6+ writes `unique_id=` on nodes. When copying a node block, drop its `unique_id=`; never reuse one.
4. Never invent a `uid://` value. Leave `uid=` off a new reference (the `path=` is enough), or copy the exact value
   from the target's `.uid` file or `.import` file.
5. Never hand-edit encoded data (`tile_map_data`, PackedByteArray blobs, baked navigation or lightmap data).

## `.uid` files
6. Godot 4.4+ keeps a `.uid` beside each script and shader. Never edit or delete one; commit it with its file. When
   a script or shader is moved or renamed outside the editor, move or rename its `.uid` with it.

## The user's open editor (this project)
7. The user often has the Godot editor open on this project (`pgrep -fa Godot`). It keeps `project.godot`,
   `export_presets.cfg` and open scenes in memory and can write them back over a hand edit: the "Android Debug"
   export preset was lost that way once. Never close or kill the user's editor. After hand-editing one of these
   files while it runs, tell the user to reload the project (Project > Reload Current Project) before saving
   anything in the editor, and re-check the file before an export.

## Verify every hand edit
8. Re-import: `godot --headless --path . --editor --quit`, and grep its output for `Parse Error`, `SCRIPT ERROR`,
   `Failed loading` and `ERROR:`. Then load the edited scene once (a test, the autoplay bot or a capture script) and
   confirm it loads with 0 errors.
